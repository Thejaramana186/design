import cv2
import numpy as np
from PIL import Image

class RegionSelector:
    @staticmethod
    def create_mask_from_coordinates(image_shape, coordinates):
        mask = np.zeros(image_shape[:2], dtype=np.uint8)
        points = np.array(coordinates, dtype=np.int32)
        cv2.fillPoly(mask, [points], 255)
        return mask

    @staticmethod
    def create_rectangle_mask(image_shape, x, y, width, height):
        mask = np.zeros(image_shape[:2], dtype=np.uint8)
        cv2.rectangle(mask, (x, y), (x + width, y + height), 255, -1)
        return mask

    @staticmethod
    def magic_select(image, seed_point, tolerance=30):
        img_array = np.array(image)

        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array

        h, w = gray.shape
        mask = np.zeros((h + 2, w + 2), np.uint8)

        flood_fill_flags = (4 | cv2.FLOODFILL_FIXED_RANGE | cv2.FLOODFILL_MASK_ONLY | (255 << 8))

        cv2.floodFill(gray, mask, seed_point, 255, tolerance, tolerance, flood_fill_flags)

        return mask[1:-1, 1:-1]

    @staticmethod
    def feather_mask(mask, feather_amount=10):
        if feather_amount > 0:
            mask_float = mask.astype(np.float32) / 255.0
            mask_float = cv2.GaussianBlur(mask_float, (feather_amount * 2 + 1, feather_amount * 2 + 1), 0)
            return (mask_float * 255).astype(np.uint8)
        return mask

    @staticmethod
    def get_selection_bounds(mask):
        coords = cv2.findNonZero(mask)
        if coords is not None:
            x, y, w, h = cv2.boundingRect(coords)
            return x, y, w, h
        return None
