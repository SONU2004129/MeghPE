import os
from PIL import Image
from app.ai_models.bg_remove_model import BackgroundRemovalModel
from app.ai_models.enhance_model import EnhanceModel
from app.ai_models.restore_model import RestoreModel
from app.ai_models.colorize_model import ColorizeModel
from app.ai_models.vectorize_model import VectorizeModel
from app.storage.local_storage import LocalStorage

bg_remove_model = BackgroundRemovalModel()
enhance_model = EnhanceModel()
restore_model = RestoreModel()
colorize_model = ColorizeModel()
vectorize_model = VectorizeModel()

class ImageService:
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
    def process_vectorize(input_file_path: str) -> str:
        try:
            input_image = Image.open(input_file_path)
            if input_image.mode not in ("RGB", "RGBA"):
                input_image = input_image.convert("RGB")
            # vectorize_model returns the string path to the SVG directly
            output_path = vectorize_model.process_image(input_image)
            return output_path
        finally:
            LocalStorage.delete_file(input_file_path)
