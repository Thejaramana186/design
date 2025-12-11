import struct
import numpy as np
from PIL import Image

class BMPWriter:
    @staticmethod
    def write_1bit_bmp(image, output_path):
        img_array = np.array(image)

        if len(img_array.shape) == 3:
            img_array = np.mean(img_array, axis=2).astype(np.uint8)

        binary = (img_array > 127).astype(np.uint8)

        height, width = binary.shape

        row_size = ((width + 31) // 32) * 4

        pixel_data_size = row_size * height
        file_size = 14 + 40 + 8 + pixel_data_size

        with open(output_path, 'wb') as f:
            f.write(b'BM')
            f.write(struct.pack('<I', file_size))
            f.write(struct.pack('<I', 0))
            f.write(struct.pack('<I', 62))

            f.write(struct.pack('<I', 40))
            f.write(struct.pack('<i', width))
            f.write(struct.pack('<i', height))
            f.write(struct.pack('<H', 1))
            f.write(struct.pack('<H', 1))
            f.write(struct.pack('<I', 0))
            f.write(struct.pack('<I', pixel_data_size))
            f.write(struct.pack('<i', 2835))
            f.write(struct.pack('<i', 2835))
            f.write(struct.pack('<I', 2))
            f.write(struct.pack('<I', 2))

            f.write(struct.pack('<I', 0x00000000))
            f.write(struct.pack('<I', 0x00FFFFFF))

            for y in range(height - 1, -1, -1):
                row_bytes = bytearray(row_size)
                for x in range(width):
                    if binary[y, x] == 0:
                        byte_index = x // 8
                        bit_index = 7 - (x % 8)
                        row_bytes[byte_index] |= (1 << bit_index)
                f.write(row_bytes)

        return output_path

    @staticmethod
    def write_8bit_bmp(image, output_path):
        img_array = np.array(image)

        if len(img_array.shape) == 3:
            img_array = np.mean(img_array, axis=2).astype(np.uint8)

        pil_image = Image.fromarray(img_array)
        pil_image.save(output_path, 'BMP')

        return output_path

    @staticmethod
    def write_24bit_bmp(image, output_path):
        img_array = np.array(image)

        if len(img_array.shape) == 2:
            img_array = np.stack([img_array] * 3, axis=2)

        pil_image = Image.fromarray(img_array, 'RGB')
        pil_image.save(output_path, 'BMP')

        return output_path
