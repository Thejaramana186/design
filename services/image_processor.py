import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

class ImageProcessor:
    @staticmethod
    def crop(image, x, y, width, height):
        return image.crop((x, y, x + width, y + height))

    @staticmethod
    def resize(image, width, height, maintain_aspect=False):
        if maintain_aspect:
            image.thumbnail((width, height), Image.Resampling.LANCZOS)
            return image
        return image.resize((width, height), Image.Resampling.LANCZOS)

    @staticmethod
    def rotate(image, angle, expand=True):
        return image.rotate(angle, expand=expand, resample=Image.Resampling.BICUBIC)

    @staticmethod
    def flip(image, direction='horizontal'):
        if direction == 'horizontal':
            return image.transpose(Image.FLIP_LEFT_RIGHT)
        elif direction == 'vertical':
            return image.transpose(Image.FLIP_TOP_BOTTOM)
        return image

    @staticmethod
    def adjust_brightness(image, factor):
        enhancer = ImageEnhance.Brightness(image)
        return enhancer.enhance(factor)

    @staticmethod
    def adjust_contrast(image, factor):
        enhancer = ImageEnhance.Contrast(image)
        return enhancer.enhance(factor)

    @staticmethod
    def adjust_saturation(image, factor):
        enhancer = ImageEnhance.Color(image)
        return enhancer.enhance(factor)

    @staticmethod
    def blur(image, radius=5):
        return image.filter(ImageFilter.GaussianBlur(radius))

    @staticmethod
    def sharpen(image, factor=1.5):
        enhancer = ImageEnhance.Sharpness(image)
        return enhancer.enhance(factor)

    @staticmethod
    def apply_filter(image, filter_name):
        filters = {
            'blur': ImageFilter.BLUR,
            'contour': ImageFilter.CONTOUR,
            'detail': ImageFilter.DETAIL,
            'edge_enhance': ImageFilter.EDGE_ENHANCE,
            'emboss': ImageFilter.EMBOSS,
            'find_edges': ImageFilter.FIND_EDGES,
            'smooth': ImageFilter.SMOOTH,
            'sharpen': ImageFilter.SHARPEN
        }

        if filter_name in filters:
            return image.filter(filters[filter_name])
        return image

    @staticmethod
    def clone_stamp(image, source_point, target_point, brush_size=50):
        img_array = np.array(image).copy()
        sx, sy = source_point
        tx, ty = target_point

        half_size = brush_size // 2

        y1_src = max(0, sy - half_size)
        y2_src = min(img_array.shape[0], sy + half_size)
        x1_src = max(0, sx - half_size)
        x2_src = min(img_array.shape[1], sx + half_size)

        source_region = img_array[y1_src:y2_src, x1_src:x2_src].copy()

        y1_tgt = max(0, ty - half_size)
        y2_tgt = min(img_array.shape[0], ty + half_size)
        x1_tgt = max(0, tx - half_size)
        x2_tgt = min(img_array.shape[1], tx + half_size)

        h = min(source_region.shape[0], y2_tgt - y1_tgt)
        w = min(source_region.shape[1], x2_tgt - x1_tgt)

        mask = np.zeros((h, w), dtype=np.float32)
        center = (w // 2, h // 2)
        radius = min(w, h) // 2
        cv2.circle(mask, center, radius, 1, -1)
        mask = cv2.GaussianBlur(mask, (21, 21), 0)

        if len(img_array.shape) == 3:
            mask = np.stack([mask] * img_array.shape[2], axis=2)

        img_array[y1_tgt:y1_tgt+h, x1_tgt:x1_tgt+w] = (
            img_array[y1_tgt:y1_tgt+h, x1_tgt:x1_tgt+w] * (1 - mask) +
            source_region[:h, :w] * mask
        ).astype(np.uint8)

        return Image.fromarray(img_array)
