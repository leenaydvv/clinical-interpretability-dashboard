"""FastAPI backend for Clinical Interpretability Dashboard."""
from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, List
from pathlib import Path
import torch
from PIL import Image
import io
import base64
import numpy as np
import cv2
import os

from app.models.inference_model import load_model, predict
from app.utils.image_processing import preprocess_image
from app.explainability.gradcam import GradCAM, GradCAMPlusPlus, apply_colormap
from app.explainability.saliency import generate_saliency_map, generate_occlusion_sensitivity
from app.explainability.integrated_gradients import generate_integrated_gradients
from app.clinical_logic.lab_parser import parse_csv_blood_report, parse_manual_entry, LabParameter
from app.clinical_logic.disease_matching import match_labs_to_disease, calculate_combined_confidence

app = FastAPI(
    title="Clinical Interpretability Dashboard API",
    description="Explainable AI for medical imaging diagnosis with multi-modal confirmation",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global models (loaded once at startup) - one per dataset type
models = {
    "xray": None,      # Chest X-ray model
    "mri": None,       # Brain MRI model
    "skin": None       # Skin lesion model
}
model_classes = {
    "xray": None,
    "mri": None,
    "skin": None
}
default_model_name = "densenet121"


@app.get("/")
def root():
    """Root route: API is running. Use the frontend or API docs."""
    return {
        "message": "Clinical Interpretability Dashboard API is running",
        "docs": "http://localhost:8000/docs",
        "health": "http://localhost:8000/api/health",
        "frontend": "http://localhost:5173"
    }


@app.on_event("startup")
async def load_models():
    """Load models on startup for each dataset type."""
    global models, model_classes
    
    # Use path relative to backend root so it works regardless of cwd
    _backend_root = Path(__file__).resolve().parent.parent
    models_dir = _backend_root / "models"
    
    # Dataset to model file mapping
    dataset_configs = {
        "xray": {
            "dataset_name": "chestxray8",
            "default_classes": ["Normal", "Pneumonia", "Effusion", "Infiltration"]
        },
        "mri": {
            "dataset_name": "brats",
            "default_classes": ["Normal", "Low-grade Glioma", "High-grade Glioma"]
        },
        "skin": {
            "dataset_name": "isic",
            "default_classes": ["Benign", "Melanoma"]
        }
    }
    
    for image_type, config in dataset_configs.items():
        dataset_name = config["dataset_name"]
        default_classes = config["default_classes"]
        
        # Try to find trained model
        model_path = None
        if models_dir.exists():
            # Try best model first
            best_model = models_dir / f"best_{default_model_name}_{dataset_name}.pth"
            if best_model.exists():
                model_path = str(best_model)
            else:
                # Try final model
                final_model = models_dir / f"final_{default_model_name}_{dataset_name}.pth"
                if final_model.exists():
                    model_path = str(final_model)
        
        # Load model
        if model_path and os.path.exists(model_path):
            checkpoint = torch.load(model_path, map_location='cpu')
            num_classes = checkpoint.get('num_classes', len(default_classes))
            classes = checkpoint.get('classes', default_classes)
            model = load_model(
                model_name=default_model_name,
                num_classes=num_classes,
                model_path=model_path
            )
            models[image_type] = model
            model_classes[image_type] = classes
            print(f"Loaded {default_model_name} model for {image_type} ({dataset_name}): {len(classes)} classes")
        else:
            # Fallback: Use simpler 3-class model for untrained case (xray only)
            if image_type == "xray":
                simple_classes = ["Normal", "Pneumonia", "Other"]
                num_classes = 3
            else:
                simple_classes = default_classes
                num_classes = len(default_classes)
            
            model = load_model(model_name=default_model_name, num_classes=num_classes)
            models[image_type] = model
            model_classes[image_type] = simple_classes
            print(f"[{image_type}] Using default weights (no trained checkpoint for {dataset_name})")
            print(f"   → For medical-grade predictions, train with: python scripts/train_research.py --dataset {dataset_name} --data-dir data/{dataset_name}")


def encode_image_to_base64(image_array: np.ndarray) -> str:
    """Encode numpy array image to base64 string."""
    # Convert to uint8
    if image_array.max() <= 1.0:
        image_array = (image_array * 255).astype(np.uint8)
    else:
        image_array = image_array.astype(np.uint8)
    
    # Encode to JPEG
    _, buffer = cv2.imencode('.jpg', image_array)
    img_base64 = base64.b64encode(buffer).decode('utf-8')
    return f"data:image/jpeg;base64,{img_base64}"


@app.post("/api/predict")
async def predict_image(
    file: UploadFile = File(...),
    image_type: str = "xray"
):
    """
    Predict disease from medical image.
    
    Returns prediction, confidence, and explainability visualizations.
    """
    try:
        # Read and preprocess image
        contents = await file.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Empty file. Please upload an image.")
        try:
            image = Image.open(io.BytesIO(contents))
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid image file. Use JPEG or PNG. ({str(e)})")
        image.load()
        
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Get model for this image type
        model = models.get(image_type)
        if model is None:
            raise HTTPException(
                status_code=500,
                detail=f"Model not loaded for image type: {image_type}"
            )
        
        # Preprocess this request's image (no caching; each upload gets fresh inference)
        image_tensor = preprocess_image(image, image_type)
        model.eval()
        
        # Predict using loaded trained model
        classes = model_classes.get(image_type)
        prediction = predict(model, image_tensor, class_names=classes)
        
        # Get target layer for explainability
        if hasattr(model, 'model_name'):
            current_model_name = model.model_name
        else:
            current_model_name = default_model_name
            
        if current_model_name == "densenet121":
            target_layer = model.backbone.features[-1]
        else:  # resnet50
            target_layer = model.backbone.layer4[-1]
        
        class_idx = prediction["class_index"]
        
        # Generate explainability visualizations
        # Create new instances for each method to avoid hook conflicts
        try:
            gradcam = GradCAM(model, target_layer)
            gradcam_heatmap = gradcam.generate(image_tensor.clone(), class_idx)
            del gradcam  # Clean up hooks
        except Exception as e:
            print(f"Grad-CAM error: {e}")
            gradcam_heatmap = np.zeros((224, 224))
        
        try:
            gradcam_plus = GradCAMPlusPlus(model, target_layer)
            gradcam_plus_heatmap = gradcam_plus.generate(image_tensor.clone(), class_idx)
            del gradcam_plus  # Clean up hooks
        except Exception as e:
            print(f"Grad-CAM++ error: {e}")
            gradcam_plus_heatmap = np.zeros((224, 224))
        
        try:
            saliency_map = generate_saliency_map(model, image_tensor, class_idx)
        except Exception as e:
            print(f"Saliency map error: {e}")
            saliency_map = np.zeros((224, 224))
        try:
            occlusion_map = generate_occlusion_sensitivity(model, image_tensor, class_idx)
        except Exception as e:
            print(f"Occlusion sensitivity error: {e}")
            occlusion_map = np.zeros((224, 224))
        try:
            integrated_grad = generate_integrated_gradients(model, image_tensor, class_idx)
        except Exception as e:
            print(f"Integrated gradients error: {e}")
            integrated_grad = np.zeros((224, 224))
        
        # Convert original image to numpy for overlay
        original_np = np.array(image.resize((224, 224)))
        
        # Create overlays
        gradcam_overlay = apply_colormap(gradcam_heatmap, original_np)
        gradcam_plus_overlay = apply_colormap(gradcam_plus_heatmap, original_np)
        
        # Encode visualizations
        visualizations = {
            "gradcam": encode_image_to_base64(gradcam_overlay),
            "gradcam_plus": encode_image_to_base64(gradcam_plus_overlay),
            "saliency": encode_image_to_base64(cv2.applyColorMap((saliency_map * 255).astype(np.uint8), cv2.COLORMAP_VIRIDIS)),
            "occlusion": encode_image_to_base64(cv2.applyColorMap((occlusion_map * 255).astype(np.uint8), cv2.COLORMAP_HOT)),
            "integrated_gradients": encode_image_to_base64(cv2.applyColorMap((integrated_grad * 255).astype(np.uint8), cv2.COLORMAP_JET))
        }
        
        return JSONResponse({
            "prediction": prediction["predicted_class"],
            "confidence": prediction["confidence"],
            "probabilities": prediction["probabilities"],
            "visualizations": visualizations,
            "disclaimer": "This is a decision support tool only. Not for diagnostic use."
        })
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@app.post("/api/parse-blood-report")
async def parse_blood_report(
    file: Optional[UploadFile] = File(None),
    manual_data: Optional[str] = Query(None)
):
    """
    Parse blood report from CSV or manual entry.
    
    Returns lab parameters with normal ranges and status.
    """
    try:
        if file:
            # Parse CSV
            contents = await file.read()
            import tempfile
            import os
            
            with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.csv') as tmp:
                tmp.write(contents)
                tmp_path = tmp.name
            
            try:
                parameters = parse_csv_blood_report(tmp_path)
            finally:
                os.unlink(tmp_path)
        
        elif manual_data:
            # Parse manual entry
            import json
            data = json.loads(manual_data)
            parameters = parse_manual_entry(data)
        
        else:
            raise HTTPException(status_code=400, detail="Either file or manual_data required")
        
        return JSONResponse({
            "parameters": [param.dict() for param in parameters],
            "count": len(parameters)
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parsing error: {str(e)}")


class CorrelationRequest(BaseModel):
    predicted_disease: str
    confidence: float
    lab_parameters: List[Dict]


@app.post("/api/correlate")
async def correlate_image_labs(request: CorrelationRequest):
    """
    Correlate imaging prediction with lab parameters.
    
    Returns agreement status and combined confidence.
    """
    try:
        # Convert lab parameters
        lab_params = [LabParameter(**param) for param in request.lab_parameters]
        
        # Match labs to disease
        lab_match = match_labs_to_disease(request.predicted_disease, lab_params)
        
        # Calculate combined confidence
        combined = calculate_combined_confidence(
            image_confidence=request.confidence,
            lab_agreement_score=lab_match["score"]
        )
        
        return JSONResponse({
            "agreement": lab_match["agreement"],
            "agreement_score": lab_match["score"],
            "matches": lab_match["matches"],
            "mismatches": lab_match["mismatches"],
            "missing": lab_match["missing"],
            "combined_confidence": combined["combined_confidence"],
            "confidence_level": combined["confidence_level"],
            "interpretation": combined["interpretation"],
            "disclaimer": "This correlation is for decision support only. Clinical judgment required."
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Correlation error: {str(e)}")


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    loaded_models = {k: v is not None for k, v in models.items()}
    return {
        "status": "healthy",
        "models": loaded_models,
        "default_model": default_model_name
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

