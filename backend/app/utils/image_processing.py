"""Image preprocessing utilities for medical imaging."""
import numpy as np
from PIL import Image
import torch
import torchvision.transforms as transforms
from typing import Tuple


def preprocess_image(image: Image.Image, image_type: str = "xray") -> torch.Tensor:
    """
    Preprocess medical image for model inference.
    
    Args:
        image: PIL Image object
        image_type: Type of medical image (xray, mri, skin)
    
    Returns:
        Preprocessed tensor ready for model input
    """
    # Standard medical image preprocessing
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.Grayscale(num_output_channels=3) if image_type in ["xray", "mri"] else transforms.Lambda(lambda x: x.convert('RGB')),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    tensor = transform(image)
    return tensor.unsqueeze(0)  # Add batch dimension


def tensor_to_image(tensor: torch.Tensor) -> np.ndarray:
    """Convert tensor back to numpy array for visualization."""
    # Remove batch dimension and denormalize
    img = tensor.squeeze(0).cpu()
    img = img.permute(1, 2, 0)
    img = img * torch.tensor([0.229, 0.224, 0.225]) + torch.tensor([0.485, 0.456, 0.406])
    img = torch.clamp(img, 0, 1)
    return img.numpy()



