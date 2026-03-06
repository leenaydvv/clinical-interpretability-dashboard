"""Model loading and inference for medical imaging."""
import torch
import torch.nn as nn
from torchvision import models
from typing import Dict, Tuple, Optional
import numpy as np
from pathlib import Path
import os


def _get_densenet121_backbone():
    """Load DenseNet121 backbone (supports torchvision 0.13+ weights API)."""
    try:
        weights = getattr(models, "DenseNet121_Weights", None)
        if weights is not None:
            return models.densenet121(weights=weights.IMAGENET1K_V1)
    except (AttributeError, TypeError):
        pass
    return models.densenet121(pretrained=True)


def _get_resnet50_backbone():
    """Load ResNet50 backbone (supports torchvision 0.13+ weights API)."""
    try:
        weights = getattr(models, "ResNet50_Weights", None)
        if weights is not None:
            return models.resnet50(weights=weights.IMAGENET1K_V1)
    except (AttributeError, TypeError):
        pass
    return models.resnet50(pretrained=True)


class MedicalImageClassifier(nn.Module):
    """Wrapper for pretrained models with explainability support."""
    
    def __init__(self, model_name: str = "densenet121", num_classes: int = 3):
        super().__init__()
        self.model_name = model_name
        
        if model_name == "densenet121":
            self.backbone = _get_densenet121_backbone()
            num_features = self.backbone.classifier.in_features
            self.backbone.classifier = nn.Linear(num_features, num_classes)
        elif model_name == "resnet50":
            self.backbone = _get_resnet50_backbone()
            num_features = self.backbone.fc.in_features
            self.backbone.fc = nn.Linear(num_features, num_classes)
        else:
            raise ValueError(f"Unsupported model: {model_name}")
    
    def forward(self, x):
        return self.backbone(x)
    
    def get_features(self, x):
        """Extract intermediate features for explainability."""
        if self.model_name == "densenet121":
            features = self.backbone.features(x)
            return features
        elif self.model_name == "resnet50":
            x = self.backbone.conv1(x)
            x = self.backbone.bn1(x)
            x = self.backbone.relu(x)
            x = self.backbone.maxpool(x)
            x = self.backbone.layer1(x)
            x = self.backbone.layer2(x)
            x = self.backbone.layer3(x)
            x = self.backbone.layer4(x)
            return x


def load_model(
    model_name: str = "densenet121", 
    num_classes: int = 3,
    model_path: Optional[str] = None
) -> MedicalImageClassifier:
    """
    Load pretrained model with trained weights if available.
    
    Args:
        model_name: Architecture name (densenet121 or resnet50)
        num_classes: Number of output classes
        model_path: Path to trained model weights (.pth file)
                   If None, searches for best model in models/ directory
    
    Returns:
        Loaded model in evaluation mode
    """
    model = MedicalImageClassifier(model_name=model_name, num_classes=num_classes)
    
    # Try to load trained weights
    if model_path is None:
        # Search for trained model
        models_dir = Path("models")
        if models_dir.exists():
            # Look for best model
            best_model = models_dir / f"best_{model_name}_chestxray.pth"
            if best_model.exists():
                model_path = str(best_model)
            else:
                # Look for final model
                final_model = models_dir / f"final_{model_name}_chestxray.pth"
                if final_model.exists():
                    model_path = str(final_model)
    
    if model_path and os.path.exists(model_path):
        print(f"Loading trained model from: {model_path}")
        try:
            checkpoint = torch.load(model_path, map_location='cpu', weights_only=False)
        except TypeError:
            checkpoint = torch.load(model_path, map_location='cpu')
        
        state_dict = checkpoint.get('model_state_dict', checkpoint)
        # Handle checkpoints saved with DataParallel (keys prefixed with "module.")
        if state_dict and next(iter(state_dict.keys()), "").startswith("module."):
            state_dict = {k.replace("module.", "", 1): v for k, v in state_dict.items()}
        
        load_result = model.load_state_dict(state_dict, strict=False)
        if load_result.missing_keys:
            print(f"WARNING: Missing keys when loading (using random init for these): {load_result.missing_keys[:5]}{'...' if len(load_result.missing_keys) > 5 else ''}")
        if load_result.unexpected_keys:
            print(f"WARNING: Unexpected keys in checkpoint (ignored): {load_result.unexpected_keys[:5]}{'...' if len(load_result.unexpected_keys) > 5 else ''}")
        if not load_result.missing_keys and not load_result.unexpected_keys:
            print("Loaded trained weights successfully (all keys matched).")
        elif load_result.missing_keys:
            print("Trained weights partially loaded; some layers may not be from the checkpoint.")
        
        if 'model_state_dict' in checkpoint:
            if 'classes' in checkpoint:
                print(f"Classes: {checkpoint['classes']}")
            val_acc = checkpoint.get('val_acc') or (checkpoint.get('val_metrics') or {}).get('accuracy')
            if val_acc is not None:
                print(f"Checkpoint val accuracy: {val_acc:.2%}")
    else:
        print("Warning: No trained model found. Using ImageNet pretrained weights only.")
        print("To train a model, run: python scripts/train_model.py")
        print("Model will use ImageNet features but randomly initialized classifier.")
    
    model.eval()
    return model


def predict(model: MedicalImageClassifier, image_tensor: torch.Tensor, class_names: list = None, temperature: float = 3.5) -> Dict:
    """
    Perform inference and return prediction with confidence.
    
    Args:
        model: Trained model
        image_tensor: Preprocessed image tensor
        class_names: List of class names (if None, uses default)
        temperature: Temperature scaling factor for calibration (default: 2.0)
                    Higher values = more conservative/less confident predictions
    
    Returns:
        Dictionary with prediction class, confidence, and logits
    """
    with torch.no_grad():
        logits = model(image_tensor)
        # Apply temperature scaling to calibrate confidence
        # This prevents overconfident predictions
        scaled_logits = logits / temperature
        probabilities = torch.softmax(scaled_logits, dim=1)
        confidence, predicted_class = torch.max(probabilities, 1)
    
    # Use provided class names or default
    if class_names is None:
        num_classes = logits.shape[1]
        if num_classes == 2:
            disease_classes = ["Normal", "Pneumonia"]
        else:
            disease_classes = ["Normal", "Pneumonia", "Other"]
    else:
        disease_classes = class_names
    
    return {
        "predicted_class": disease_classes[predicted_class.item()],
        "class_index": predicted_class.item(),
        "confidence": confidence.item(),
        "probabilities": probabilities[0].cpu().numpy().tolist(),
        "logits": logits[0].cpu().numpy().tolist()
    }

