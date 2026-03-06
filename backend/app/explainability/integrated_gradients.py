"""Integrated Gradients implementation for explainability."""
import torch
import torch.nn.functional as F
import numpy as np
from typing import Tuple
import cv2


def generate_integrated_gradients(model, input_tensor: torch.Tensor, 
                                  class_idx: int, steps: int = 50) -> np.ndarray:
    """
    Generate Integrated Gradients attribution map.
    
    Args:
        model: PyTorch model
        input_tensor: Input image tensor
        class_idx: Target class index
        steps: Number of interpolation steps
    
    Returns:
        Integrated gradients attribution map
    """
    model.eval()
    
    # Create baseline (black image)
    baseline = torch.zeros_like(input_tensor)
    
    # Interpolate between baseline and input
    alphas = torch.linspace(0, 1, steps)
    
    gradients = []
    
    for alpha in alphas:
        # Create interpolated input
        interpolated = baseline + alpha * (input_tensor - baseline)
        interpolated.requires_grad = True
        
        # Forward pass
        output = model(interpolated)
        
        # Backward pass
        model.zero_grad()
        output[0, class_idx].backward()
        
        # Get gradients
        grad = interpolated.grad.data
        gradients.append(grad)
    
    # Average gradients
    avg_gradients = torch.stack(gradients).mean(dim=0)
    
    # Multiply by input difference
    integrated_grad = avg_gradients * (input_tensor - baseline)
    
    # Aggregate across channels
    integrated_grad = integrated_grad.squeeze(0)
    integrated_grad = torch.sum(integrated_grad.abs(), dim=0)
    
    # Normalize
    integrated_grad = integrated_grad.cpu().numpy()
    integrated_grad = cv2.resize(integrated_grad, (224, 224))
    integrated_grad = integrated_grad - integrated_grad.min()
    integrated_grad = integrated_grad / (integrated_grad.max() + 1e-8)
    
    return integrated_grad



