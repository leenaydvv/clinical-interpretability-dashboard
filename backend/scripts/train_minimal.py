#!/usr/bin/env python3
"""Train models with minimal datasets (quick testing)."""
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
