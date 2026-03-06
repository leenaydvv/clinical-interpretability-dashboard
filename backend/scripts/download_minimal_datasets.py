#!/usr/bin/env python3
"""Download minimal subsets of datasets for quick testing and training."""
import os
from pathlib import Path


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


def setup_minimal_chestxray(data_dir: str = "data/chestxray8"):
    """
    Setup minimal ChestX-ray8 dataset (~500-1000 images).
    Uses a subset approach - downloads metadata and selects sample images.
    """
    data_path = Path(data_dir)
    data_path.mkdir(parents=True, exist_ok=True)
    images_dir = data_path / "images"
    images_dir.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("Minimal ChestX-ray8 Dataset Setup")
    print("=" * 60)
    print("\nThis will create a minimal dataset for testing.")
    print("For full training, download the complete dataset later.")
    print("\nOptions:")
    print("1. Download metadata CSV only (you provide images)")
    print("2. Use sample images from public sources")
    print("3. Create directory structure for manual download")
    
    # Create directory structure
    for split in ["train", "val", "test"]:
        for class_name in ["NORMAL", "PNEUMONIA", "EFFUSION", "INFILTRATION"]:
            (data_path / split / class_name).mkdir(parents=True, exist_ok=True)
    
    # Create instructions file
    instructions = data_path / "DOWNLOAD_INSTRUCTIONS.txt"
    with open(instructions, 'w') as f:
        f.write("""
MINIMAL CHESTX-RAY8 DATASET SETUP
==================================

Option 1: Download Small Subset from Kaggle
-------------------------------------------
1. Go to: https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia
2. Download only the "test" folder (smallest, ~200 images)
3. Extract to: data/chestxray8/
4. This gives you enough for quick testing

Option 2: Use NIH ChestX-ray8 (Selective Download)
---------------------------------------------------
1. Go to: https://nihcc.app.box.com/v/ChestXray-NIHCC
2. Download ONLY: images_001.tar.gz (first file, ~3-4 GB)
3. Download: Data_Entry_2017.csv
4. Extract images_001.tar.gz to: data/chestxray8/images/
5. Place Data_Entry_2017.csv in: data/chestxray8/

Option 3: Use Pre-processed Small Dataset
------------------------------------------
Search for "chest x-ray pneumonia small dataset" or "chest x-ray sample dataset"
Many researchers share smaller subsets for quick testing.

RECOMMENDED: Start with Option 1 (Kaggle test set)
- Smallest download (~200 MB)
- Enough for testing
- Can expand later if needed
        """)
    
    print(f"\n✅ Directory structure created at: {data_path}")
    print(f"📝 Instructions saved to: {instructions}")
    print("\n💡 RECOMMENDED: Download Kaggle test set (~200 MB)")
    print("   https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia")


def setup_minimal_isic(data_dir: str = "data/isic"):
    """
    Setup minimal ISIC dataset (~500-1000 images).
    """
    data_path = Path(data_dir)
    data_path.mkdir(parents=True, exist_ok=True)
    images_dir = data_path / "images"
    images_dir.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("Minimal ISIC Dataset Setup")
    print("=" * 60)
    
    # Create instructions
    instructions = data_path / "DOWNLOAD_INSTRUCTIONS.txt"
    with open(instructions, 'w') as f:
        f.write("""
MINIMAL ISIC DATASET SETUP
===========================

Option 1: Kaggle Small Dataset (RECOMMENDED)
--------------------------------------------
1. Go to: https://www.kaggle.com/datasets/fanconic/skin-cancer-malignant-vs-benign
2. Download the dataset (~2-3 GB)
3. Extract to: data/isic/
4. Expected structure:
   data/isic/
   ├── train/
   │   ├── benign/
   │   └── malignant/
   ├── test/
   └── metadata.csv

Option 2: ISIC Archive API (Selective Download)
------------------------------------------------
1. Go to: https://www.isic-archive.com/
2. Use filters: benign_malignant = "benign" OR "malignant"
3. Download first 500-1000 images
4. Export metadata CSV
5. Place in: data/isic/

Option 3: ISIC Challenge Data (Smaller)
-----------------------------------------
1. Go to: https://challenge.isic-archive.com/data
2. Download ISIC 2020 training data subset
3. Extract to: data/isic/

RECOMMENDED: Option 1 (Kaggle) - easiest and smallest
        """)
    
    print(f"\n✅ Directory structure created at: {data_path}")
    print(f"📝 Instructions saved to: {instructions}")


