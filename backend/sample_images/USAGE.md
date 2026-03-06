# Sample Images Usage Guide

## Generated Test Images

This directory contains 5 placeholder test images that you can use to test the Clinical Interpretability Dashboard.

### Available Images

1. **sample_xray_1_pneumonia.jpg** - Chest X-ray placeholder (for pneumonia testing)
2. **sample_xray_2_normal.jpg** - Chest X-ray placeholder (for normal testing)
3. **sample_xray_3_effusion.jpg** - Chest X-ray placeholder (for effusion testing)
4. **sample_mri_1_glioma.jpg** - Brain MRI placeholder (for glioma testing)
5. **sample_skin_1_lesion.jpg** - Skin lesion placeholder (for lesion testing)

## How to Use

### In the Dashboard (http://localhost:3000)

1. **Upload a Chest X-ray**:
   - Select "Chest X-ray" as image type
   - Upload: `sample_xray_1_pneumonia.jpg`
   - Click "Analyze Image"
   - Then upload: `sample_reports/blood_report_1_pneumonia.csv`
   - See correlation results!

2. **Upload a Normal X-ray**:
   - Select "Chest X-ray" as image type
   - Upload: `sample_xray_2_normal.jpg`
   - Then upload: `sample_reports/blood_report_2_normal.csv`
   - See how normal values correlate

3. **Upload Brain MRI**:
   - Select "Brain MRI" as image type
   - Upload: `sample_mri_1_glioma.jpg`
   - View predictions and explainability

4. **Upload Skin Lesion**:
   - Select "Skin Lesion" as image type
   - Upload: `sample_skin_1_lesion.jpg`
   - View melanoma vs benign predictions

### Via API

```bash
# Test chest X-ray prediction
curl -X POST "http://localhost:8000/api/predict?image_type=xray" \
     -F "file=@sample_images/sample_xray_1_pneumonia.jpg"

# Test brain MRI
curl -X POST "http://localhost:8000/api/predict?image_type=mri" \
     -F "file=@sample_images/sample_mri_1_glioma.jpg"

# Test skin lesion
curl -X POST "http://localhost:8000/api/predict?image_type=skin" \
     -F "file=@sample_images/sample_skin_1_lesion.jpg"
```

## Testing Scenarios

### Scenario 1: Pneumonia with Supporting Labs
- **Image**: `sample_xray_1_pneumonia.jpg`
- **Blood Report**: `sample_reports/blood_report_1_pneumonia.csv`
- **Expected**: Strong agreement, high combined confidence

### Scenario 2: Normal with Normal Labs
- **Image**: `sample_xray_2_normal.jpg`
- **Blood Report**: `sample_reports/blood_report_2_normal.csv`
- **Expected**: Strong agreement, supports normal finding

### Scenario 3: Effusion with Moderate Labs
- **Image**: `sample_xray_3_effusion.jpg`
- **Blood Report**: `sample_reports/blood_report_3_effusion.csv`
- **Expected**: Partial support, moderate confidence

## Important Notes

⚠️ **These are placeholder images** - They are designed to test the system functionality, not for medical diagnosis.

⚠️ **Predictions may not be accurate** - Without trained models, predictions use ImageNet pretrained weights.

⚠️ **For accurate results**:
- Train models on medical datasets (see RESEARCH_SETUP.md)
- Use real medical images from public datasets
- See sample_images/README.md for dataset sources

## Regenerating Images

To regenerate the sample images:

```bash
cd backend
python3 scripts/generate_sample_images.py
```

## File Locations

- **Images**: `backend/sample_images/`
- **Blood Reports**: `backend/sample_reports/`
- **Script**: `backend/scripts/generate_sample_images.py`



