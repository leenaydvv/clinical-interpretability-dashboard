"""Comprehensive model evaluation script."""
import sys
from pathlib import Path

# Ensure backend root is on sys.path so `app` package can be imported
backend_dir = Path(__file__).parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import torch
import torch.nn as nn
from torch.utils.data import DataLoader
import argparse
import json
import os
import numpy as np
from sklearn.metrics import (
    accuracy_score, roc_auc_score, precision_score, recall_score,
    confusion_matrix, classification_report
)
from sklearn.calibration import calibration_curve
import matplotlib.pyplot as plt
import seaborn as sns

from app.models.inference_model import load_model
from app.datasets.chestxray8 import ChestXray8Dataset
from app.datasets.brats import BraTSDataset
from app.datasets.isic import ISICDataset
from scripts.train_research import get_data_loaders


def evaluate_model(
    model_path: str,
    dataset_name: str,
    data_dir: str,
    batch_size: int = 32,
    output_dir: str = "evaluation",
    temperature: float = 1.0,
    plot_reliability: bool = False,
):
    """Comprehensive model evaluation."""
    
    # Load model
    checkpoint = torch.load(model_path, map_location='cpu')
    model_name = checkpoint['model_name']
    num_classes = checkpoint['num_classes']
    classes = checkpoint['classes']
    
    print(f"Loading model: {model_name}")
    print(f"Classes: {classes}")
    
    model = load_model(model_name=model_name, num_classes=num_classes, model_path=model_path)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)
    model.eval()
    
    # Get test loader
    _, _, test_loader, _ = get_data_loaders(dataset_name, data_dir, batch_size=batch_size)
    
    # Evaluate
    all_preds = []
    all_labels = []
    all_probs = []
    
    criterion = nn.CrossEntropyLoss()
    running_loss = 0.0
    
    with torch.no_grad():
        for images, labels in test_loader:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            # Optional temperature scaling for calibration analysis
            if temperature and temperature != 1.0:
                outputs = outputs / temperature
            loss = criterion(outputs, labels)
            running_loss += loss.item()
            
            probs = torch.softmax(outputs, dim=1)
            _, preds = torch.max(outputs, 1)
            
            all_preds.extend(preds.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())
            all_probs.extend(probs.cpu().numpy())
    
    # Calculate metrics
    loss = running_loss / len(test_loader)
    accuracy = accuracy_score(all_labels, all_preds)
    
    if num_classes == 2:
        auroc = roc_auc_score(all_labels, [p[1] for p in all_probs])
    else:
        auroc = roc_auc_score(all_labels, all_probs, multi_class='ovr', average='macro')
    
    precision = precision_score(all_labels, all_preds, average='macro', zero_division=0)
    recall = recall_score(all_labels, all_preds, average='macro', zero_division=0)
    
    cm = confusion_matrix(all_labels, all_preds)
    
    # Classification report
    report = classification_report(all_labels, all_preds, target_names=classes, output_dict=True)
    
    # Save results
    os.makedirs(output_dir, exist_ok=True)
    
    results = {
        'model_path': model_path,
        'dataset': dataset_name,
        'model': model_name,
        'classes': classes,
        'metrics': {
            'loss': float(loss),
            'accuracy': float(accuracy),
            'auroc': float(auroc),
            'precision': float(precision),
            'recall': float(recall)
        },
        'confusion_matrix': cm.tolist(),
        'classification_report': report
    }

    # Reliability diagram / calibration (optional)
    if plot_reliability:
        y_true = np.array(all_labels)
        y_pred = np.array(all_preds)
        probs_arr = np.array(all_probs)
        # Use max predicted probability as confidence
        confidences = probs_arr.max(axis=1)
        correctness = (y_true == y_pred).astype(int)

        frac_pos, mean_pred = calibration_curve(correctness, confidences, n_bins=10, strategy="uniform")

        # Expected Calibration Error (ECE)
        bin_counts, _ = np.histogram(confidences, bins=np.linspace(0.0, 1.0, 11))
        n = len(confidences)
        ece = 0.0
        for i in range(len(frac_pos)):
            if bin_counts[i] == 0:
                continue
            ece += (bin_counts[i] / n) * abs(frac_pos[i] - mean_pred[i])

        results['metrics']['ece'] = float(ece)

        plt.figure(figsize=(6, 6))
        plt.plot([0, 1], [0, 1], linestyle="--", color="gray", label="Perfectly calibrated")
        plt.plot(mean_pred, frac_pos, marker="o", label="Model")
        plt.xlabel("Predicted confidence")
        plt.ylabel("Observed accuracy")
        plt.title(f"Reliability Diagram - {model_name} on {dataset_name}\n(T={temperature}, ECE={ece:.3f})")
        plt.legend(loc="best")
        plt.tight_layout()
        plt.savefig(Path(output_dir) / f"reliability_{model_name}_{dataset_name}.png")
        plt.close()
    
    # Save JSON report
    report_path = Path(output_dir) / f"evaluation_{model_name}_{dataset_name}.json"
    with open(report_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    # Plot confusion matrix
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=classes, yticklabels=classes)
    plt.title(f'Confusion Matrix - {model_name} on {dataset_name}')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    plt.savefig(Path(output_dir) / f"confusion_matrix_{model_name}_{dataset_name}.png")
    plt.close()
    
    # Print results
    print("\n" + "=" * 60)
    print("Evaluation Results")
    print("=" * 60)
    print(f"Loss: {loss:.4f}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"AUROC: {auroc:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"\nConfusion Matrix:")
    print(cm)
    print(f"\nClassification Report:")
    print(classification_report(all_labels, all_preds, target_names=classes))
    print(f"\nResults saved to: {report_path}")
    
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate trained model")
    parser.add_argument("--model-path", type=str, required=True,
                       help="Path to trained model checkpoint")
    parser.add_argument("--dataset", type=str, required=True,
                       choices=["chestxray8", "brats", "isic"],
                       help="Dataset name")
    parser.add_argument("--data-dir", type=str, required=True,
                       help="Path to dataset directory")
    parser.add_argument("--batch-size", type=int, default=32,
                       help="Batch size")
    parser.add_argument("--output-dir", type=str, default="evaluation",
                       help="Output directory for results")
    parser.add_argument("--temperature", type=float, default=1.0,
                        help="Temperature scaling for logits (>=1.0 for smoother probabilities)")
    parser.add_argument("--plot-reliability", action="store_true",
                        help="Plot reliability diagram and save calibration metrics")
    
    args = parser.parse_args()
    
    evaluate_model(
        model_path=args.model_path,
        dataset_name=args.dataset,
        data_dir=args.data_dir,
        batch_size=args.batch_size,
        output_dir=args.output_dir,
        temperature=args.temperature,
        plot_reliability=args.plot_reliability,
    )

