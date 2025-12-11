from flask import Blueprint, request, jsonify
from PIL import Image
import os
import numpy as np
from services.region_selector import RegionSelector
from services.region_replacer import RegionReplacer
from config import Config

replace_bp = Blueprint('replace', __name__)

@replace_bp.route('/select-region', methods=['POST'])
def select_region():
    data = request.json
    filepath = data.get('filepath')
    selection_type = data.get('type')

    try:
        img = Image.open(filepath)

        if selection_type == 'rectangle':
            x, y, w, h = data.get('x'), data.get('y'), data.get('width'), data.get('height')
            mask = RegionSelector.create_rectangle_mask(np.array(img).shape, x, y, w, h)

        elif selection_type == 'polygon':
            coordinates = data.get('coordinates')
            mask = RegionSelector.create_mask_from_coordinates(np.array(img).shape, coordinates)

        elif selection_type == 'magic':
            seed_point = tuple(data.get('seed_point'))
            tolerance = data.get('tolerance', 30)
            mask = RegionSelector.magic_select(img, seed_point, tolerance)

        else:
            return jsonify({'error': 'Invalid selection type'}), 400

        feather = data.get('feather', 0)
        if feather > 0:
            mask = RegionSelector.feather_mask(mask, feather)

        bounds = RegionSelector.get_selection_bounds(mask)

        mask_path = os.path.join(Config.OUTPUT_FOLDER, f"mask_{os.path.basename(filepath)}")
        Image.fromarray(mask).save(mask_path)

        return jsonify({
            'success': True,
            'mask_path': mask_path,
            'bounds': bounds
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@replace_bp.route('/replace-region', methods=['POST'])
def replace_region():
    data = request.json
    base_filepath = data.get('base_filepath')
    replacement_filepath = data.get('replacement_filepath')
    mask_filepath = data.get('mask_filepath')
    blend_edges = data.get('blend_edges', True)
    feather_amount = data.get('feather_amount', 5)

    try:
        base_img = Image.open(base_filepath)
        replacement_img = Image.open(replacement_filepath)
        mask = np.array(Image.open(mask_filepath))

        result = RegionReplacer.replace_region(
            base_img,
            replacement_img,
            mask,
            blend_edges,
            feather_amount
        )

        output_path = os.path.join(Config.OUTPUT_FOLDER, f"replaced_{os.path.basename(base_filepath)}")
        result.save(output_path)

        return jsonify({'success': True, 'path': output_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@replace_bp.route('/fit-and-replace', methods=['POST'])
def fit_and_replace():
    data = request.json
    base_filepath = data.get('base_filepath')
    replacement_filepath = data.get('replacement_filepath')
    x, y, width, height = data.get('x'), data.get('y'), data.get('width'), data.get('height')
    fit_mode = data.get('fit_mode', 'fill')
    opacity = data.get('opacity', 1.0)

    try:
        base_img = Image.open(base_filepath)
        replacement_img = Image.open(replacement_filepath)

        selection_bounds = (x, y, width, height)
        fitted_replacement = RegionReplacer.fit_replacement_to_selection(
            replacement_img,
            selection_bounds,
            fit_mode
        )

        result = RegionReplacer.place_image_at_position(
            base_img,
            fitted_replacement,
            x, y,
            opacity
        )

        output_path = os.path.join(Config.OUTPUT_FOLDER, f"fitted_{os.path.basename(base_filepath)}")
        result.save(output_path)

        return jsonify({'success': True, 'path': output_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
