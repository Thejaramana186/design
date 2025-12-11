from flask import Blueprint, request, jsonify
from PIL import Image
import os
from services.format_converter import FormatConverter
from config import Config

format_bp = Blueprint('format', __name__)

@format_bp.route('/convert-loom', methods=['POST'])
def convert_to_loom():
    data = request.json
    filepath = data.get('filepath')
    target_picks = data.get('target_picks', 480)

    if target_picks not in Config.SUPPORTED_FORMATS:
        return jsonify({'error': f'Unsupported format. Supported: {Config.SUPPORTED_FORMATS}'}), 400

    try:
        img = Image.open(filepath)
        result = FormatConverter.convert_to_loom_format(img, target_picks)

        output_path = os.path.join(Config.OUTPUT_FOLDER, f"loom_{target_picks}_{os.path.basename(filepath)}")
        result.save(output_path)

        return jsonify({
            'success': True,
            'path': output_path,
            'format': target_picks,
            'dimensions': result.size
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@format_bp.route('/convert-binary', methods=['POST'])
def convert_to_binary():
    data = request.json
    filepath = data.get('filepath')
    threshold = data.get('threshold', 128)

    try:
        img = Image.open(filepath)
        result = FormatConverter.convert_to_binary(img, threshold)

        output_path = os.path.join(Config.OUTPUT_FOLDER, f"binary_{os.path.basename(filepath)}")
        result.save(output_path)

        return jsonify({'success': True, 'path': output_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@format_bp.route('/apply-dithering', methods=['POST'])
def apply_dithering():
    data = request.json
    filepath = data.get('filepath')
    method = data.get('method', 'floyd-steinberg')

    try:
        img = Image.open(filepath)
        result = FormatConverter.apply_dithering(img, method)

        output_path = os.path.join(Config.OUTPUT_FOLDER, f"dithered_{os.path.basename(filepath)}")
        result.save(output_path)

        return jsonify({'success': True, 'path': output_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@format_bp.route('/reduce-colors', methods=['POST'])
def reduce_colors():
    data = request.json
    filepath = data.get('filepath')
    num_colors = data.get('num_colors', 8)

    try:
        img = Image.open(filepath)
        result, palette = FormatConverter.create_color_palette(img, num_colors)

        output_path = os.path.join(Config.OUTPUT_FOLDER, f"reduced_{os.path.basename(filepath)}")
        result.save(output_path)

        return jsonify({
            'success': True,
            'path': output_path,
            'palette': palette
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@format_bp.route('/prepare-weaving', methods=['POST'])
def prepare_for_weaving():
    data = request.json
    filepath = data.get('filepath')
    target_picks = data.get('target_picks', 480)
    colors = data.get('colors', 2)

    try:
        img = Image.open(filepath)
        result = FormatConverter.prepare_for_weaving(img, target_picks, colors)

        output_path = os.path.join(Config.OUTPUT_FOLDER, f"weaving_{target_picks}_{os.path.basename(filepath)}")
        result.save(output_path)

        return jsonify({
            'success': True,
            'path': output_path,
            'format': target_picks,
            'colors': colors
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
