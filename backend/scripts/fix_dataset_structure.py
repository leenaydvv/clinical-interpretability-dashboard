#!/usr/bin/env python3
"""Fix dataset structure to match expected format."""
import shutil
from pathlib import Path


def fix_chestxray_structure():
    """Fix Chest X-ray dataset structure for Kaggle format."""
    source = Path("data/chestxray8/chest_xray")
    target = Path("data/chestxray8")
    
    if not source.exists():
        print("❌ Source not found: data/chestxray8/chest_xray/")
        return False
    
    print("Fixing Chest X-ray structure...")
    print(f"Source: {source}")
    print(f"Target: {target}")
    
    # Move train, test, val to root level
    for split in ["train", "test", "val"]:
        src_split = source / split
        tgt_split = target / split
        
        if src_split.exists():
            if tgt_split.exists():
                print(f"  ⚠️  {split}/ already exists, merging...")
                # Merge contents
                for class_dir in src_split.iterdir():
                    if class_dir.is_dir():
                        tgt_class = tgt_split / class_dir.name
                        tgt_class.mkdir(parents=True, exist_ok=True)
                        for img in class_dir.glob("*.jpeg"):
                            shutil.copy2(img, tgt_class / img.name)
            else:
                print(f"  ✅ Moving {split}/ to root...")
                shutil.move(str(src_split), str(tgt_split))
    
    print("✅ Chest X-ray structure fixed!")
    return True


def fix_isic_structure():
    """Fix ISIC dataset structure."""
    # Check multiple possible locations
    possible_sources = [
        Path("data/isic/skin"),
        Path("data/isic"),
    ]
    
    source = None
    for path in possible_sources:
        if path.exists():
            # Check if it has train/test with benign/malignant
            if (path / "train/benign").exists() or (path / "train/malignant").exists():
                source = path
                break
    
    if not source:
        print("❌ ISIC structure not found in expected locations")
        print("   Looking for: data/isic/skin/ or data/isic/ with train/test/benign/malignant")
        return False
    
    target = Path("data/isic")
    
    print("Fixing ISIC structure...")
    print(f"Source: {source}")
    print(f"Target: {target}")
    
    # If source is already at target, check if structure is correct
    if source == target:
        # Check if train/test exist directly
        if (target / "train/benign").exists() or (target / "train/malignant").exists():
            print("  ✅ Structure already correct!")
            return True
    
    # Move train and test to root if needed
    for split in ["train", "test"]:
        src_split = source / split
        tgt_split = target / split
        
        if src_split.exists():
            if tgt_split.exists():
                print(f"  ⚠️  {split}/ already exists, merging...")
                for class_dir in src_split.iterdir():
                    if class_dir.is_dir() and class_dir.name in ["benign", "malignant"]:
                        tgt_class = tgt_split / class_dir.name
                        tgt_class.mkdir(parents=True, exist_ok=True)
                        for img in class_dir.glob("*.jpg"):
                            shutil.copy2(img, tgt_class / img.name)
                        for img in class_dir.glob("*.png"):
                            shutil.copy2(img, tgt_class / img.name)
            else:
                print(f"  ✅ Moving {split}/ to root...")
                shutil.move(str(src_split), str(tgt_split))
    
    print("✅ ISIC structure fixed!")
    return True


def main():
    print("=" * 60)
    print("FIXING DATASET STRUCTURE")
    print("=" * 60)
    print("\nThis will reorganize your datasets to match expected structure.\n")
    
    fixed_chest = fix_chestxray_structure()
    print()
    fixed_isic = fix_isic_structure()
    
    print("\n" + "=" * 60)
    if fixed_chest and fixed_isic:
        print("✅ ALL DATASETS FIXED!")
        print("\nYou can now train models:")
        print("  python scripts/train_research.py --dataset chestxray8 --data-dir data/chestxray8")
        print("  python scripts/train_research.py --dataset isic --data-dir data/isic")
    else:
        print("⚠️  Some datasets may need manual adjustment")
        print("   Check the structure and run again if needed")
    print("=" * 60)


if __name__ == "__main__":
    main()



