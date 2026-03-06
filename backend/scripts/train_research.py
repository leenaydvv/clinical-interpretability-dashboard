"""Research-grade training pipeline for medical imaging models."""
import sys
from pathlib import Path
import platform

# Add backend directory to Python path
backend_dir = Path(__file__).parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
import torchvision.transforms as transforms
import argparse
from tqdm import tqdm
import os
import json
from datetime import datetime
import numpy as np
from sklearn.metrics import accuracy_score, roc_auc_score, precision_score, recall_score, confusion_matrix

from app.models.inference_model import MedicalImageClassifier
from app.datasets.chestxray8 import ChestXray8Dataset
from app.datasets.kaggle_chestxray import KaggleChestXrayDataset
from app.datasets.brats import BraTSDataset
from app.datasets.isic import ISICDataset


def get_data_loaders(dataset_name: str, data_dir: str, batch_size: int = 32, image_size: int = 224, max_samples: int = None, subset_ratio: float = None):
    """
    Create data loaders for specified dataset.
    
    Args:
        dataset_name: Name of dataset
        data_dir: Path to dataset
        batch_size: Batch size
        image_size: Image size
        max_samples: Maximum number of training samples to use (None = use all)
        subset_ratio: Fraction of training data to use (0.0-1.0, None = use all)
    """
    
    # Medical image-appropriate preprocessing
    train_transform = transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.Grayscale(num_output_channels=3) if dataset_name in ["chestxray8", "brats"] else transforms.Lambda(lambda x: x.convert('RGB')),
        transforms.RandomHorizontalFlip(),  # Conservative augmentation
        transforms.RandomRotation(10),  # Small rotation
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    val_transform = transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.Grayscale(num_output_channels=3) if dataset_name in ["chestxray8", "brats"] else transforms.Lambda(lambda x: x.convert('RGB')),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    # Load dataset
    if dataset_name == "chestxray8":
        # Check if it's Kaggle format (has chest_xray subdirectory or train/NORMAL structure)
        data_path = Path(data_dir)
        kaggle_format = (data_path / "chest_xray").exists() or (data_path / "train" / "NORMAL").exists()
        
        if kaggle_format:
            # Use Kaggle dataset loader (2 classes: Normal, Pneumonia)
            train_dataset = KaggleChestXrayDataset(data_dir, split="train", transform=train_transform)
            val_dataset = KaggleChestXrayDataset(data_dir, split="val", transform=val_transform)
            test_dataset = KaggleChestXrayDataset(data_dir, split="test", transform=val_transform)
            classes = train_dataset.target_classes
            print("Using Kaggle Chest X-ray format (2 classes: Normal, Pneumonia)")
        else:
            # Use NIH ChestX-ray8 loader (4 classes)
            train_dataset = ChestXray8Dataset(data_dir, split="train", transform=train_transform)
            val_dataset = ChestXray8Dataset(data_dir, split="val", transform=val_transform)
            test_dataset = ChestXray8Dataset(data_dir, split="test", transform=val_transform)
            classes = train_dataset.target_classes
            print("Using NIH ChestX-ray8 format (4 classes: Normal, Pneumonia, Effusion, Infiltration)")
    elif dataset_name == "brats":
        train_dataset = BraTSDataset(data_dir, split="train", transform=train_transform)
        val_dataset = BraTSDataset(data_dir, split="val", transform=val_transform)
        test_dataset = BraTSDataset(data_dir, split="test", transform=val_transform)
        classes = train_dataset.classes
    elif dataset_name == "isic":
        train_dataset = ISICDataset(data_dir, split="train", transform=train_transform)
        val_dataset = ISICDataset(data_dir, split="val", transform=val_transform)
        test_dataset = ISICDataset(data_dir, split="test", transform=val_transform)
        classes = train_dataset.target_classes
    else:
        raise ValueError(f"Unknown dataset: {dataset_name}")
    
    # Limit training dataset size if requested
    if max_samples is not None or subset_ratio is not None:
        from torch.utils.data import Subset
        import random
        train_size = len(train_dataset)
        
        if max_samples is not None:
            limit = min(max_samples, train_size)
        elif subset_ratio is not None:
            limit = int(train_size * subset_ratio)
        else:
            limit = train_size
        
        if limit < train_size:
            # Fast random sampling (no need to load images)
            # Just randomly select indices
            all_indices = list(range(train_size))
            random.shuffle(all_indices)
            selected_indices = all_indices[:limit]
            
            train_dataset = Subset(train_dataset, selected_indices)
            print(f"Using subset: {len(train_dataset)}/{train_size} training samples ({len(train_dataset)/train_size*100:.1f}%)")
    
    # Create data loaders
    # Use num_workers=0 on macOS to avoid multiprocessing issues
    import platform
    num_workers = 0 if platform.system() == 'Darwin' else 4
    
    train_loader = DataLoader(
        train_dataset, 
        batch_size=batch_size, 
        shuffle=True, 
        num_workers=num_workers,
        pin_memory=False if num_workers == 0 else True
    )
    
    val_loader = DataLoader(
        val_dataset, 
        batch_size=batch_size, 
        shuffle=False, 
        num_workers=num_workers,
        pin_memory=False if num_workers == 0 else True
    )
    
    test_loader = DataLoader(
        test_dataset, 
        batch_size=batch_size, 
        shuffle=False, 
        num_workers=num_workers,
        pin_memory=False if num_workers == 0 else True
    )
    
    return train_loader, val_loader, test_loader, classes


