"""BraTS/TCGA-GBM dataset loader for brain MRI glioma classification."""
import os
from pathlib import Path
from PIL import Image
import torch
from torch.utils.data import Dataset
from typing import List, Optional
import numpy as np
import nibabel as nib


class BraTSDataset(Dataset):
    """
    BraTS (Brain Tumor Segmentation) dataset loader.
    
    Dataset: https://www.med.upenn.edu/cbica/brats2021/data.html
    
    Classes: Low-grade glioma, High-grade glioma, Normal
    Note: This is a simplified loader. Full BraTS requires registration and preprocessing.
    """
    
    def __init__(
        self,
        data_dir: str,
        split: str = "train",
        transform=None,
        use_t2: bool = True  # Use T2-weighted images
    ):
        """
        Initialize BraTS dataset.
        
        Args:
            data_dir: Path to dataset root directory
            split: 'train', 'val', or 'test'
            transform: Image transformations
            use_t2: Use T2-weighted sequence (default for classification)
        """
        self.data_dir = Path(data_dir)
        self.split = split
        self.transform = transform
        self.use_t2 = use_t2
        
        # Expected structure: data_dir/split/patient_id/
        self.samples = self._load_samples()
        
        # Classes: Low-grade (LGG), High-grade (HGG), Normal
        self.classes = ["Normal", "Low-grade Glioma", "High-grade Glioma"]
        self.class_to_idx = {cls: idx for idx, cls in enumerate(self.classes)}
        self.idx_to_class = {idx: cls for cls, idx in self.class_to_idx.items()}
        
        print(f"BraTS {self.split}: {len(self.samples)} samples, {len(self.classes)} classes")
    
    def _load_samples(self):
        """Load sample paths and labels."""
        samples = []
        split_dir = self.data_dir / self.split
        
        if not split_dir.exists():
            raise FileNotFoundError(
                f"Split directory not found: {split_dir}\n"
                f"Please download BraTS dataset from:\n"
                f"https://www.med.upenn.edu/cbica/brats2021/data.html"
            )
        
        # For each patient directory
        for patient_dir in split_dir.iterdir():
            if not patient_dir.is_dir():
                continue
            
            # Determine label from directory name or metadata
            # BraTS typically has HGG/LGG in name or separate directories
            patient_id = patient_dir.name
            
            if "HGG" in patient_id.upper() or "high" in patient_id.lower():
                label = 2  # High-grade
            elif "LGG" in patient_id.upper() or "low" in patient_id.lower():
                label = 1  # Low-grade
            else:
                # Try to find label in metadata or assume normal
                label = 0  # Normal (if available)
            
            # Find T2 image
            if self.use_t2:
                t2_file = patient_dir / f"{patient_id}_t2.nii.gz"
                if not t2_file.exists():
                    # Try alternative naming
                    t2_files = list(patient_dir.glob("*t2*.nii.gz"))
                    if t2_files:
                        t2_file = t2_files[0]
                    else:
                        continue
                
                samples.append((t2_file, label))
        
        return samples
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        image_path, label = self.samples[idx]
        
        # Load NIfTI image
        try:
            nii_img = nib.load(image_path)
            image_data = nii_img.get_fdata()
            
            # Extract middle slice (or use maximum intensity projection)
            middle_slice = image_data[:, :, image_data.shape[2] // 2]
            
            # Normalize to 0-255
            middle_slice = (middle_slice - middle_slice.min()) / (middle_slice.max() - middle_slice.min() + 1e-8)
            middle_slice = (middle_slice * 255).astype(np.uint8)
            
            # Convert to PIL Image
            image = Image.fromarray(middle_slice).convert('RGB')
            
        except Exception as e:
            # Fallback: create dummy image
            print(f"Warning: Could not load {image_path}: {e}")
            image = Image.new('RGB', (224, 224), color='black')
        
        # Apply transforms
        if self.transform:
            image = self.transform(image)
        
        return image, label


class TCGA_GBMDataset(Dataset):
    """
    TCGA-GBM (Glioblastoma Multiforme) dataset loader.
    
    Dataset: https://www.cancer.gov/about-nci/organization/ccg/research/structural-genomics/tcga
    
    Simplified loader for glioma classification.
    """
    
    def __init__(
        self,
        data_dir: str,
        split: str = "train",
        transform=None
    ):
        self.data_dir = Path(data_dir)
        self.split = split
        self.transform = transform
        
        self.samples = self._load_samples()
        self.classes = ["Normal", "Low-grade Glioma", "High-grade Glioma"]
        self.class_to_idx = {cls: idx for idx, cls in enumerate(self.classes)}
        
        print(f"TCGA-GBM {self.split}: {len(self.samples)} samples")
    
    def _load_samples(self):
        """Load TCGA-GBM samples."""
        samples = []
        split_dir = self.data_dir / self.split
        
        if not split_dir.exists():
            raise FileNotFoundError(
                f"TCGA-GBM directory not found: {split_dir}\n"
                f"Please download from TCGA data portal"
            )
        
        # Implementation depends on TCGA data structure
        # This is a placeholder - adjust based on actual data format
        for image_file in split_dir.rglob("*.dcm"):  # DICOM files
            # Extract label from metadata or filename
            label = 0  # Placeholder
            samples.append((image_file, label))
        
        return samples
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        image_path, label = self.samples[idx]
        # Load and process DICOM image
        # Placeholder implementation
        image = Image.new('RGB', (224, 224), color='black')
        if self.transform:
            image = self.transform(image)
        return image, label



