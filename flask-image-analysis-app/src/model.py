from PIL import Image
import io
import os
import json
import re
import logging
from semantic_kernel_client import call_chat_model


def summarize_image_metadata(image_path: str) -> str:
    with Image.open(image_path) as img:
        fmt = img.format
        mode = img.mode
        size = img.size
        info = img.info

    metadata = f"format: {fmt}, mode: {mode}, size: {size}, info_keys: {list(info.keys())}"
    return metadata


# describe_image_visuals removed per user request. The system will no longer generate a textual
# visual summary from image pixels; the model should be provided the raw image by other means.


def _extract_json(text: str):
    # try direct parse first
    try:
        return json.loads(text)
    except Exception:
        pass

    # fallback: find the first {...} block and try to parse it
    m = re.search(r'(\{.*\})', text, re.DOTALL)
    if m:
        candidate = m.group(1)
        try:
            return json.loads(candidate)
        except Exception:
            # try to sanitize common issues (replace single quotes, trailing commas)
            cand2 = re.sub(r"'", '"', candidate)
            cand2 = re.sub(r",\s*\}", "}", cand2)
            cand2 = re.sub(r",\s*\]", "]", cand2)
            try:
                return json.loads(cand2)
            except Exception:
                return None
    return None


def analyze_image(image_path):
    """
    Analyze an MRI image. Returns a dict parsed from JSON output the model produces.
    If parsing fails, returns {'raw_output': <model_text>, 'metadata': <metadata>}.
    """
    metadata = summarize_image_metadata(image_path)

    system_prompt = (
        "You are a medical imaging analysis system.\n"
        "You will be given an image. Determine whether the MRI image shows any kind of abnormality. Do NOT use metadata, filenames, or any external context.\n"
        "Always return output strictly as JSON in this format exactly (no extra text):\n\n"
        "{\n"
        '  "response": "<short summary of findings>",\n'
        '  "isAbnormal": <true|false>,\n'
        '  "abnormalities": [\n'
        '    { "type": "<type>", "criticalness": "<low|moderate|high>" }\n'
        '  ]\n'
        "}\n\n"
        "Rules:\n"
        "- If no abnormalities are present, set isAbnormal to false and abnormalities to an empty list.\n"
        "- Be concise in the response.\n"
        "- Do not include any text outside the JSON object.\n\n"
        "Examples (use these formats):\n"
        "Normal example:\n{\"response\": \"No acute intracranial abnormality detected.\", \"isAbnormal\": false, \"abnormalities\": []}\n"
        "Abnormal example:\n{\"response\": \"Left temporal lobe mass suspicious for tumor.\", \"isAbnormal\": true, \"abnormalities\": [{\"type\": \"tumor\", \"criticalness\": \"high\"}]}\n"
    )

    user_prompt = (
        "Provide the JSON response now."
    )

    # Local JSON schema for validation (enforced if jsonschema is installed)
    schema = {
        "type": "object",
        "required": ["response", "isAbnormal", "abnormalities"],
        "properties": {
            "response": {"type": "string"},
            "isAbnormal": {"type": "boolean"},
            "abnormalities": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["type", "criticalness"],
                    "properties": {
                        "type": {"type": "string"},
                        "criticalness": {"type": "string", "enum": ["low", "moderate", "high"]}
                    }
                }
            }
        },
        "additionalProperties": False,
    }

    # NOTE: describe_image_visuals was removed. Instruct the model to use ONLY the RAW image content
    # (the application is expected to provide the image content separately to the model).
    user_prompt_base = (
        # do NOT include metadata here; image will be attached separately
        "You will be provided the RAW image as a base64 block in a separate message prefixed with '[ATTACHED_IMAGE_BASE64]'.\n"
        "Base your determination ONLY on the RAW image content attached and RETURN ONLY the JSON object that conforms to the schema.\n"
    )

    max_attempts = 3
    last_text = None
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.DEBUG)
    for attempt in range(1, max_attempts + 1):
        prompt = user_prompt_base
        if attempt > 1:
            prompt += (
                f"\nPrevious attempt produced invalid or non-conforming output. "
                f"Please return ONLY valid JSON that matches the schema. Retry #{attempt}."
            )

        try:
            # pass the raw image path so the client attaches image bytes to the model call
            model_text = call_chat_model(system_prompt, prompt, image_path=image_path)
            last_text = model_text
            # log raw model output for debugging
            try:
                logger.debug("Model raw output (%s): %s", attempt, repr(model_text))
            except Exception:
                pass
        except Exception as e:
            return {"raw_output": f"Model call failed: {e}", "metadata": metadata}

        # If the SDK returned a structured object (dict or Pydantic model), use it directly.
        parsed = None
        if isinstance(model_text, dict):
            parsed = model_text
        else:
            # Pydantic model or other object with dict()
            try:
                if hasattr(model_text, 'dict'):
                    parsed = model_text.dict()
            except Exception:
                parsed = None

        # If still no parsed dict, and the model returned text, try extracting JSON from text
        if parsed is None:
            if isinstance(model_text, str):
                parsed = _extract_json(model_text)
            else:
                # Unknown type returned; convert to string and try to extract
                try:
                    parsed = _extract_json(str(model_text))
                except Exception:
                    parsed = None

        if parsed is None:
            # try again
            continue

        # If jsonschema is available, validate; otherwise accept parsed JSON but mark note
        try:
            import jsonschema

            try:
                jsonschema.validate(instance=parsed, schema=schema)
                # normalize types (coerce string booleans to actual booleans)
                if isinstance(parsed.get('isAbnormal'), str):
                    val = parsed['isAbnormal'].strip().lower()
                    parsed['isAbnormal'] = val in ('true', 'yes', '1', 'y')
                # ensure abnormalities entries have required keys
                abn = parsed.get('abnormalities') or []
                normalized = []
                for item in abn:
                    t = item.get('type') if isinstance(item, dict) else None
                    c = item.get('criticalness') if isinstance(item, dict) else None
                    normalized.append({'type': t or 'unknown', 'criticalness': c or 'unknown'})
                parsed['abnormalities'] = normalized
                parsed.setdefault("metadata", metadata)
                return parsed
            except jsonschema.ValidationError:
                # schema validation failed -> retry
                continue
        except Exception:
            # jsonschema not installed or import failed: return parsed with note
            parsed.setdefault("metadata", metadata)
            parsed.setdefault("_notes", "jsonschema not installed; schema not validated locally")
            return parsed

    # exhausted retries — return raw output for inspection
    return {"raw_output": last_text or "", "metadata": metadata}