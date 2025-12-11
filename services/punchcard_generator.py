import numpy as np
from PIL import Image

class PunchcardGenerator:
    @staticmethod
    def generate_punchcard_data(image):
        img_array = np.array(image)

        if len(img_array.shape) == 3:
            img_array = np.mean(img_array, axis=2).astype(np.uint8)

        binary = (img_array > 127).astype(np.uint8)

        height, width = binary.shape

        punchcard_data = []
        for y in range(height):
            row_data = []
            for x in range(width):
                row_data.append(1 if binary[y, x] == 0 else 0)
            punchcard_data.append(row_data)

        return punchcard_data

    @staticmethod
    def save_punchcard_text(punchcard_data, output_path):
        with open(output_path, 'w') as f:
            for row in punchcard_data:
                f.write(''.join(map(str, row)) + '\n')

        return output_path

    @staticmethod
    def save_punchcard_visual(punchcard_data, output_path, scale=10):
        height = len(punchcard_data)
        width = len(punchcard_data[0]) if height > 0 else 0

        img_height = height * scale
        img_width = width * scale

        img_array = np.ones((img_height, img_width, 3), dtype=np.uint8) * 255

        hole_radius = scale // 3

        for y, row in enumerate(punchcard_data):
            for x, value in enumerate(row):
                if value == 1:
                    center_y = y * scale + scale // 2
                    center_x = x * scale + scale // 2

                    y1 = max(0, center_y - hole_radius)
                    y2 = min(img_height, center_y + hole_radius)
                    x1 = max(0, center_x - hole_radius)
                    x2 = min(img_width, center_x + hole_radius)

                    img_array[y1:y2, x1:x2] = [0, 0, 0]

        for y in range(0, img_height, scale):
            img_array[y, :] = [200, 200, 200]
        for x in range(0, img_width, scale):
            img_array[:, x] = [200, 200, 200]

        pil_image = Image.fromarray(img_array)
        pil_image.save(output_path)

        return output_path

    @staticmethod
    def generate_weaving_instructions(punchcard_data):
        instructions = []
        instructions.append("WEAVING PATTERN INSTRUCTIONS")
        instructions.append("=" * 50)
        instructions.append(f"Total Picks (Rows): {len(punchcard_data)}")
        instructions.append(f"Total Ends (Columns): {len(punchcard_data[0]) if punchcard_data else 0}")
        instructions.append("")
        instructions.append("Pattern Data:")
        instructions.append("1 = Hole (Thread Up)")
        instructions.append("0 = No Hole (Thread Down)")
        instructions.append("")

        for i, row in enumerate(punchcard_data, 1):
            instructions.append(f"Pick {i:4d}: {''.join(map(str, row))}")

        return '\n'.join(instructions)
