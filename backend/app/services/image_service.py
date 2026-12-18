import cv2
import numpy as np
from PIL import Image
from psd_tools import PSDImage
from app.ai_models.bg_remove_model import BackgroundRemovalModel
from app.ai_models.enhance_model import EnhanceModel
from app.ai_models.restore_model import RestoreModel
from app.ai_models.colorize_model import ColorizeModel
from app.ai_models.vectorize_model import VectorizeModel, VectorPreset
from app.storage.local_storage import LocalStorage

bg_remove_model = BackgroundRemovalModel()
enhance_model = EnhanceModel()
restore_model = RestoreModel()
colorize_model = ColorizeModel()
vectorize_model = VectorizeModel()


def _lettering_mask(image: Image.Image) -> np.ndarray | None:
    """Find a row of large gold or orange glyphs on transparent badge artwork."""
    rgba = np.asarray(image)
    red, green, blue, alpha = cv2.split(rgba)
    if alpha.min() == 255:
        return None
    width, height = image.size
    visible = alpha > 0
    yellow = (red > 200) & (green > 165) & ((blue < 140) | ((red > 215) & (green > 200)))
    orange = (red > 175) & (green < 100) & (blue < 55)
    for gold, fill in ((True, yellow), (False, orange)):
        _, labels, stats, _ = cv2.connectedComponentsWithStats(
            (fill & (alpha > 20)).astype(np.uint8)
        )
        candidates = [
            i for i, (x, y, w, h, area) in enumerate(stats) if i
            and height * .1 <= h <= height * .4 and .18 <= w / h <= 1.4
            and y + h > height * .55 and area > max(8, w * h * .25)
        ]
        for seed in sorted(candidates, key=lambda i: stats[i, 1], reverse=True):
            _, top, _, size, _ = stats[seed]
            row = [i for i in candidates if abs(stats[i, 1] - top) < size * .3
                   and abs(stats[i, 3] - size) < size * .25]
            if len(row) < 3:
                continue
            left = min(stats[i, 0] for i in row)
            right = max(stats[i, 0] + stats[i, 2] for i in row)
            if right - left < width * .35:
                continue

            # Scale edge and shadow widths to the measured letter height.
            radius = max(1, round(size * .06))
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * radius + 1,) * 2)
            core = np.isin(labels, row).astype(np.uint8)
            core = cv2.morphologyEx(core, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
            nearby = cv2.dilate(core, kernel).astype(bool)
            warm = (red > 150) & (red > cv2.add(green, 50))
            mask = core.astype(bool) | (nearby & (warm | yellow))
            if gold:
                mask[:min(stats[i, 1] for i in row)] = False
                # Include the detached shadow only for a bottom-aligned word.
                baseline = max(stats[i, 1] + stats[i, 3] for i in row)
                if np.where(visible.any(axis=1))[0][-1] <= baseline + size * .2:
                    start = int(np.median(stats[row, 1] + stats[row, 3]) - size * .25)
                    mask[start:, max(0, left - radius):right + radius] = True
            else:
                shadow = (red > 65) & (green < 45) & (blue < 35)
                mask |= cv2.dilate(core, kernel, iterations=2).astype(bool) & shadow
            mask &= visible
            # Collect isolated outline fragments, but leave larger artwork
            # visible through counters such as the center of an O or D.
            rest = (visible & ~mask).astype(np.uint8)
            _, ids, regions, _ = cv2.connectedComponentsWithStats(rest)
            small = regions[:, cv2.CC_STAT_AREA] <= radius * radius * 2
            small[0] = False
            mask |= small[ids] & cv2.dilate(core, kernel, iterations=3).astype(bool)
            if (visible & ~mask).any():
                return mask
    return None

def _add_artwork_layers(document: PSDImage, original: Image.Image) -> None:
    reference = document.create_pixel_layer(original, name="Original (reference)")
    reference.visible = False
    mask = _lettering_mask(original)
    if mask is None:
        document.create_pixel_layer(original, name="Main artwork")
        return

    pixels = np.asarray(original)
    for selected, name in ((~mask, "Main artwork"), (mask, "Lettering")):
        layer = pixels.copy()
        layer[~selected] = 0
        document.create_pixel_layer(Image.fromarray(layer), name=name)


class ImageService:
    @staticmethod
    def process_export_psd(input_file_path: str, mode: str = "default") -> str:
        output_path = LocalStorage.get_temp_path(prefix="layered_", ext=".psd")
        try:
            with Image.open(input_file_path) as source:
                background = source.convert("RGBA")
            document = PSDImage.new("RGBA", background.size)
            if mode == "layers":
                _add_artwork_layers(document, background)
            else:
                foreground = bg_remove_model.process_image(background.copy())
                if foreground.size != background.size:
                    raise ValueError("Foreground dimensions do not match the original")
                document.create_pixel_layer(background, name="Background")
                document.create_pixel_layer(foreground, name="Foreground")
            document.save(output_path)
            return output_path
        except Exception:
            LocalStorage.delete_file(output_path)
            raise
        finally:
            LocalStorage.delete_file(input_file_path)

    @staticmethod
    def process_export_ai(input_file_path: str, preset: VectorPreset = "detailed") -> str:
        output_path = LocalStorage.get_temp_path(prefix="vector_", ext=".ai")
        try:
            with Image.open(input_file_path) as source:
                vectorize_model.export_ai(source.convert("RGBA"), output_path, preset=preset)
            return output_path
        except Exception:
            LocalStorage.delete_file(output_path)
            raise
        finally:
            LocalStorage.delete_file(input_file_path)

    @staticmethod
    def process_background_removal(input_file_path: str) -> str:
        try:
            input_image = Image.open(input_file_path)
            if input_image.mode not in ("RGB", "RGBA"):
                input_image = input_image.convert("RGBA")
            output_image = bg_remove_model.process_image(input_image)
            output_path = LocalStorage.get_temp_path(prefix="bg_removed_", ext=".png")
            output_image.save(output_path, format="PNG")
            return output_path
        finally:
            LocalStorage.delete_file(input_file_path)

    @staticmethod
    def process_enhance(input_file_path: str) -> str:
        try:
            input_image = Image.open(input_file_path)
            if input_image.mode not in ("RGB", "RGBA"):
                input_image = input_image.convert("RGB")
            output_image = enhance_model.process_image(input_image)
            output_path = LocalStorage.get_temp_path(prefix="enhanced_", ext=".jpg")
            output_image.save(output_path, format="JPEG", quality=95)
            return output_path
        finally:
            LocalStorage.delete_file(input_file_path)

    @staticmethod
    def process_restore(input_file_path: str) -> str:
        try:
            input_image = Image.open(input_file_path)
            if input_image.mode not in ("RGB", "RGBA"):
                input_image = input_image.convert("RGB")
            output_image = restore_model.process_image(input_image)
            output_path = LocalStorage.get_temp_path(prefix="restored_", ext=".jpg")
            output_image.save(output_path, format="JPEG", quality=95)
            return output_path
        finally:
            LocalStorage.delete_file(input_file_path)

    @staticmethod
    def process_colorize(input_file_path: str) -> str:
        try:
            input_image = Image.open(input_file_path)
            if input_image.mode not in ("RGB", "RGBA"):
                input_image = input_image.convert("RGB")
            output_image = colorize_model.process_image(input_image)
            output_path = LocalStorage.get_temp_path(prefix="colorized_", ext=".jpg")
            output_image.save(output_path, format="JPEG", quality=95)
            return output_path
        finally:
            LocalStorage.delete_file(input_file_path)

    @staticmethod
    def process_vectorize(input_file_path: str, preset: VectorPreset = "detailed") -> str:
        try:
            with Image.open(input_file_path) as source:
                return vectorize_model.process_image(source.convert("RGBA"), preset=preset)
        finally:
            LocalStorage.delete_file(input_file_path)
