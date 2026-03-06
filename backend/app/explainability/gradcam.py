"""Grad-CAM and Grad-CAM++ implementations for explainability - Fixed version."""
import torch
import torch.nn.functional as F
import numpy as np
from typing import Tuple
import cv2


class GradCAM:
    """Grad-CAM implementation for visualizing model attention."""
    
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        self.handles = []
        
        # Register hooks - use register_backward_hook to avoid in-place issues
        self.handles.append(self.target_layer.register_forward_hook(self.save_activation))
        self.handles.append(self.target_layer.register_backward_hook(self.save_gradient))
    
    def save_activation(self, module, input, output):
        # Clone immediately to avoid in-place modification issues
        if isinstance(output, torch.Tensor):
            self.activations = output.clone().detach()
        else:
            self.activations = output
    
    def save_gradient(self, module, grad_input, grad_output):
        # CRITICAL: Clone immediately in hook to avoid in-place modification
        # This must be done here, not later, to prevent the autograd error
        if grad_output is not None and len(grad_output) > 0:
            if grad_output[0] is not None:
                # Clone and detach immediately to break computation graph
                self.gradients = grad_output[0].clone().detach()
            else:
                self.gradients = None
        else:
            self.gradients = None
    
    def __del__(self):
        # Clean up hooks
        for handle in self.handles:
            try:
                handle.remove()
            except:
                pass
    
    def generate(self, input_tensor: torch.Tensor, class_idx: int) -> np.ndarray:
        """Generate Grad-CAM heatmap."""
        self.model.eval()
        
        # Reset gradients and activations
        self.gradients = None
        self.activations = None
        
        # Forward pass
        output = self.model(input_tensor)
        
        # Backward pass
        self.model.zero_grad()
        one_hot = torch.zeros_like(output)
        one_hot[0][class_idx] = 1
        
        # Use retain_graph=False to avoid issues
        output.backward(gradient=one_hot, retain_graph=False)
        
        # Check if gradients and activations were captured
        if self.gradients is None or self.activations is None:
            raise ValueError("Failed to capture gradients or activations. Check target layer.")
        
        # Gradients and activations are already cloned in hooks
        gradients = self.gradients
        activations = self.activations
        
        # Remove batch dimension if present
        if len(gradients.shape) == 4:
            gradients = gradients[0]
        if len(activations.shape) == 4:
            activations = activations[0]
        
        # Calculate weights (average gradients over spatial dimensions)
        if len(gradients.shape) == 3:
            # 3D: [channels, height, width]
            weights = torch.mean(gradients, dim=(1, 2), keepdim=True)
            cam = torch.sum(weights * activations, dim=0)
        else:
            # Fallback
            weights = torch.mean(gradients.view(gradients.size(0), -1), dim=1, keepdim=True)
            cam = torch.sum(weights.view(-1, 1, 1) * activations, dim=0)
        
        cam = F.relu(cam)
        
        # Normalize
        cam = cam.detach().cpu().numpy()
        if len(cam.shape) > 2:
            cam = cam[0]  # Take first channel if multi-channel
        cam = cv2.resize(cam, (224, 224))
        cam = cam - cam.min()
        cam = cam / (cam.max() + 1e-8)
        
        return cam


class GradCAMPlusPlus(GradCAM):
    """Grad-CAM++ implementation with improved localization."""
    
    def generate(self, input_tensor: torch.Tensor, class_idx: int) -> np.ndarray:
        """Generate Grad-CAM++ heatmap."""
        self.model.eval()
        
        # Reset gradients and activations
        self.gradients = None
        self.activations = None
        
        # Forward pass
        output = self.model(input_tensor)
        
        # Backward pass
        self.model.zero_grad()
        one_hot = torch.zeros_like(output)
        one_hot[0][class_idx] = 1
        output.backward(gradient=one_hot, retain_graph=False)
        
        # Check if gradients and activations were captured
        if self.gradients is None or self.activations is None:
            raise ValueError("Failed to capture gradients or activations. Check target layer.")
        
        # Gradients and activations are already cloned in hooks
        gradients = self.gradients
        activations = self.activations
        
        # Remove batch dimension if present
        if len(gradients.shape) == 4:
            gradients = gradients[0]
        if len(activations.shape) == 4:
            activations = activations[0]
        
        # Grad-CAM++ specific calculation
        if len(gradients.shape) == 3:
            # 3D: [channels, height, width]
            alpha = torch.sum(gradients, dim=(1, 2), keepdim=True) / (
                torch.sum(gradients * activations, dim=(1, 2), keepdim=True) + 1e-8
            )
            weights = torch.sum(alpha * F.relu(gradients), dim=(1, 2), keepdim=True)
            cam = torch.sum(weights * activations, dim=0)
        else:
            # Fallback for other shapes
            alpha = torch.sum(gradients.view(gradients.size(0), -1), dim=1, keepdim=True) / (
                torch.sum((gradients * activations).view(gradients.size(0), -1), dim=1, keepdim=True) + 1e-8
            )
            weights = torch.sum(alpha.view(-1, 1, 1) * F.relu(gradients), dim=0)
            cam = torch.sum(weights.unsqueeze(0) * activations, dim=0)
        
        cam = F.relu(cam)
        
        # Normalize
        cam = cam.detach().cpu().numpy()
        if len(cam.shape) > 2:
            cam = cam[0]  # Take first channel if multi-channel
        cam = cv2.resize(cam, (224, 224))
        cam = cam - cam.min()
        cam = cam / (cam.max() + 1e-8)
        
        return cam


def apply_colormap(heatmap: np.ndarray, original_image: np.ndarray) -> np.ndarray:
    """Apply colormap to heatmap and overlay on original image."""
    heatmap_uint8 = (heatmap * 255).astype(np.uint8)
    colored_heatmap = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
    
    # Resize original image if needed
    if original_image.shape[:2] != (224, 224):
        original_image = cv2.resize(original_image, (224, 224))
    
    # Convert to RGB if needed
    if len(original_image.shape) == 2:
        original_image = cv2.cvtColor(original_image, cv2.COLOR_GRAY2RGB)
    
    # Overlay
    overlay = cv2.addWeighted(original_image, 0.6, colored_heatmap, 0.4, 0)
    return overlay

