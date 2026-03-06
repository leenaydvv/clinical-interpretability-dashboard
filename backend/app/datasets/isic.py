"""ISIC Archive dataset loader for skin lesion classification."""
import os
import pandas as pd
from pathlib import Path
from PIL import Image
import torch
from torch.utils.data import Dataset
from typing import List, Optional
import numpy as np


class ISICDataset(Dataset):
    """
    ISIC Archive dataset loader for melanoma vs benign classification.
    
    Dataset: https://www.isic-archive.com/
    
    Classes: Benign, Melanoma
    """
    
    def __init__(
        self,
        data_dir: str,
        split: str = "train",
        transform=None,
        target_classes: List[str] = ["Benign", "Melanoma"]
    ):
        """
        Initialize ISIC dataset.
        
        Args:
            data_dir: Path to dataset root directory
            split: 'train', 'val', or 'test'
            transform: Image transformations
            target_classes: List of classes (default: Benign, Melanoma)
        """
        self.data_dir = Path(data_dir)
        self.split = split
        self.transform = transform
        self.target_classes = target_classes
        
        # Load metadata
        self.metadata_file = self.data_dir / "metadata.csv"
        if not self.metadata_file.exists():
            # Try alternative locations
            alt_metadata = self.data_dir / "ISIC_metadata.csv"
            if alt_metadata.exists():
                self.metadata_file = alt_metadata
            else:
                raise FileNotFoundError(
                    f"Metadata file not found in {self.data_dir}\n"
                    f"Please download ISIC Archive dataset from:\n"
                    f"https://www.isic-archive.com/\n"
                    f"Expected metadata.csv with columns: image_id, benign_malignant"
                )
        
        self._prepare_data()
    
    def _prepare_data(self):
        """Prepare dataset splits."""
        # Load metadata
        self.df = pd.read_csv(self.metadata_file)
        
        # Map ISIC labels to our classes
        # ISIC uses: benign_malignant column with 'benign' or 'malignant'
        def map_label(benign_malignant):
            if pd.isna(benign_malignant):
                return "Benign"  # Default
            if "malignant" in str(benign_malignant).lower():
                return "Melanoma"
            else:
                return "Benign"
        
        self.df['Label'] = self.df.get('benign_malignant', pd.Series(['benign'] * len(self.df))).apply(map_label)
        
        # Filter by target classes
        self.df = self.df[self.df['Label'].isin(self.target_classes)]
        
        # Check if using directory-based structure (Kaggle format)
        split_dir = self.data_dir / self.split
        if split_dir.exists() and (split_dir / "benign").exists():
            # Kaggle/ directory-based format
            self._load_from_directories()
            return
        
        # Otherwise, use metadata-based format
        # Create image path column
        # ISIC images are typically named: ISIC_<id>.jpg
        image_id_col = None
        for col in ['image_id', 'id', 'ISIC_id']:
            if col in self.df.columns:
                image_id_col = col
                break
        
        if image_id_col is None:
            raise ValueError("Could not find image ID column in metadata")
        
        def get_image_path(image_id):
            # Try multiple naming conventions
            image_id = str(image_id)
            for ext in ['.jpg', '.JPG', '.png', '.PNG']:
                path = self.data_dir / "images" / f"{image_id}{ext}"
                if path.exists():
                    return path
                # Try ISIC_ prefix
                path = self.data_dir / "images" / f"ISIC_{image_id}{ext}"
                if path.exists():
                    return path
            return None
        
        self.df['ImagePath'] = self.df[image_id_col].apply(get_image_path)
        
        # Filter existing images
        self.df = self.df[self.df['ImagePath'].notna()]
        self.df = self.df[self.df['ImagePath'].apply(lambda x: x.exists() if x else False)]
    
    def _load_from_directories(self):
        """Load data from directory structure (Kaggle format)."""
        split_dir = self.data_dir / self.split
        samples = []
        
        for class_name in self.target_classes:
            class_dir = split_dir / class_name.lower()
            if class_dir.exists():
                class_idx = self.target_classes.index(class_name)
                for ext in ['*.jpg', '*.png', '*.JPG', '*.PNG']:
                    for img_path in class_dir.glob(ext):
                        samples.append({
                            'ImagePath': img_path,
                            'Label': class_name
                        })
        
        import pandas as pd
        self.df = pd.DataFrame(samples)
        
        if len(self.df) == 0:
            raise ValueError(f"No images found in {split_dir}")
        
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
        
        print(f"ISIC {self.split}: {len(self.df)} images, {len(self.target_classes)} classes")
    
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        image_path = row['ImagePath']
        label = row['Label']
        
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
        class_counts = self.df['Label'].value_counts()
        total = len(self.df)
        weights = {}
        for cls in self.target_classes:
            count = class_counts.get(cls, 1)
            weights[cls] = total / (len(self.target_classes) * count)
        return weights

