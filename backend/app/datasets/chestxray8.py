"""NIH ChestX-ray8 dataset loader."""
import os
import pandas as pd
from pathlib import Path
from PIL import Image
import torch
from torch.utils.data import Dataset
from typing import List, Tuple, Optional
import numpy as np


class ChestXray8Dataset(Dataset):
    """
    NIH ChestX-ray8 dataset loader.
    
    Dataset: https://www.nih.gov/news-events/news-releases/nih-clinical-center-provides-one-largest-publicly-available-chest-x-ray-datasets-scientific-community
    
    Classes: Normal, Pneumonia, Effusion, Infiltration
    """
    
    def __init__(
        self,
        data_dir: str,
        split: str = "train",
        transform=None,
        target_classes: List[str] = ["Normal", "Pneumonia", "Effusion", "Infiltration"]
    ):
        """
        Initialize ChestX-ray8 dataset.
        
        Args:
            data_dir: Path to dataset root directory
            split: 'train', 'val', or 'test'
            transform: Image transformations
            target_classes: List of classes to use for classification
        """
        self.data_dir = Path(data_dir)
        self.split = split
        self.transform = transform
        self.target_classes = target_classes
        
        # Load metadata
        self.metadata_file = self.data_dir / "Data_Entry_2017.csv"
        if not self.metadata_file.exists():
            raise FileNotFoundError(
                f"Metadata file not found: {self.metadata_file}\n"
                f"Please download NIH ChestX-ray8 dataset from:\n"
                f"https://nihcc.app.box.com/v/ChestXray-NIHCC"
            )
        
        # Load and filter data
        self.df = pd.read_csv(self.metadata_file)
        self._prepare_data()
    
    def _prepare_data(self):
        """Prepare dataset splits and filter by target classes."""
        # Create image path column
        self.df['ImagePath'] = self.df['Image Index'].apply(
            lambda x: self.data_dir / "images" / x
        )
        
        # Filter existing images
        self.df = self.df[self.df['ImagePath'].apply(lambda x: Path(x).exists())]
        
        # Create multi-label to single-label mapping
        # For simplicity, use first finding or "No Finding"
        def get_primary_label(findings):
            if pd.isna(findings) or findings == "No Finding":
                return "Normal"
            
            findings_list = [f.strip() for f in str(findings).split("|")]
            
            # Priority: Pneumonia > Effusion > Infiltration > Normal
            if "Pneumonia" in findings_list:
                return "Pneumonia"
            elif "Effusion" in findings_list:
                return "Effusion"
            elif "Infiltration" in findings_list:
                return "Infiltration"
            else:
                return "Normal"
        
        self.df['PrimaryLabel'] = self.df['Finding Labels'].apply(get_primary_label)
        
        # Filter by target classes
        self.df = self.df[self.df['PrimaryLabel'].isin(self.target_classes)]
        
        # Create splits (80/10/10)
        np.random.seed(42)
        indices = np.random.permutation(len(self.df))
        n_train = int(0.8 * len(self.df))
        n_val = int(0.1 * len(self.df))
        
        if self.split == "train":
            self.df = self.df.iloc[indices[:n_train]].reset_index(drop=True)
        elif self.split == "val":
            self.df = self.df.iloc[indices[n_train:n_train+n_val]].reset_index(drop=True)
        else:  # test
            self.df = self.df.iloc[indices[n_train+n_val:]].reset_index(drop=True)
        
        # Create class mapping
        self.class_to_idx = {cls: idx for idx, cls in enumerate(self.target_classes)}
        self.idx_to_class = {idx: cls for cls, idx in self.class_to_idx.items()}
        
        print(f"ChestX-ray8 {self.split}: {len(self.df)} images, {len(self.target_classes)} classes")
    
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        image_path = row['ImagePath']
        label = row['PrimaryLabel']
        
        # Load image
        image = Image.open(image_path).convert('RGB')
        
        # Apply transforms
        if self.transform:
            image = self.transform(image)
        
        # Get label index
        label_idx = self.class_to_idx[label]
        
        return image, label_idx
    
    def get_class_weights(self):
        """Calculate class weights for imbalanced dataset."""
        class_counts = self.df['PrimaryLabel'].value_counts()
        total = len(self.df)
        weights = {}
        for cls in self.target_classes:
            count = class_counts.get(cls, 1)
            weights[cls] = total / (len(self.target_classes) * count)
        return weights



