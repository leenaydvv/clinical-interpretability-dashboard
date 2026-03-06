"""Saliency map and occlusion sensitivity implementations."""
import torch
import torch.nn.functional as F
import numpy as np
from typing import Tuple
import cv2


def generate_saliency_map(model, input_tensor: torch.Tensor, class_idx: int) -> np.ndarray:
    """Generate saliency map using vanilla gradients."""
    model.eval()
    
    # Clone input to avoid modifying original
    input_clone = input_tensor.clone().detach()
    input_clone.requires_grad = True
    
    # Forward pass
    output = model(input_clone)
    
    # Backward pass
    model.zero_grad()
    output[0, class_idx].backward()
    
    # Get gradients
    saliency = input_clone.grad.data.abs()
    saliency = saliency.squeeze(0)
    
    # Aggregate across channels
    saliency = torch.max(saliency, dim=0)[0]
    
    # Normalize
    saliency = saliency.cpu().numpy()
    saliency = cv2.resize(saliency, (224, 224))
    saliency = saliency - saliency.min()
    saliency = saliency / (saliency.max() + 1e-8)
    
    return saliency


def generate_occlusion_sensitivity(model, input_tensor: torch.Tensor, 
                                   class_idx: int, patch_size: int = 16) -> np.ndarray:
    """Generate occlusion sensitivity map."""
    model.eval()
    
    original_output = model(input_tensor)
    original_score = F.softmax(original_output, dim=1)[0, class_idx].item()
    
    occlusion_map = np.zeros((224, 224))
    
    input_np = input_tensor.squeeze(0).cpu().numpy()
    
    # Slide window and occlude
    for i in range(0, 224, patch_size):
        for j in range(0, 224, patch_size):
            # Create occluded input
            occluded_input = input_tensor.clone()
            occluded_input[0, :, i:i+patch_size, j:j+patch_size] = 0
            
            # Get prediction
            with torch.no_grad():
                occluded_output = model(occluded_input)
                occluded_score = F.softmax(occluded_output, dim=1)[0, class_idx].item()
            
            # Calculate sensitivity
            sensitivity = original_score - occluded_score
            occlusion_map[i:i+patch_size, j:j+patch_size] = sensitivity
    
    # Normalize
    occlusion_map = occlusion_map - occlusion_map.min()
    occlusion_map = occlusion_map / (occlusion_map.max() + 1e-8)
    
    return occlusion_map

