import os
from PIL import Image
import vtracer
from app.ai_models.base_model import BaseAIModel
from app.storage.local_storage import LocalStorage

class VectorizeModel(BaseAIModel):
    """
    Converts raster images to SVG using vtracer.
    vtracer works directly on file paths rather than PIL images in memory,
    so we handle temporary files within the process_image wrapper if needed,
    or bypass PIL and work directly with paths in the ImageService.
    """
    
    def __init__(self):
        super().__init__()
        self.is_loaded = True

    def load_model(self) -> None:
        pass

    def process_image(self, image: Image.Image, **kwargs) -> str:
        # Upscale the image by 2x before vectorizing. 
        # This gives the mathematical algorithm much more data to work with, 
        # allowing it to easily read and trace tiny details like small text.
        width, height = image.size
        # Limit max size to prevent memory explosion on huge images, but 2x for normal images
        if width * height < 4000000: # ~2 megapixels limit for 2x upscale
            image = image.resize((width * 2, height * 2), Image.LANCZOS)

        # Save input to a temp file
        temp_in = LocalStorage.get_temp_path(prefix="vt_in_", ext=".png")
        image.save(temp_in, format="PNG")
        
        temp_out = LocalStorage.get_temp_path(prefix="vt_out_", ext=".svg")
        
        try:
            # Convert to SVG with extreme precision settings
            vtracer.convert_image_to_svg_py(
                temp_in,
                temp_out,
                colormode='color',
                hierarchical='stacked',
                mode='polygon',          # 'polygon' traces exact edges instead of forcing smooth curves
                filter_speckle=1,        
                color_precision=8,       
                layer_difference=8,      # Even finer color layers (was 12)
                corner_threshold=15,     # Keep all sharp corners for text (was 30)
                length_threshold=1.0,    # Allow the shortest possible segments (was 1.5)
                max_iterations=10,
                splice_threshold=45,
                path_precision=8
            )
            return temp_out
        finally:
            # Clean up the intermediate input file
            LocalStorage.delete_file(temp_in)

    def unload_model(self) -> None:
        pass
