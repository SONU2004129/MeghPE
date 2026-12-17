from abc import ABC, abstractmethod
from typing import Any
from PIL import Image

class BaseAIModel(ABC):
    """
    Abstract Base Class for all AI Models in MeghPE.
    Ensures a consistent interface for loading models and performing inferences.
    """
    
    def __init__(self):
        self.is_loaded = False
        self.device = "cpu" # Default to CPU, can be overridden if CUDA is available

    @abstractmethod
    def load_model(self) -> None:
        """
        Load the model weights into memory.
        Should handle fallback to CPU if GPU is unavailable.
        """
        pass

    @abstractmethod
    def process_image(self, image: Image.Image, **kwargs: Any) -> Image.Image:
        """
        Process an image using the loaded model.
        """
        pass
    
    def unload_model(self) -> None:
        """
        Unload the model to free up memory.
        """
        self.is_loaded = False
        # Implementation depends on the framework (PyTorch, ONNX, etc.)
