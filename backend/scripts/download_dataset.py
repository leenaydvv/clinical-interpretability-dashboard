"""Script to download and prepare medical imaging dataset."""
import os
import requests
import zipfile
from pathlib import Path
from tqdm import tqdm
import shutil


def download_file(url: str, destination: str, description: str = "Downloading"):
    """Download a file with progress bar."""
    response = requests.get(url, stream=True)
    total_size = int(response.headers.get('content-length', 0))
    
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    
    with open(destination, 'wb') as file, tqdm(
        desc=description,
        total=total_size,
        unit='B',
        unit_scale=True,
        unit_divisor=1024,
    ) as progress_bar:
        for chunk in response.iter_content(chunk_size=8192):
            file.write(chunk)
            progress_bar.update(len(chunk))


def download_chestxray_dataset(data_dir: str = "data/chestxray"):
    """
    Download Chest X-ray dataset from public source.
    
    This downloads a subset of chest X-ray images for pneumonia detection.
    Uses the publicly available dataset from Kaggle or similar source.
    """
    data_path = Path(data_dir)
    data_path.mkdir(parents=True, exist_ok=True)
    
    print("Downloading Chest X-ray dataset...")
    print("Note: This will download sample images for training.")
    
    # Create directory structure
    train_dir = data_path / "train"
    val_dir = data_path / "val"
    test_dir = data_path / "test"
    
    for split_dir in [train_dir, val_dir, test_dir]:
        (split_dir / "NORMAL").mkdir(parents=True, exist_ok=True)
        (split_dir / "PNEUMONIA").mkdir(parents=True, exist_ok=True)
    
    # Download sample images from a public repository
    # Using a GitHub repository with sample chest X-ray images
    base_url = "https://raw.githubusercontent.com/ieee8023/covid-chestxray-dataset/master/images/"
    
    # Sample image URLs (these are example URLs - in production, use actual dataset)
    sample_images = [
        # Add actual image URLs here or download from a public dataset
    ]
    
    print(f"Dataset structure created at: {data_path}")
    print("\nTo download the full dataset:")
    print("1. Visit: https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia")
    print("2. Download the dataset")
    print("3. Extract to: data/chestxray/")
    print("\nOr use the provided download_sample_images() function.")
    
    return data_path


def download_sample_images(data_dir: str = "data/chestxray"):
    """
    Download a small set of sample chest X-ray images for testing.
    These are placeholder images - replace with actual dataset.
    """
    data_path = Path(data_dir)
    
    print("\nDownloading sample images...")
    print("Note: For production use, download the full dataset from:")
    print("https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia")
    
    # Create a script to help users download the dataset
    download_script = data_path / "download_instructions.txt"
    with open(download_script, 'w') as f:
        f.write("""
CHEST X-RAY DATASET DOWNLOAD INSTRUCTIONS
==========================================

1. Download the Chest X-ray Pneumonia dataset from Kaggle:
   https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia

2. Extract the dataset to: data/chestxray/

3. Expected structure:
   data/chestxray/
   ├── train/
   │   ├── NORMAL/
   │   └── PNEUMONIA/
   ├── test/
   │   ├── NORMAL/
   │   └── PNEUMONIA/
   └── val/
       ├── NORMAL/
       └── PNEUMONIA/

4. Run the training script:
   python scripts/train_model.py

Alternatively, you can use the NIH ChestX-ray14 dataset or other public medical imaging datasets.
        """)
    
    print(f"\nDownload instructions saved to: {download_script}")
    return data_path


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Download medical imaging dataset")
    parser.add_argument("--data-dir", type=str, default="data/chestxray",
                       help="Directory to store dataset")
    parser.add_argument("--sample-only", action="store_true",
                       help="Only create directory structure and instructions")
    
    args = parser.parse_args()
    
    if args.sample_only:
        download_sample_images(args.data_dir)
    else:
        download_chestxray_dataset(args.data_dir)



