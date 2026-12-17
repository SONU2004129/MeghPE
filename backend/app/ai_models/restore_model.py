import cv2
import numpy as np
from PIL import Image
from app.ai_models.base_model import BaseAIModel

class RestoreModel(BaseAIModel):
    """
    OpenCV based image restoration.
    Alternative to GFPGAN/LaMa for environment compatibility.
    """
    
    def __init__(self):
        super().__init__()
        self.is_loaded = True

    def load_model(self) -> None:
        pass

    def process_image(self, image: Image.Image, **kwargs) -> Image.Image:
        img_np = np.array(image)
        
        if img_np.shape[-1] == 4:
            img_np = cv2.cvtColor(img_np, cv2.COLOR_RGBA2RGB)
            
        img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)

        # Denoising to simulate restoration of old/grainy photos
        restored_bgr = cv2.fastNlMeansDenoisingColored(img_bgr, None, 10, 10, 7, 21)

        final_rgb = cv2.cvtColor(restored_bgr, cv2.COLOR_BGR2RGB)
        return Image.fromarray(final_rgb)

    def unload_model(self) -> None:
        pass
