# Sample Medical Images

## Important Note

Due to medical data privacy and licensing restrictions, we cannot provide actual medical images in this repository. However, here are several options to obtain test images:

## Option 1: Public Medical Imaging Datasets

### NIH ChestX-ray8 Dataset
- **Source**: https://nihcc.app.box.com/v/ChestXray-NIHCC
- **License**: Public domain / Research use
- **Contains**: ~112,000 chest X-ray images
- **Format**: PNG files
- **Usage**: Download and use images from the test set

### ISIC Archive (Skin Lesions)
- **Source**: https://www.isic-archive.com/
- **License**: CC BY-NC 4.0
- **Contains**: 20,000+ dermoscopic images
- **Format**: JPEG/PNG
- **Usage**: Free for research, download sample images

### BraTS (Brain MRI)
- **Source**: https://www.med.upenn.edu/cbica/brats2021/data.html
- **License**: Research use agreement
- **Contains**: Brain MRI scans
- **Format**: NIfTI files
- **Usage**: Requires registration

## Option 2: Create Test Placeholder Images

For basic functionality testing, you can use any image file:

```bash
# Create a simple test image (224x224 pixels)
# This won't give meaningful predictions but tests the pipeline

# Using ImageMagick (if installed):
convert -size 224x224 xc:gray test_xray.jpg

# Or use any existing image file
```

## Option 3: Use Sample Images from Datasets

After downloading datasets, you can use:

1. **Chest X-ray**: Extract a few images from NIH ChestX-ray8 test set
2. **Skin Lesion**: Download a few ISIC images
3. **Brain MRI**: Extract slices from BraTS dataset

## Recommended Test Images

For meaningful results, use:

1. **Chest X-ray (Pneumonia)**: 
   - From NIH ChestX-ray8 with "Pneumonia" label
   - File naming: Look for images with pneumonia findings

2. **Chest X-ray (Normal)**:
   - From NIH ChestX-ray8 with "No Finding" label

3. **Chest X-ray (Effusion)**:
   - From NIH ChestX-ray8 with "Effusion" label

4. **Skin Lesion (Melanoma)**:
   - From ISIC Archive with "melanoma" label

5. **Skin Lesion (Benign)**:
   - From ISIC Archive with "benign" label

## Quick Test Setup

1. **Download NIH ChestX-ray8** (small subset for testing):
   ```bash
   # Download from the official source
   # Extract to: data/chestxray8/images/
   ```

2. **Select 5 test images**:
   - 1 Normal chest X-ray
   - 1 Pneumonia chest X-ray
   - 1 Effusion chest X-ray
   - 1 Infiltration chest X-ray
   - 1 Additional (any type)

3. **Use with corresponding blood reports**:
   - Match image type with appropriate blood report
   - See correlation results

## File Naming Convention

For easy testing, name your test images:
- `test_normal_xray.jpg`
- `test_pneumonia_xray.jpg`
- `test_effusion_xray.jpg`
- `test_infiltration_xray.jpg`
- `test_skin_lesion.jpg`

## Testing Workflow

1. Upload image → Get prediction
2. Upload corresponding blood report
3. View correlation panel
4. Compare agreement scores

## Important Reminders

- ⚠️ **No real patient data**: Use only de-identified, publicly available datasets
- ⚠️ **Research use only**: Respect dataset licenses
- ⚠️ **Not for diagnosis**: These are test images for system validation only



