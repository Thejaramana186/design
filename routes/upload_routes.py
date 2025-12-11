from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os
from PIL import Image
from config import Config

upload_bp = Blueprint('upload', __name__)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@upload_bp.route('/image', methods=['POST'])
def upload_image():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        file.save(filepath)

        try:
            img = Image.open(filepath)
            width, height = img.size

            return jsonify({
                'success': True,
                'filename': filename,
                'path': filepath,
                'width': width,
                'height': height
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    return jsonify({'error': 'Invalid file type'}), 400

@upload_bp.route('/replacement', methods=['POST'])
def upload_replacement():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(Config.REPLACEMENTS_FOLDER, filename)
        file.save(filepath)

        try:
            img = Image.open(filepath)
            width, height = img.size

            return jsonify({
                'success': True,
                'filename': filename,
                'path': filepath,
                'width': width,
                'height': height
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    return jsonify({'error': 'Invalid file type'}), 400