def train_epoch(model, train_loader, criterion, optimizer, device):
    """Train for one epoch."""
    model.train()
    running_loss = 0.0
    all_preds = []
    all_labels = []
    
    pbar = tqdm(train_loader, desc="Training")
    for images, labels in pbar:
        images, labels = images.to(device), labels.to(device)
        
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()
        
        running_loss += loss.item()
        
        # Collect predictions
        _, preds = torch.max(outputs, 1)
        all_preds.extend(preds.cpu().numpy())
        all_labels.extend(labels.cpu().numpy())
        
        pbar.set_postfix({'loss': f'{running_loss/len(pbar):.4f}'})
    
    epoch_loss = running_loss / len(train_loader)
    accuracy = accuracy_score(all_labels, all_preds)
    
    return epoch_loss, accuracy


def evaluate(model, data_loader, criterion, device, num_classes):
    """Evaluate model with comprehensive metrics."""
    model.eval()
    running_loss = 0.0
    all_preds = []
    all_labels = []
    all_probs = []
    
    with torch.no_grad():
        for images, labels in tqdm(data_loader, desc="Evaluating"):
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            loss = criterion(outputs, labels)
            
            running_loss += loss.item()
            
            probs = torch.softmax(outputs, dim=1)
            _, preds = torch.max(outputs, 1)
            
            all_preds.extend(preds.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())
            all_probs.extend(probs.cpu().numpy())
    
    # Calculate metrics
    loss = running_loss / len(data_loader)
    accuracy = accuracy_score(all_labels, all_preds)
    
    # For multi-class, calculate macro-averaged metrics
    precision = precision_score(all_labels, all_preds, average='macro', zero_division=0)
    recall = recall_score(all_labels, all_preds, average='macro', zero_division=0)
    
    # AUROC (one-vs-rest for multi-class)
    if num_classes == 2:
        auroc = roc_auc_score(all_labels, [p[1] for p in all_probs])
    else:
        auroc = roc_auc_score(all_labels, all_probs, multi_class='ovr', average='macro')
    
    # Confusion matrix
    cm = confusion_matrix(all_labels, all_preds)
    
    return {
        'loss': loss,
        'accuracy': accuracy,
        'auroc': auroc,
        'precision': precision,
        'recall': recall,
        'confusion_matrix': cm.tolist()
    }


