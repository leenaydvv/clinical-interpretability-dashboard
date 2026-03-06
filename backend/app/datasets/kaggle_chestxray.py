"""Kaggle Chest X-ray Pneumonia dataset loader (2 classes: Normal, Pneumonia)."""
import os
from pathlib import Path
from PIL import Image
import torch
from torch.utils.data import Dataset
from typing import List
import numpy as np


class KaggleChestXrayDataset(Dataset):
    """
    Kaggle Chest X-ray Pneumonia dataset loader.
    
    Dataset: https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia
    
    Classes: Normal, Pneumonia (2 classes only)
    Structure: data_dir/train/NORMAL/, data_dir/train/PNEUMONIA/, etc.
    """
    
    def __init__(
        self,
        data_dir: str,
        split: str = "train",
        transform=None,
        target_classes: List[str] = ["Normal", "Pneumonia"]
    ):
        """
        Initialize Kaggle Chest X-ray dataset.
        
        Args:
            data_dir: Path to dataset root directory
            split: 'train', 'val', or 'test'
            transform: Image transformations
            target_classes: List of classes (default: Normal, Pneumonia)
        """
        self.data_dir = Path(data_dir)
        self.split = split
        self.transform = transform
        self.target_classes = target_classes
        
        # Map class names (Kaggle uses uppercase)
        self.class_mapping = {
            "NORMAL": "Normal",
            "PNEUMONIA": "Pneumonia"
        }
        
        self._prepare_data()
    
    def _prepare_data(self):
        """Prepare dataset from directory structure."""
        self.samples = []
        
        split_dir = self.data_dir / self.split
        
        if not split_dir.exists():
            raise FileNotFoundError(
                f"Split directory not found: {split_dir}\n"
                f"Expected structure: {self.data_dir}/{{train,test,val}}/{{NORMAL,PNEUMONIA}}/"
            )
        
        # Load images from class directories
        for class_dir in split_dir.iterdir():
            if not class_dir.is_dir():
                continue
            
            class_name_upper = class_dir.name.upper()
            if class_name_upper in self.class_mapping:
                class_name = self.class_mapping[class_name_upper]
                
                if class_name in self.target_classes:
                    class_idx = self.target_classes.index(class_name)
                    
                    # Find all images
                    for ext in ['*.jpeg', '*.jpg', '*.png']:
                        for img_path in class_dir.glob(ext):
                            self.samples.append((img_path, class_idx))
        
        # Create class mapping
        self.class_to_idx = {cls: idx for idx, cls in enumerate(self.target_classes)}
        self.idx_to_class = {idx: cls for cls, idx in self.class_to_idx.items()}
        
        print(f"Kaggle ChestX-ray {self.split}: {len(self.samples)} images, {len(self.target_classes)} classes")
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        image_path, label = self.samples[idx]
        
        # Load image
        image = Image.open(image_path).convert('RGB')
        
        # Apply transforms
        if self.transform:
            image = self.transform(image)
        
        return image, label
    
    def get_class_weights(self):
        """Calculate class weights for imbalanced dataset."""
        class_counts = {}
        for _, label in self.samples:
            class_name = self.idx_to_class[label]
            class_counts[class_name] = class_counts.get(class_name, 0) + 1
        
        total = len(self.samples)
        weights = {}
        for cls in self.target_classes:
            count = class_counts.get(cls, 1)
            weights[cls] = total / (len(self.target_classes) * count)
        return weights



