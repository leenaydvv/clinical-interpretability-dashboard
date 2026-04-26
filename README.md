# Clinical Interpretability Dashboard

A clinician-centric, full-stack platform for explainable medical image diagnosis that integrates imaging insights with blood report validation through a multi-modal framework. The system provides a complete machine learning pipeline, including training, evaluation, and deployment, ensuring accurate, transparent, and clinically reliable diagnostic outcomes.

## Overview

This research-grade system provides transparent, auditable AI decision support for medical imaging analysis. It includes:

- **Dataset Integration**: NIH ChestX-ray8, BraTS/TCGA-GBM, ISIC Archive
- **Model Training**: End-to-end training pipeline with comprehensive metrics
- **Medical Image Analysis**: AI-powered prediction using DenseNet-121/ResNet-50 (trained on medical data)
- **Explainability Visualizations**: Multiple methods (Grad-CAM, Grad-CAM++, Saliency, Occlusion, Integrated Gradients)
- **Evaluation Framework**: Quantitative and qualitative model evaluation
- **Blood Report Integration**: Lab parameter parsing and clinical correlation (MIMIC-IV compatible)
- **Multi-modal Fusion**: Late-fusion logic combining imaging and lab evidence

## ⚠️ Important Disclaimers

**This is a decision support tool only.**
- All outputs must be reviewed by qualified healthcare professionals
- This tool does NOT replace clinical judgment or professional medical diagnosis
- No patient identifiable data is stored
- Models are inference-only (no training performed)

## Project Structure

```
majorproject/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── main.py         # FastAPI application
│   │   ├── models/         # Model inference
│   │   ├── explainability/ # Explainability methods
│   │   ├── clinical_logic/ # Lab parsing and matching
│   │   └── utils/          # Image processing utilities
│   └── requirements.txt
├── frontend/               # React + Tailwind frontend
│   ├── src/
│   │   ├── App.jsx
│   │   └── components/     # React components
│   └── package.json
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Start the FastAPI server:
```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## API Endpoints

### POST `/api/predict`
Upload a medical image for AI prediction and explainability visualization.

**Parameters:**
- `file`: Image file (multipart/form-data)
- `image_type`: Type of image (`xray`, `mri`, `skin`)

**Response:**
```json
{
  "prediction": "Pneumonia",
  "confidence": 0.85,
  "probabilities": [0.1, 0.85, 0.05],
  "visualizations": {
    "gradcam": "base64_encoded_image",
    "gradcam_plus": "base64_encoded_image",
    "saliency": "base64_encoded_image",
    "occlusion": "base64_encoded_image",
    "integrated_gradients": "base64_encoded_image"
  }
}
```

### POST `/api/parse-blood-report`
Parse blood report from CSV or manual entry.

**Parameters:**
- `file`: CSV file (optional)
- `manual_data`: JSON string with manual lab values (optional)

**Response:**
```json
{
  "parameters": [
    {
      "name": "WBC",
      "value": 12.5,
      "unit": "×10³/μL",
      "normal_range_min": 4.0,
      "normal_range_max": 11.0,
      "status": "high"
    }
  ],
  "count": 1
}
```

### POST `/api/correlate`
Correlate imaging prediction with lab parameters.

**Body:**
```json
{
  "predicted_disease": "Pneumonia",
  "confidence": 0.85,
  "lab_parameters": [...]
}
```

**Response:**
```json
{
  "agreement": "strong_agreement",
  "agreement_score": 0.75,
  "combined_confidence": 0.82,
  "confidence_level": "high",
  "matches": [...],
  "mismatches": [...],
  "missing": [...]
}
```

## Clinical Assumptions

### Disease-to-Marker Mappings

The system uses rule-based clinical logic to map diseases to expected lab patterns:

**Pneumonia:**
- Expected: WBC↑, CRP↑, ESR↑
- Supporting markers: WBC, CRP, ESR

**Normal:**
- Expected: WBC normal, CRP normal
- Supporting markers: WBC, CRP

### Normal Ranges

The system uses simplified clinical ranges (in production, use comprehensive databases):