def train_model(
    dataset_name: str,
    data_dir: str,
    model_name: str = "densenet121",
    num_epochs: int = 20,
    batch_size: int = 32,
    learning_rate: float = 0.001,
    save_dir: str = "models",
    max_samples: int = None,
    subset_ratio: float = None,
    image_size: int = 224
):
    """Train medical image classification model with research-grade metrics."""
    
    # Device
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    # Get data loaders
    print(f"Loading {dataset_name} dataset...")
    train_loader, val_loader, test_loader, classes = get_data_loaders(
        dataset_name, data_dir, batch_size=batch_size, 
        max_samples=max_samples, subset_ratio=subset_ratio,
        image_size=image_size
    )
    
    num_classes = len(classes)
    print(f"Number of classes: {num_classes}")
    print(f"Classes: {classes}")
    
    # Create model
    print(f"Creating {model_name} model...")
    model = MedicalImageClassifier(model_name=model_name, num_classes=num_classes)
    model = model.to(device)
    
    # Loss and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=7, gamma=0.1)
    
    # Create save directory
    os.makedirs(save_dir, exist_ok=True)
    
    # Training history
    history = {
        'train_loss': [], 'train_acc': [],
        'val_loss': [], 'val_acc': [], 'val_auroc': [],
        'val_precision': [], 'val_recall': []
    }
    
    best_val_auroc = 0.0
    
    print(f"\nStarting training for {num_epochs} epochs...")
    for epoch in range(num_epochs):
        print(f"\nEpoch {epoch+1}/{num_epochs}")
        print("-" * 60)
        
        # Train
        train_loss, train_acc = train_epoch(model, train_loader, criterion, optimizer, device)
        
        # Validate
        val_metrics = evaluate(model, val_loader, criterion, device, num_classes)
        
        # Update learning rate
        scheduler.step()
        
        # Store history
        history['train_loss'].append(train_loss)
        history['train_acc'].append(train_acc)
        history['val_loss'].append(val_metrics['loss'])
        history['val_acc'].append(val_metrics['accuracy'])
        history['val_auroc'].append(val_metrics['auroc'])
        history['val_precision'].append(val_metrics['precision'])
        history['val_recall'].append(val_metrics['recall'])
        
        print(f"Train - Loss: {train_loss:.4f}, Acc: {train_acc:.4f}")
        print(f"Val   - Loss: {val_metrics['loss']:.4f}, Acc: {val_metrics['accuracy']:.4f}, "
              f"AUROC: {val_metrics['auroc']:.4f}, Precision: {val_metrics['precision']:.4f}, "
              f"Recall: {val_metrics['recall']:.4f}")
        
        # Save best model
        if val_metrics['auroc'] > best_val_auroc:
            best_val_auroc = val_metrics['auroc']
            model_path = Path(save_dir) / f"best_{model_name}_{dataset_name}.pth"
            torch.save({
                'model_state_dict': model.state_dict(),
                'model_name': model_name,
                'dataset_name': dataset_name,
                'num_classes': num_classes,
                'classes': classes,
                'epoch': epoch,
                'val_metrics': val_metrics,
                'history': history,
            }, model_path)
            print(f"✓ Saved best model (AUROC: {best_val_auroc:.4f})")
    
    # Final test evaluation
    print("\n" + "=" * 60)
    print("Final Test Set Evaluation")
    print("=" * 60)
    test_metrics = evaluate(model, test_loader, criterion, device, num_classes)
    print(f"Test - Loss: {test_metrics['loss']:.4f}, Acc: {test_metrics['accuracy']:.4f}, "
          f"AUROC: {test_metrics['auroc']:.4f}, Precision: {test_metrics['precision']:.4f}, "
          f"Recall: {test_metrics['recall']:.4f}")
    
    # Save final model
    final_model_path = Path(save_dir) / f"final_{model_name}_{dataset_name}.pth"
    torch.save({
        'model_state_dict': model.state_dict(),
        'model_name': model_name,
        'dataset_name': dataset_name,
        'num_classes': num_classes,
        'classes': classes,
        'test_metrics': test_metrics,
        'history': history,
    }, final_model_path)
    
    # Save training report
    report = {
        'dataset': dataset_name,
        'model': model_name,
        'num_classes': num_classes,
        'classes': classes,
        'num_epochs': num_epochs,
        'batch_size': batch_size,
        'learning_rate': learning_rate,
        'best_val_auroc': best_val_auroc,
        'test_metrics': test_metrics,
        'history': history,
        'timestamp': datetime.now().isoformat()
    }
    
    report_path = Path(save_dir) / f"training_report_{model_name}_{dataset_name}.json"
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\nTraining completed!")
    print(f"Best model: {model_path}")
    print(f"Final model: {final_model_path}")
    print(f"Training report: {report_path}")
    
    return model, history, test_metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train medical image classification model (research-grade)")
    parser.add_argument("--dataset", type=str, required=True,
                       choices=["chestxray8", "brats", "isic"],
                       help="Dataset name")
    parser.add_argument("--data-dir", type=str, required=True,
                       help="Path to dataset directory")
    parser.add_argument("--model", type=str, default="densenet121",
                       choices=["densenet121", "resnet50"],
                       help="Model architecture")
    parser.add_argument("--epochs", type=int, default=20,
                       help="Number of training epochs")
    parser.add_argument("--batch-size", type=int, default=32,
                       help="Batch size")
    parser.add_argument("--lr", type=float, default=0.001,
                       help="Learning rate")
    parser.add_argument("--save-dir", type=str, default="models",
                       help="Directory to save trained models")
    parser.add_argument("--max-samples", type=int, default=None,
                       help="Maximum number of training samples to use (for faster training)")
    parser.add_argument("--subset-ratio", type=float, default=None,
                       help="Fraction of training data to use (0.0-1.0, for faster training)")
    parser.add_argument("--image-size", type=int, default=224,
                       help="Image size (smaller = faster, default: 224)")
    
    args = parser.parse_args()
    
    # Validate subset arguments
    if args.max_samples is not None and args.subset_ratio is not None:
        print("Warning: Both --max-samples and --subset-ratio specified. Using --max-samples.")
        args.subset_ratio = None
    
    train_model(
        dataset_name=args.dataset,
        data_dir=args.data_dir,
        model_name=args.model,
        num_epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr,
        save_dir=args.save_dir
    )

