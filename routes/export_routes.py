from flask import Blueprint, request, jsonify, send_file
from PIL import Image
import os
from services.bmp_writer import BMPWriter
from services.punchcard_generator import PunchcardGenerator
from config import Config

export_bp = Blueprint('export', __name__)

@export_bp.route('/bmp-1bit', methods=['POST'])
def export_1bit_bmp():
    data = request.json
    filepath = data.get('filepath')

    try:
        img = Image.open(filepath)
        output_path = os.path.join(Config.OUTPUT_FOLDER, f"1bit_{os.path.basename(filepath)}.bmp")
        BMPWriter.write_1bit_bmp(img, output_path)

        return jsonify({'success': True, 'path': output_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@export_bp.route('/bmp-8bit', methods=['POST'])
def export_8bit_bmp():
    data = request.json
    filepath = data.get('filepath')

    try:
        img = Image.open(filepath)
        output_path = os.path.join(Config.OUTPUT_FOLDER, f"8bit_{os.path.basename(filepath)}.bmp")
        BMPWriter.write_8bit_bmp(img, output_path)

        return jsonify({'success': True, 'path': output_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@export_bp.route('/bmp-24bit', methods=['POST'])
def export_24bit_bmp():
    data = request.json
    filepath = data.get('filepath')

    try:
        img = Image.open(filepath)
        output_path = os.path.join(Config.OUTPUT_FOLDER, f"24bit_{os.path.basename(filepath)}.bmp")
        BMPWriter.write_24bit_bmp(img, output_path)

        return jsonify({'success': True, 'path': output_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@export_bp.route('/punchcard', methods=['POST'])
def export_punchcard():
    data = request.json
    filepath = data.get('filepath')

    try:
        img = Image.open(filepath)
        punchcard_data = PunchcardGenerator.generate_punchcard_data(img)

        text_path = os.path.join(Config.OUTPUT_FOLDER, f"punchcard_{os.path.basename(filepath)}.txt")
        PunchcardGenerator.save_punchcard_text(punchcard_data, text_path)

        visual_path = os.path.join(Config.OUTPUT_FOLDER, f"punchcard_{os.path.basename(filepath)}.png")
        PunchcardGenerator.save_punchcard_visual(punchcard_data, visual_path)

        instructions = PunchcardGenerator.generate_weaving_instructions(punchcard_data)
        instructions_path = os.path.join(Config.OUTPUT_FOLDER, f"instructions_{os.path.basename(filepath)}.txt")
        with open(instructions_path, 'w') as f:
            f.write(instructions)

        return jsonify({
            'success': True,
            'text_path': text_path,
            'visual_path': visual_path,
            'instructions_path': instructions_path
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@export_bp.route('/download/<path:filename>', methods=['GET'])
def download_file(filename):
    try:
        filepath = os.path.join(Config.OUTPUT_FOLDER, filename)
        return send_file(filepath, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 404
