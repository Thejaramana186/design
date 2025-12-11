import cv2
import numpy as np
from PIL import Image

class RegionReplacer:
    @staticmethod
    def replace_region(base_image, replacement_image, mask, blend_edges=True, feather_amount=5):
        base_array = np.array(base_image)
        replacement_array = np.array(replacement_image)

        if base_array.shape[:2] != replacement_array.shape[:2]:
            replacement_array = cv2.resize(replacement_array,
                                         (base_array.shape[1], base_array.shape[0]))

        if len(base_array.shape) == 2:
            base_array = cv2.cvtColor(base_array, cv2.COLOR_GRAY2RGB)
        if len(replacement_array.shape) == 2:
            replacement_array = cv2.cvtColor(replacement_array, cv2.COLOR_GRAY2RGB)

        if mask.shape[:2] != base_array.shape[:2]:
            mask = cv2.resize(mask, (base_array.shape[1], base_array.shape[0]))

        if blend_edges and feather_amount > 0:
            mask_float = mask.astype(np.float32) / 255.0
            mask_float = cv2.GaussianBlur(mask_float,
                                         (feather_amount * 2 + 1, feather_amount * 2 + 1), 0)
        else:
            mask_float = mask.astype(np.float32) / 255.0

        mask_3channel = np.stack([mask_float] * 3, axis=2)

        result = (base_array * (1 - mask_3channel) +
                 replacement_array * mask_3channel).astype(np.uint8)

        return Image.fromarray(result)

    @staticmethod
    def fit_replacement_to_selection(replacement_image, selection_bounds, fit_mode='fill'):
        x, y, w, h = selection_bounds
        replacement_array = np.array(replacement_image)

        if fit_mode == 'fill':
            resized = cv2.resize(replacement_array, (w, h))
        elif fit_mode == 'fit':
            aspect = replacement_array.shape[1] / replacement_array.shape[0]
            target_aspect = w / h

            if aspect > target_aspect:
                new_w = w
                new_h = int(w / aspect)
            else:
                new_h = h
                new_w = int(h * aspect)

            resized = cv2.resize(replacement_array, (new_w, new_h))
        else:
            resized = replacement_array

        return Image.fromarray(resized)

    @staticmethod
    def place_image_at_position(base_image, replacement_image, x, y, opacity=1.0):
        base_array = np.array(base_image).copy()
        replacement_array = np.array(replacement_image)

        h, w = replacement_array.shape[:2]

        y1, y2 = max(0, y), min(base_array.shape[0], y + h)
        x1, x2 = max(0, x), min(base_array.shape[1], x + w)

        ry1, ry2 = max(0, -y), h - max(0, (y + h) - base_array.shape[0])
        rx1, rx2 = max(0, -x), w - max(0, (x + w) - base_array.shape[1])

        if len(base_array.shape) == 2:
            base_array = cv2.cvtColor(base_array, cv2.COLOR_GRAY2RGB)
        if len(replacement_array.shape) == 2:
            replacement_array = cv2.cvtColor(replacement_array, cv2.COLOR_GRAY2RGB)

        roi = base_array[y1:y2, x1:x2]
        replacement_roi = replacement_array[ry1:ry2, rx1:rx2]

        blended = cv2.addWeighted(roi, 1 - opacity, replacement_roi, opacity, 0)
        base_array[y1:y2, x1:x2] = blended

        return Image.fromarray(base_array)
