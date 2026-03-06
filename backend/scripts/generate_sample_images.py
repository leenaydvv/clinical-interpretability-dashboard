#!/usr/bin/env python3
"""Generate sample test images for the Clinical Interpretability Dashboard."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from pathlib import Path
import os


def create_chest_xray_placeholder(output_path: str, label: str = "Test X-ray"):
    """Create a placeholder chest X-ray image."""
    # Create a grayscale image (typical for X-rays)
    width, height = 512, 512
    img = Image.new('RGB', (width, height), color='black')
    draw = ImageDraw.Draw(img)
    
    # Add some structure to simulate X-ray appearance
    # Draw rib-like structures
    for i in range(5):
        y = 100 + i * 80
        draw.ellipse([50, y-10, width-50, y+10], fill='gray', outline='lightgray')
    
    # Add lung-like shapes
    draw.ellipse([100, 150, 200, 350], fill='darkgray', outline='gray')
    draw.ellipse([width-200, 150, width-100, 350], fill='darkgray', outline='gray')
    
    # Add heart shadow
    draw.ellipse([width//2-40, 200, width//2+40, 280], fill='gray', outline='lightgray')
    
    # Add text label
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
    except:
        font = ImageFont.load_default()
    
    text = f"{label}\n(Test Image)"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    draw.text(((width-text_width)//2, height-50-text_height), text, fill='white', font=font)
    
    img.save(output_path, 'JPEG', quality=95)
    print(f"Created: {output_path}")


def create_brain_mri_placeholder(output_path: str, label: str = "Test MRI"):
    """Create a placeholder brain MRI image."""
    width, height = 256, 256
    img = Image.new('RGB', (width, height), color='black')
    draw = ImageDraw.Draw(img)
    
    # Create brain-like circular structure
    center_x, center_y = width // 2, height // 2
    radius = 100
    
    # Outer brain outline
    draw.ellipse([center_x-radius, center_y-radius, center_x+radius, center_y+radius], 
                 fill='darkgray', outline='gray')
    
    # Inner structures (ventricles, etc.)
    draw.ellipse([center_x-30, center_y-20, center_x+30, center_y+20], 
                 fill='black', outline='darkgray')
    
    # Add some texture
    for i in range(20):
        x = center_x + np.random.randint(-80, 80)
        y = center_y + np.random.randint(-80, 80)
        if (x-center_x)**2 + (y-center_y)**2 < radius**2:
            draw.ellipse([x-2, y-2, x+2, y+2], fill='gray')
    
    # Add label
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
    except:
        font = ImageFont.load_default()
    
    text = f"{label}\n(Test Image)"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    draw.text(((width-text_width)//2, height-40), text, fill='white', font=font)
    
    img.save(output_path, 'JPEG', quality=95)
    print(f"Created: {output_path}")


def create_skin_lesion_placeholder(output_path: str, label: str = "Test Skin"):
    """Create a placeholder skin lesion image."""
    width, height = 512, 512
    img = Image.new('RGB', (width, height), color='lightgray')
    draw = ImageDraw.Draw(img)
    
    # Create skin-like background with some variation
    for i in range(0, width, 10):
        for j in range(0, height, 10):
            color_val = np.random.randint(200, 255)
            draw.rectangle([i, j, i+10, j+10], fill=(color_val, color_val-20, color_val-40))
    
    # Add a lesion-like circular area
    center_x, center_y = width // 2, height // 2
    lesion_radius = 60
    
    # Outer ring (irregular border)
    dark_brown = (101, 67, 33)  # RGB for dark brown
    brown = (139, 69, 19)  # RGB for brown
    for angle in range(0, 360, 5):
        rad = np.radians(angle)
        r = lesion_radius + np.random.randint(-5, 5)
        x = center_x + int(r * np.cos(rad))
        y = center_y + int(r * np.sin(rad))
        draw.ellipse([x-3, y-3, x+3, y+3], fill=dark_brown)
    
    # Inner lesion area
    draw.ellipse([center_x-lesion_radius+10, center_y-lesion_radius+10, 
                  center_x+lesion_radius-10, center_y+lesion_radius-10], 
                 fill=brown, outline=dark_brown)
    
    # Add some texture inside lesion
    for i in range(30):
        x = center_x + np.random.randint(-lesion_radius+20, lesion_radius-20)
        y = center_y + np.random.randint(-lesion_radius+20, lesion_radius-20)
        if (x-center_x)**2 + (y-center_y)**2 < (lesion_radius-20)**2:
            draw.ellipse([x-2, y-2, x+2, y+2], fill=dark_brown)
    
    # Add label
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
    except:
        font = ImageFont.load_default()
    
    text = f"{label}\n(Test Image)"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    draw.text(((width-text_width)//2, 20), text, fill='black', font=font)
    
    img.save(output_path, 'JPEG', quality=95)
    print(f"Created: {output_path}")


def main():
    """Generate sample test images."""
    output_dir = Path("sample_images")
    output_dir.mkdir(exist_ok=True)
    
    print("Generating sample test images...")
    print("=" * 60)
    
    # Create 5 sample images
    create_chest_xray_placeholder(
        str(output_dir / "sample_xray_1_pneumonia.jpg"),
        "Chest X-ray - Pneumonia"
    )
    
    create_chest_xray_placeholder(
        str(output_dir / "sample_xray_2_normal.jpg"),
        "Chest X-ray - Normal"
    )
    
    create_chest_xray_placeholder(
        str(output_dir / "sample_xray_3_effusion.jpg"),
        "Chest X-ray - Effusion"
    )
    
    create_brain_mri_placeholder(
        str(output_dir / "sample_mri_1_glioma.jpg"),
        "Brain MRI - Glioma"
    )
    
    create_skin_lesion_placeholder(
        str(output_dir / "sample_skin_1_lesion.jpg"),
        "Skin Lesion"
    )
    
    print("=" * 60)
    print(f"\n✅ Generated 5 sample images in: {output_dir}/")
    print("\nFiles created:")
    for img_file in sorted(output_dir.glob("*.jpg")):
        print(f"  - {img_file.name}")
    
    print("\n💡 Note: These are placeholder images for testing the system.")
    print("   For medically accurate predictions, use real medical images from public datasets.")
    print("   See: sample_images/README.md for more information.")


if __name__ == "__main__":
    main()

