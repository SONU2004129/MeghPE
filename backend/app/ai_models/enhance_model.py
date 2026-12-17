import cv2
import numpy as np
from PIL import Image
from app.ai_models.base_model import BaseAIModel

class EnhanceModel(BaseAIModel):
    """
    Image enhancement using OpenCV's detailEnhance.
    Used as an alternative because RealESRGAN dependencies are incompatible with modern Python versions.
    """
    
    def __init__(self):
        super().__init__()
        self.is_loaded = True # OpenCV functions don't require heavy model loading in this mode

    def load_model(self) -> None:
        pass

    def process_image(self, image: Image.Image, **kwargs) -> Image.Image:
        # Convert PIL Image to OpenCV format (numpy array, BGR)
        img_np = np.array(image)
        
        # Handle RGBA images by converting to RGB first
        if img_np.shape[-1] == 4:
            img_np = cv2.cvtColor(img_np, cv2.COLOR_RGBA2RGB)
            
        img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)

        # Apply detail enhancement
        # sigma_s controls the size of the neighborhood. 
        # sigma_r controls how much colors within the neighborhood will be averaged together.
        enhanced_bgr = cv2.detailEnhance(img_bgr, sigma_s=10, sigma_r=0.15)
        
        # Sharpen the image slightly using a kernel
        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        sharpened = cv2.filter2D(enhanced_bgr, -1, kernel)
        
        # Blend enhanced and sharpened for a balanced look
        final_bgr = cv2.addWeighted(enhanced_bgr, 0.7, sharpened, 0.3, 0)

        # Convert back to PIL Image
        final_rgb = cv2.cvtColor(final_bgr, cv2.COLOR_BGR2RGB)
        
        # If original was RGBA, we can theoretically restore the alpha channel, but for enhancement we usually return RGB
        return Image.fromarray(final_rgb)

    def unload_model(self) -> None:
        pass
