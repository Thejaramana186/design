from flask import Blueprint, request, jsonify
from PIL import Image
import os
from services.image_processor import ImageProcessor
from services.region_selector import RegionSelector
from config import Config

editor_bp = Blueprint('editor', __name__)

@editor_bp.route('/crop', methods=['POST'])
def crop_image():
    data = request.json
    filepath = data.get('filepath')
    x, y, width, height = data.get('x'), data.get('y'), data.get('width'), data.get('height')

    try:
        img = Image.open(filepath)
        cropped = ImageProcessor.crop(img, x, y, width, height)

        output_path = os.path.join(Config.OUTPUT_FOLDER, f"cropped_{os.path.basename(filepath)}")
        cropped.save(output_path)

        return jsonify({'success': True, 'path': output_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@editor_bp.route('/resize', methods=['POST'])
def resize_image():
    data = request.json
    filepath = data.get('filepath')
    width = data.get('width')
    height = data.get('height')
    maintain_aspect = data.get('maintain_aspect', False)

    try:
        img = Image.open(filepath)
        resized = ImageProcessor.resize(img, width, height, maintain_aspect)

        output_path = os.path.join(Config.OUTPUT_FOLDER, f"resized_{os.path.basename(filepath)}")
        resized.save(output_path)

        return jsonify({'success': True, 'path': output_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@editor_bp.route('/rotate', methods=['POST'])
def rotate_image():
    data = request.json
    filepath = data.get('filepath')
    angle = data.get('angle')

    try:
        img = Image.open(filepath)
        rotated = ImageProcessor.rotate(img, angle)

        output_path = os.path.join(Config.OUTPUT_FOLDER, f"rotated_{os.path.basename(filepath)}")
        rotated.save(output_path)

        return jsonify({'success': True, 'path': output_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@editor_bp.route('/adjust', methods=['POST'])
def adjust_image():
    data = request.json
    filepath = data.get('filepath')
    adjustment_type = data.get('type')
    factor = data.get('factor', 1.0)

    try:
        img = Image.open(filepath)

        if adjustment_type == 'brightness':
            result = ImageProcessor.adjust_brightness(img, factor)
        elif adjustment_type == 'contrast':
            result = ImageProcessor.adjust_contrast(img, factor)
        elif adjustment_type == 'saturation':
            result = ImageProcessor.adjust_saturation(img, factor)
        elif adjustment_type == 'blur':
            result = ImageProcessor.blur(img, int(factor))
        elif adjustment_type == 'sharpen':
            result = ImageProcessor.sharpen(img, factor)
        else:
            return jsonify({'error': 'Invalid adjustment type'}), 400

        output_path = os.path.join(Config.OUTPUT_FOLDER, f"adjusted_{os.path.basename(filepath)}")
        result.save(output_path)

        return jsonify({'success': True, 'path': output_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@editor_bp.route('/filter', methods=['POST'])
def apply_filter():
    data = request.json
    filepath = data.get('filepath')
    filter_name = data.get('filter')

    try:
        img = Image.open(filepath)
        result = ImageProcessor.apply_filter(img, filter_name)

        output_path = os.path.join(Config.OUTPUT_FOLDER, f"filtered_{os.path.basename(filepath)}")
        result.save(output_path)

        return jsonify({'success': True, 'path': output_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@editor_bp.route('/clone-stamp', methods=['POST'])
def clone_stamp():
    data = request.json
    filepath = data.get('filepath')
    source_point = tuple(data.get('source_point'))
    target_point = tuple(data.get('target_point'))
    brush_size = data.get('brush_size', 50)

    try:
        img = Image.open(filepath)
        result = ImageProcessor.clone_stamp(img, source_point, target_point, brush_size)

        output_path = os.path.join(Config.OUTPUT_FOLDER, f"cloned_{os.path.basename(filepath)}")
        result.save(output_path)

        return jsonify({'success': True, 'path': output_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
