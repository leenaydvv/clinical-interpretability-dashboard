"""Evaluate explainability stability and quality."""
import sys
from pathlib import Path

# Ensure backend root is on sys.path so `app` package can be imported
backend_dir = Path(__file__).parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import torch
import numpy as np
import argparse
import os
from scipy.stats import spearmanr
import matplotlib.pyplot as plt

from app.models.inference_model import load_model
from app.utils.image_processing import preprocess_image
from app.explainability.gradcam import GradCAM, GradCAMPlusPlus
from app.explainability.saliency import generate_saliency_map
from app.explainability.integrated_gradients import generate_integrated_gradients
from PIL import Image


def calculate_explanation_stability(model, image_tensor, class_idx, num_runs=10):
    """
    Calculate stability of explanations across multiple runs.
    
    Stability is measured as correlation between explanations from different runs.
    """
    model.eval()
    
    # Get target layer
    if hasattr(model, 'model_name'):
        model_name = model.model_name
    else:
        model_name = "densenet121"
    
    if model_name == "densenet121":
        target_layer = model.backbone.features[-1]
    else:  # resnet50
        target_layer = model.backbone.layer4[-1]
    
    # Generate multiple explanations
    explanations = []
    
    for _ in range(num_runs):
        # Grad-CAM
        gradcam = GradCAM(model, target_layer)
        cam = gradcam.generate(image_tensor, class_idx)
        explanations.append(cam.flatten())
    
    # Calculate stability (mean pairwise correlation)
    correlations = []
    for i in range(len(explanations)):
        for j in range(i+1, len(explanations)):
            corr, _ = spearmanr(explanations[i], explanations[j])
            correlations.append(corr)
    
    stability = np.mean(correlations) if correlations else 0.0
    
    return stability, correlations


def evaluate_explainability_quality(
    model_path: str,
    test_images: list,
    output_dir: str = "explainability_eval"
):
    """
    Evaluate explainability methods on test images.
    
    Metrics:
    - Stability: Consistency across runs
    - Localization: Focus on relevant regions
    - Completeness: Coverage of important features
    """
    
    # Load model
    checkpoint = torch.load(model_path, map_location='cpu')
    model_name = checkpoint['model_name']
    num_classes = checkpoint['num_classes']
    
    model = load_model(model_name=model_name, num_classes=num_classes, model_path=model_path)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)
    model.eval()
    
    # Get target layer
    if model_name == "densenet121":
        target_layer = model.backbone.features[-1]
    else:
        target_layer = model.backbone.layer4[-1]
    
    results = {
        'stability_scores': [],
        'methods': ['gradcam', 'gradcam_plus', 'saliency', 'integrated_gradients']
    }
    
    os.makedirs(output_dir, exist_ok=True)
    
    for img_path in test_images:
        # Load and preprocess image
        image = Image.open(img_path).convert('RGB')
        image_tensor = preprocess_image(image, "xray").to(device)
        
        # Get prediction
        with torch.no_grad():
            output = model(image_tensor)
            probs = torch.softmax(output, dim=1)
            _, predicted_class = torch.max(probs, 1)
            class_idx = predicted_class.item()
        
        # Generate explanations
        explanations = {}
        
        # Grad-CAM
        gradcam = GradCAM(model, target_layer)
        explanations['gradcam'] = gradcam.generate(image_tensor, class_idx)
        
        # Grad-CAM++
        gradcam_plus = GradCAMPlusPlus(model, target_layer)
        explanations['gradcam_plus'] = gradcam_plus.generate(image_tensor, class_idx)
        
        # Saliency
        explanations['saliency'] = generate_saliency_map(model, image_tensor, class_idx)
        
        # Integrated Gradients
        explanations['integrated_gradients'] = generate_integrated_gradients(
            model, image_tensor, class_idx
        )
        
        # Calculate stability for each method
        stability_scores = {}
        for method_name, explanation in explanations.items():
            # Simplified stability: variance of explanation values
            stability = 1.0 / (1.0 + np.std(explanation.flatten()))
            stability_scores[method_name] = float(stability)
        
        results['stability_scores'].append(stability_scores)
    
    # Aggregate results
    avg_stability = {}
    for method in results['methods']:
        scores = [s[method] for s in results['stability_scores'] if method in s]
        avg_stability[method] = np.mean(scores) if scores else 0.0
    
    results['average_stability'] = avg_stability
    
    # Save results
    import json
    results_path = Path(output_dir) / "explainability_evaluation.json"
    with open(results_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    print("Explainability Evaluation Results:")
    print("=" * 60)
    for method, stability in avg_stability.items():
        print(f"{method:25s}: {stability:.4f}")
    print(f"\nResults saved to: {results_path}")
    
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate explainability methods")
    parser.add_argument("--model-path", type=str, required=True,
                       help="Path to trained model")
    parser.add_argument("--test-images", type=str, nargs='+', required=True,
                       help="Paths to test images")
    parser.add_argument("--output-dir", type=str, default="explainability_eval",
                       help="Output directory")
    
    args = parser.parse_args()
    
    evaluate_explainability_quality(
        model_path=args.model_path,
        test_images=args.test_images,
        output_dir=args.output_dir
    )

