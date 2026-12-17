import rembg
from PIL import Image
from app.ai_models.base_model import BaseAIModel

class BackgroundRemovalModel(BaseAIModel):
    """
    Background removal model using the 'rembg' library (U-2-Net / RMBG).
    """
    
    def __init__(self):
        super().__init__()
        self.session = None

    def load_model(self) -> None:
        if not self.is_loaded:
            # Create a new session, which downloads weights if missing and loads into memory
            self.session = rembg.new_session("u2net")
            self.is_loaded = True

    def process_image(self, image: Image.Image, **kwargs) -> Image.Image:
        if not self.is_loaded:
            self.load_model()
        
        # rembg.remove takes a PIL image or numpy array and returns the same
        # Passing the session avoids reloading weights for every inference
        output = rembg.remove(image, session=self.session)
        return output

    def unload_model(self) -> None:
        self.session = None
        self.is_loaded = False
