"""Download sample chest X-ray images for testing."""
import requests
from pathlib import Path
import os
from PIL import Image
import io


def download_sample_images(output_dir: str = "data/sample_images"):
    """
    Download a few sample chest X-ray images for testing.
    These are publicly available sample images.
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Sample image URLs from public repositories
    # Note: These are example URLs - replace with actual public image URLs
    sample_urls = [
        # Add actual public image URLs here
        # Example format:
        # ("normal_1.jpg", "https://example.com/normal1.jpg"),
        # ("pneumonia_1.jpg", "https://example.com/pneumonia1.jpg"),
    ]
    
    if not sample_urls:
        print("Creating placeholder instructions...")
        print("\nTo add sample images:")
        print("1. Download chest X-ray images from a public dataset")
        print("2. Place them in: data/sample_images/")
        print("3. Or use the full dataset from: data/chestxray/")
        
        # Create a README
        readme_path = output_path / "README.txt"
        with open(readme_path, 'w') as f:
            f.write("""
SAMPLE IMAGES DIRECTORY
=======================

Place sample chest X-ray images here for testing.

Recommended sources:
1. Kaggle Chest X-ray Pneumonia dataset:
   https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia

2. NIH ChestX-ray14 dataset:
   https://www.nih.gov/news-events/news-releases/nih-clinical-center-provides-one-largest-publicly-available-chest-x-ray-datasets-scientific-community

3. COVID-19 Chest X-ray dataset:
   https://github.com/ieee8023/covid-chestxray-dataset

For testing, you can use any chest X-ray image in JPG or PNG format.
            """)
        
        print(f"\nInstructions saved to: {readme_path}")
        return
    
    print(f"Downloading {len(sample_urls)} sample images...")
    
    for filename, url in sample_urls:
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                image = Image.open(io.BytesIO(response.content))
                image_path = output_path / filename
                image.save(image_path)
                print(f"Downloaded: {filename}")
            else:
                print(f"Failed to download {filename}: HTTP {response.status_code}")
        except Exception as e:
            print(f"Error downloading {filename}: {str(e)}")
    
    print(f"\nSample images saved to: {output_path}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Download sample chest X-ray images")
    parser.add_argument("--output-dir", type=str, default="data/sample_images",
                       help="Directory to save sample images")
    
    args = parser.parse_args()
    download_sample_images(args.output_dir)



