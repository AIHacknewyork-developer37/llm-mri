from flask import Blueprint, request, render_template, current_app, url_for, redirect
from werkzeug.utils import secure_filename
import os
from model import analyze_image
from config import Config
from dotenv import load_dotenv
import threading
import json
import time

load_dotenv()

routes = Blueprint('routes', __name__)

UPLOAD_FOLDER = Config.UPLOAD_FOLDER
ALLOWED_EXTENSIONS = Config.ALLOWED_EXTENSIONS

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@routes.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@routes.route('/upload', methods=['POST'])
def upload_file():
    # Ensure upload directory exists
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    if 'file' not in request.files:
        return 'No file part', 400
    file = request.files['file']
    if file.filename == '':
        return 'No selected file', 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)

        # start background analysis and persist result to a JSON file next to the image
        def _background_analyze(path, fname):
            try:
                res = analyze_image(path)
            except Exception as e:
                res = {"analysis": f"Model call failed: {e}", "metadata": ""}
            # write result JSON
            json_path = os.path.join(UPLOAD_FOLDER, f"{fname}.analysis.json")
            try:
                with open(json_path, 'w', encoding='utf-8') as fh:
                    json.dump(res, fh)
            except Exception:
                # best-effort; ignore write errors
                pass

        thread = threading.Thread(target=_background_analyze, args=(file_path, filename), daemon=True)
        thread.start()

        # Redirect to status page where user can check progress
        return redirect(url_for('routes.status', filename=filename))
    return 'File type not allowed', 400


@routes.route('/status/<filename>', methods=['GET'])
def status(filename):
    # check for analysis JSON file
    json_path = os.path.join(UPLOAD_FOLDER, f"{filename}.analysis.json")
    image_url = url_for('static', filename=f'uploads/{filename}')
    if os.path.exists(json_path):
        try:
            with open(json_path, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
        except Exception:
            data = {"analysis": "(failed to read result)", "metadata": ""}
        # support multiple possible shapes: prefer 'response' (new schema), fall back to legacy keys
        analysis_text = data.get('response') or data.get('analysis') or data.get('raw_output') or ''
        metadata = data.get('metadata') or ''
        return render_template('result.html', analysis_result=analysis_text, metadata=metadata, image_filename=filename)
    else:
        # show a processing page with a link to refresh
        return render_template('processing.html', filename=filename, image_url=image_url)