import numpy as np
from PIL import Image
import cv2

class FormatConverter:
    @staticmethod
    def convert_to_loom_format(image, target_picks):
        img_array = np.array(image)

        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array

        current_height, current_width = gray.shape
        aspect_ratio = current_width / current_height

        target_height = target_picks
        target_width = int(target_picks * aspect_ratio)

        resized = cv2.resize(gray, (target_width, target_height),
                           interpolation=cv2.INTER_LANCZOS4)

        return Image.fromarray(resized)

    @staticmethod
    def convert_to_binary(image, threshold=128):
        img_array = np.array(image)

        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array

        _, binary = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)

        return Image.fromarray(binary)

    @staticmethod
    def apply_dithering(image, method='floyd-steinberg'):
        img_array = np.array(image)

        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array.copy()

        if method == 'floyd-steinberg':
            result = gray.astype(np.float32)
            height, width = result.shape

            for y in range(height - 1):
                for x in range(1, width - 1):
                    old_pixel = result[y, x]
                    new_pixel = 255 if old_pixel > 127 else 0
                    result[y, x] = new_pixel
                    error = old_pixel - new_pixel

                    result[y, x + 1] += error * 7 / 16
                    result[y + 1, x - 1] += error * 3 / 16
                    result[y + 1, x] += error * 5 / 16
                    result[y + 1, x + 1] += error * 1 / 16

            return Image.fromarray(np.clip(result, 0, 255).astype(np.uint8))

        return Image.fromarray(gray)

    @staticmethod
    def create_color_palette(image, num_colors=8):
        img_array = np.array(image)

        if len(img_array.shape) == 2:
            img_array = cv2.cvtColor(img_array, cv2.COLOR_GRAY2RGB)

        pixels = img_array.reshape(-1, 3).astype(np.float32)

        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
        _, labels, palette = cv2.kmeans(pixels, num_colors, None, criteria, 10,
                                       cv2.KMEANS_PP_CENTERS)

        palette = palette.astype(np.uint8)
        quantized = palette[labels.flatten()]
        quantized = quantized.reshape(img_array.shape)

        return Image.fromarray(quantized), palette.tolist()

    @staticmethod
    def prepare_for_weaving(image, target_picks, colors=2):
        converted = FormatConverter.convert_to_loom_format(image, target_picks)

        if colors == 2:
            result = FormatConverter.apply_dithering(converted)
        else:
            result, palette = FormatConverter.create_color_palette(converted, colors)

        return result
