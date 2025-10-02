import os
import asyncio
import base64
from typing import Any, Optional


def _missing_sdk_error():
    return (
        "The semantic-kernel SDK is not installed. Install it with: \n"
        "pip install semantic-kernel\n"
        "Refer to README for required extras."
    )


async def _call_async(system_prompt: str, user_prompt: str, image_b64: Optional[str] = None) -> str:
    try:
        # Lazy imports so the module can be imported without the SDK installed
        from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion, OpenAIChatPromptExecutionSettings
        from semantic_kernel.contents import ChatHistory
        # Optional: structured response support using Pydantic models
        from pydantic import BaseModel
        from typing import Optional, List
    except Exception as e:
        raise ImportError(_missing_sdk_error()) from e

    endpoint = os.environ.get('AZURE_OPENAI_ENDPOINT')
    api_key = os.environ.get('AZURE_OPENAI_API_KEY')
    deployment = os.environ.get('AZURE_OPENAI_CHAT_DEPLOYMENT_NAME') or os.environ.get('AZURE_OPENAI_DEPLOYMENT')

    if not (endpoint and api_key and deployment):
        raise EnvironmentError('AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, and AZURE_OPENAI_CHAT_DEPLOYMENT_NAME must be set')

    service = AzureChatCompletion(api_key=api_key, endpoint=endpoint, deployment_name=deployment, api_version='2025-01-01-preview')
    settings = OpenAIChatPromptExecutionSettings()

    # Try to use structured response (Pydantic) to ask the model for a JSON object.
    try:
        class Abnormality(BaseModel):
            type: Optional[str]
            criticalness: Optional[str]

        class MRIAnalysis(BaseModel):
            response: str
            isAbnormal: bool
            abnormalities: List[Abnormality]

        settings.response_format = MRIAnalysis
    except Exception:
        # If Pydantic or response_format isn't available, just proceed without structured enforcement
        pass

    chat_history = ChatHistory(system_message=system_prompt)
    # primary user message (instructions)
    chat_history.add_user_message(user_prompt)
    # if provided, attach the raw image bytes as base64 in a separate user message so the model
    # can consume the actual image rather than a text description. The model/system prompt
    # must instruct the model how to interpret this block (we use delimiters).
    if image_b64:
        chat_history.add_user_message("[ATTACHED_IMAGE_BASE64]\n" + image_b64)

    resp = await service.get_chat_message_content(chat_history=chat_history, settings=settings)

    # If the SDK returned a structured object (Pydantic), convert to dict; otherwise return text
    content = getattr(resp, 'content', resp)
    try:
        # Pydantic model -> dict
        return content.dict() if hasattr(content, 'dict') else content
    except Exception:
        return content


def call_chat_model(system_prompt: str, user_prompt: str, image_path: Optional[str] = None, image_bytes: Optional[bytes] = None) -> Any:
    """Synchronous wrapper to call the Semantic Kernel Azure chat completion service.

    This runs the async SDK call via asyncio.run so it can be used from synchronous Flask handlers.
    """
    # prepare base64 image if an image path or bytes are provided
    image_b64 = None
    if image_path:
        with open(image_path, 'rb') as f:
            image_b64 = base64.b64encode(f.read()).decode('ascii')
    elif image_bytes:
        image_b64 = base64.b64encode(image_bytes).decode('ascii')

    return asyncio.run(_call_async(system_prompt, user_prompt, image_b64))
