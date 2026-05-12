import uuid
import os
from werkzeug.utils import secure_filename
from flask import current_app

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

def generate_unique_filename(original_name):
    ext = original_name.rsplit('.', 1)[1] if '.' in original_name else ''
    unique_name = str(uuid.uuid4())
    if ext:
        unique_name += '.' + ext
    return unique_name