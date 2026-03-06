"""Training script for medical image classification model."""
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, ImageFolder
import torchvision.transforms as transforms
from pathlib import Path
import argparse
from tqdm import tqdm
import os

from app.models.inference_model import MedicalImageClassifier


def get_data_loaders(data_dir: str, batch_size: int = 32, image_size: int = 224):
    """Create data loaders for training, validation, and testing."""
    
    # Data augmentation for training
    train_transform = transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.Grayscale(num_output_channels=3),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    # No augmentation for validation/test
    val_transform = transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.Grayscale(num_output_channels=3),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    data_path = Path(data_dir)
    
    # Create datasets
    train_dataset = ImageFolder(data_path / "train", transform=train_transform)
    val_dataset = ImageFolder(data_path / "val", transform=val_transform)
    test_dataset = ImageFolder(data_path / "test", transform=val_transform)
    
    # Create data loaders
    train_loader = DataLoader(
        train_dataset, 
        batch_size=batch_size, 
        shuffle=True, 
        num_workers=2,
        pin_memory=True
    )
    
    val_loader = DataLoader(
        val_dataset, 
        batch_size=batch_size, 
        shuffle=False, 
        num_workers=2,
        pin_memory=True
    )
    
    test_loader = DataLoader(
        test_dataset, 
        batch_size=batch_size, 
        shuffle=False, 
        num_workers=2,
        pin_memory=True
    )
    
    return train_loader, val_loader, test_loader, train_dataset.classes


def train_epoch(model, train_loader, criterion, optimizer, device):
    """Train for one epoch."""
    model.train()
    running_loss = 0.0
    correct = 0
    total = 0
    
    pbar = tqdm(train_loader, desc="Training")
    for images, labels in pbar:
        images, labels = images.to(device), labels.to(device)
        
        # Forward pass
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        
        # Backward pass
        loss.backward()
        optimizer.step()
        
        # Statistics
        running_loss += loss.item()
        _, predicted = torch.max(outputs.data, 1)
        total += labels.size(0)
        correct += (predicted == labels).sum().item()
        
        pbar.set_postfix({
            'loss': f'{running_loss/total:.4f}',
            'acc': f'{100*correct/total:.2f}%'
        })
    
    epoch_loss = running_loss / len(train_loader)
    epoch_acc = 100 * correct / total
    return epoch_loss, epoch_acc


def validate(model, val_loader, criterion, device):
    """Validate the model."""
    model.eval()
    running_loss = 0.0
    correct = 0
    total = 0
    
    with torch.no_grad():
        for images, labels in tqdm(val_loader, desc="Validating"):
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            loss = criterion(outputs, labels)
            
            running_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
    
    epoch_loss = running_loss / len(val_loader)
    epoch_acc = 100 * correct / total
    return epoch_loss, epoch_acc


def train_model(
    data_dir: str = "data/chestxray",
    model_name: str = "densenet121",
    num_epochs: int = 10,
    batch_size: int = 32,
    learning_rate: float = 0.001,
    save_dir: str = "models"
):
    """Train the medical image classification model."""
    
    # Check if dataset exists
    data_path = Path(data_dir)
    if not data_path.exists():
        print(f"Error: Dataset directory not found at {data_dir}")
        print("Please run: python scripts/download_dataset.py first")
        return
    
    # Check if train/val/test directories exist
    for split in ["train", "val", "test"]:
        if not (data_path / split).exists():
            print(f"Error: {split} directory not found in {data_dir}")
            return
    
    # Device
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    # Get data loaders
    print("Loading datasets...")
    train_loader, val_loader, test_loader, classes = get_data_loaders(
        data_dir, batch_size=batch_size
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
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=5, gamma=0.1)
    
    # Create save directory
    os.makedirs(save_dir, exist_ok=True)
    
    # Training loop
    best_val_acc = 0.0
    
    print(f"\nStarting training for {num_epochs} epochs...")
    for epoch in range(num_epochs):
        print(f"\nEpoch {epoch+1}/{num_epochs}")
        print("-" * 50)
        
        # Train
        train_loss, train_acc = train_epoch(model, train_loader, criterion, optimizer, device)
        
        # Validate
        val_loss, val_acc = validate(model, val_loader, criterion, device)
        
        # Update learning rate
        scheduler.step()
        
        print(f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.2f}%")
        print(f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.2f}%")
        
        # Save best model
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            model_path = Path(save_dir) / f"best_{model_name}_chestxray.pth"
            torch.save({
                'model_state_dict': model.state_dict(),
                'model_name': model_name,
                'num_classes': num_classes,
                'classes': classes,
                'epoch': epoch,
                'val_acc': val_acc,
            }, model_path)
            print(f"Saved best model to {model_path}")
    
    # Final test evaluation
    print("\n" + "=" * 50)
    print("Evaluating on test set...")
    test_loss, test_acc = validate(model, test_loader, criterion, device)
    print(f"Test Loss: {test_loss:.4f}, Test Acc: {test_acc:.2f}%")
    
    # Save final model
    final_model_path = Path(save_dir) / f"final_{model_name}_chestxray.pth"
    torch.save({
        'model_state_dict': model.state_dict(),
        'model_name': model_name,
        'num_classes': num_classes,
        'classes': classes,
        'test_acc': test_acc,
    }, final_model_path)
    print(f"Saved final model to {final_model_path}")
    
    print("\nTraining completed!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train medical image classification model")
    parser.add_argument("--data-dir", type=str, default="data/chestxray",
                       help="Path to dataset directory")
    parser.add_argument("--model", type=str, default="densenet121",
                       choices=["densenet121", "resnet50"],
                       help="Model architecture")
    parser.add_argument("--epochs", type=int, default=10,
                       help="Number of training epochs")
    parser.add_argument("--batch-size", type=int, default=32,
                       help="Batch size")
    parser.add_argument("--lr", type=float, default=0.001,
                       help="Learning rate")
    parser.add_argument("--save-dir", type=str, default="models",
                       help="Directory to save trained models")
    
    args = parser.parse_args()
    
    train_model(
        data_dir=args.data_dir,
        model_name=args.model,
        num_epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr,
        save_dir=args.save_dir
    )



