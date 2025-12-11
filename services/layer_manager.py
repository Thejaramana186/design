import numpy as np
from PIL import Image
import cv2

class Layer:
    def __init__(self, image, name="Layer", opacity=1.0, visible=True, blend_mode='normal'):
        self.image = image
        self.name = name
        self.opacity = opacity
        self.visible = visible
        self.blend_mode = blend_mode
        self.id = id(self)

    def get_array(self):
        return np.array(self.image)

class LayerManager:
    def __init__(self, base_image):
        self.layers = [Layer(base_image, "Background")]
        self.active_layer_index = 0

    def add_layer(self, image, name="New Layer", opacity=1.0):
        layer = Layer(image, name, opacity)
        self.layers.append(layer)
        self.active_layer_index = len(self.layers) - 1
        return layer

    def remove_layer(self, index):
        if len(self.layers) > 1 and 0 <= index < len(self.layers):
            self.layers.pop(index)
            if self.active_layer_index >= len(self.layers):
                self.active_layer_index = len(self.layers) - 1
            return True
        return False

    def set_layer_opacity(self, index, opacity):
        if 0 <= index < len(self.layers):
            self.layers[index].opacity = max(0.0, min(1.0, opacity))

    def set_layer_visibility(self, index, visible):
        if 0 <= index < len(self.layers):
            self.layers[index].visible = visible

    def move_layer(self, from_index, to_index):
        if 0 <= from_index < len(self.layers) and 0 <= to_index < len(self.layers):
            layer = self.layers.pop(from_index)
            self.layers.insert(to_index, layer)
            self.active_layer_index = to_index

    def merge_layers(self, index1, index2):
        if 0 <= index1 < len(self.layers) and 0 <= index2 < len(self.layers):
            layer1 = self.layers[index1]
            layer2 = self.layers[index2]

            merged = self._blend_layers([layer1, layer2])

            new_layer = Layer(merged, f"{layer1.name} + {layer2.name}")

            indices = sorted([index1, index2], reverse=True)
            for idx in indices:
                self.layers.pop(idx)

            self.layers.insert(min(index1, index2), new_layer)
            self.active_layer_index = min(index1, index2)

            return new_layer

    def flatten(self):
        result = self._blend_layers(self.layers)
        self.layers = [Layer(result, "Flattened")]
        self.active_layer_index = 0
        return result

    def get_composite(self):
        return self._blend_layers(self.layers)

    def _blend_layers(self, layers):
        if not layers:
            return None

        visible_layers = [l for l in layers if l.visible]
        if not visible_layers:
            return layers[0].image

        base = visible_layers[0].get_array().copy()
        if len(base.shape) == 2:
            base = cv2.cvtColor(base, cv2.COLOR_GRAY2RGB)

        result = base.astype(np.float32)

        for layer in visible_layers[1:]:
            layer_array = layer.get_array()

            if layer_array.shape[:2] != result.shape[:2]:
                layer_array = cv2.resize(layer_array, (result.shape[1], result.shape[0]))

            if len(layer_array.shape) == 2:
                layer_array = cv2.cvtColor(layer_array, cv2.COLOR_GRAY2RGB)

            layer_array = layer_array.astype(np.float32)

            if layer.blend_mode == 'normal':
                alpha = layer.opacity
                result = result * (1 - alpha) + layer_array * alpha
            elif layer.blend_mode == 'multiply':
                result = (result * layer_array * layer.opacity) / 255.0
            elif layer.blend_mode == 'screen':
                result = 255 - ((255 - result) * (255 - layer_array) * layer.opacity) / 255.0

        return Image.fromarray(result.astype(np.uint8))