def setup_minimal_brats(data_dir: str = "data/brats"):
    """
    Setup minimal BraTS dataset structure.
    Note: BraTS doesn't have easy small subsets, but we can prepare structure.
    """
    data_path = Path(data_dir)
    data_path.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("Minimal BraTS Dataset Setup")
    print("=" * 60)
    print("\n⚠️  BraTS dataset is large and doesn't have small subsets.")
    print("   For testing, you can:")
    print("   1. Skip brain MRI for now (focus on X-ray and skin)")
    print("   2. Use sample NIfTI files from public sources")
    print("   3. Download only a few cases from Synapse")
    
    # Create structure
    for split in ["train", "val", "test"]:
        (data_path / split).mkdir(exist_ok=True)
    
    instructions = data_path / "DOWNLOAD_INSTRUCTIONS.txt"
    with open(instructions, 'w') as f:
        f.write("""
MINIMAL BRATS DATASET SETUP
============================

Option 1: Skip for Now (RECOMMENDED)
------------------------------------
Focus on Chest X-ray and Skin Lesion datasets first.
Brain MRI can be added later if needed.

Option 2: Download Few Cases from Synapse
-------------------------------------------
1. Register at: https://www.synapse.org/#!Synapse:syn25829067/wiki/610863
2. Download only 10-20 training cases (instead of all)
3. Extract to: data/brats/train/
4. This gives ~5-10 GB instead of 50-100 GB

Option 3: Use Public Sample NIfTI Files
-----------------------------------------
Search for "sample brain MRI nifti" or "brain tumor sample data"
Some researchers share sample files for testing.

Note: For production, you'll need the full dataset.
For testing the system, you can skip brain MRI.
        """)
    
    print(f"\n✅ Directory structure created at: {data_path}")
    print(f"📝 Instructions saved to: {instructions}")


def create_minimal_training_script():
    """Create a script for training with minimal datasets."""
    script_content = """#!/usr/bin/env python3
\"\"\"Train models with minimal datasets (quick testing).\"\"\"
import argparse
from scripts.train_research import train_model

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train with minimal dataset")
    parser.add_argument("--dataset", type=str, required=True,
                       choices=["chestxray8", "isic"],
                       help="Dataset (skip brats for minimal setup)")
    parser.add_argument("--data-dir", type=str, required=True,
                       help="Path to minimal dataset")
    parser.add_argument("--epochs", type=int, default=5,
                       help="Fewer epochs for quick testing")
    parser.add_argument("--batch-size", type=int, default=16,
                       help="Smaller batch size for limited data")
    
    args = parser.parse_args()
    
    print(f"Training with minimal {args.dataset} dataset...")
    print("This will be faster but less accurate than full training.")
    
    train_model(
        dataset_name=args.dataset,
        data_dir=args.data_dir,
        num_epochs=args.epochs,
        batch_size=args.batch_size
    )
"""
    
    script_path = Path("scripts/train_minimal.py")
    with open(script_path, 'w') as f:
        f.write(script_content)
    
    os.chmod(script_path, 0o755)
    print(f"✅ Created: {script_path}")


def main():
    """Setup minimal datasets for all types."""
    print("\n" + "=" * 60)
    print("  MINIMAL DATASET SETUP")
    print("=" * 60)
    print("\nThis will create directory structures and download instructions")
    print("for smaller, manageable dataset subsets.\n")
    
    # Setup each dataset
    setup_minimal_chestxray()
    print()
    setup_minimal_isic()
    print()
    setup_minimal_brats()
    print()
    
    # Create minimal training script
    create_minimal_training_script()
    
    print("\n" + "=" * 60)
    print("✅ MINIMAL DATASET SETUP COMPLETE")
    print("=" * 60)
    print("\n📋 Next Steps:")
    print("1. Follow instructions in each data/*/DOWNLOAD_INSTRUCTIONS.txt")
    print("2. Download small subsets (start with Kaggle options)")
    print("3. Train with minimal data:")
    print("   python scripts/train_minimal.py --dataset chestxray8 --data-dir data/chestxray8 --epochs 5")
    print("\n💡 RECOMMENDED ORDER:")
    print("   1. Kaggle Chest X-ray test set (~200 MB)")
    print("   2. Kaggle Skin Cancer dataset (~2-3 GB)")
    print("   3. Skip BraTS for now (focus on X-ray and skin)")


if __name__ == "__main__":
    from pathlib import Path
    main()