- **WBC**: 4.0 - 11.0 ×10³/μL
- **RBC**: 4.5 - 5.5 ×10⁶/μL
- **Hemoglobin**: 12.0 - 16.0 g/dL
- **CRP**: 0.0 - 3.0 mg/L
- **ESR**: 0.0 - 20.0 mm/hr
- **Glucose**: 70.0 - 100.0 mg/dL
- **Platelet**: 150.0 - 450.0 ×10³/μL

### Agreement Scoring

- **Strong Agreement** (≥75%): Lab markers strongly support imaging prediction
- **Partial Support** (50-74%): Some markers support, some conflict
- **Inconsistent** (<50%): Lab markers conflict with imaging prediction

### Combined Confidence

Late-fusion combines:
- Image confidence (70% weight)
- Lab agreement score (30% weight)

## Explainability Methods

1. **Grad-CAM**: Gradient-weighted Class Activation Mapping
2. **Grad-CAM++**: Improved localization with higher resolution
3. **Saliency Map**: Vanilla gradient-based saliency
4. **Occlusion Sensitivity**: Sensitivity to local occlusions
5. **Integrated Gradients**: Axiomatic attribution method

## Supported Image Types

- **Chest X-ray**: Pneumonia detection
- **Brain MRI**: Brain abnormality detection
- **Skin Lesion**: Skin condition analysis

## Blood Report Formats

### CSV Format
Expected columns:
- Parameter name (first column)
- Value with unit (subsequent columns)

Example:
```csv
Parameter,Value
WBC,12.5 ×10³/μL
CRP,5.2 mg/L
```

### Manual Entry
Enter lab values directly through the UI for:
- WBC
- CRP
- ESR
- Hemoglobin

## Dataset and Model Training

### Research-Grade Training

This system supports training on multiple medical imaging datasets:

1. **NIH ChestX-ray8** (Pneumonia, Effusion, Infiltration)
2. **BraTS/TCGA-GBM** (Brain MRI, Glioma classification)
3. **ISIC Archive** (Skin lesions, Melanoma vs Benign)

### Quick Setup

1. **Download Datasets** (see `RESEARCH_SETUP.md` for details):
   - NIH ChestX-ray8: https://nihcc.app.box.com/v/ChestXray-NIHCC
   - BraTS: https://www.med.upenn.edu/cbica/brats2021/data.html
   - ISIC: https://www.isic-archive.com/

2. **Train Models**:
   ```bash
   # Chest X-ray
   python scripts/train_research.py --dataset chestxray8 --data-dir data/chestxray8 --epochs 20
   
   # Brain MRI
   python scripts/train_research.py --dataset brats --data-dir data/brats --epochs 20
   
   # Skin Lesions
   python scripts/train_research.py --dataset isic --data-dir data/isic --epochs 20
   ```

3. **Trained models are automatically loaded** when starting the server.

See `RESEARCH_SETUP.md` and `RESEARCH_DOCUMENTATION.md` for detailed instructions.

### Model Architecture

- **Backbone**: DenseNet-121 (default) or ResNet-50
- **Classes**: 2 (Normal, Pneumonia) - trained on medical data
- **Input Size**: 224×224
- **Pretrained**: ImageNet weights + fine-tuned on chest X-ray data

**Note**: The system automatically loads trained weights from `models/` directory if available.

### Code Structure

- **Modular Design**: Separate modules for models, explainability, and clinical logic
- **Type Safety**: Pydantic models for data validation
- **Error Handling**: Comprehensive error handling with user-friendly messages
- **CORS**: Configured for local development

## Limitations

1. **Model Weights**: Uses randomly initialized weights (not trained on medical data)
2. **Lab Ranges**: Simplified normal ranges (use comprehensive database in production)
3. **Disease Mappings**: Limited disease-to-marker mappings (expandable)
4. **PDF Parsing**: CSV and manual entry only (PDF parsing can be added)
5. **Image Types**: Basic support for X-ray, MRI, and skin images

## Future Enhancements

- [ ] Load actual trained medical imaging model weights
- [ ] Expand disease-to-marker mappings
- [ ] Add PDF blood report parsing
- [ ] Support more image modalities
- [ ] Add user authentication and audit logging
- [ ] Implement comprehensive lab parameter database
- [ ] Add export functionality for clinical reports

## License

This project is for educational and research purposes only. Not for clinical use without proper validation and regulatory approval.

## Contact

For questions or issues, please refer to the project documentation or contact the development team.

