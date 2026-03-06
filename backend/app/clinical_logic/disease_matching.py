"""Clinical logic for matching imaging predictions with lab parameters."""
from typing import Dict, List, Tuple
from app.clinical_logic.lab_parser import LabParameter


# Disease to supporting blood marker mappings
DISEASE_LAB_MARKERS = {
    "Pneumonia": {
        "supporting": ["WBC", "CRP", "ESR"],
        "expected_pattern": {
            "WBC": "high",  # Elevated white blood cells
            "CRP": "high",  # Elevated C-reactive protein
            "ESR": "high"   # Elevated erythrocyte sedimentation rate
        }
    },
    "Normal": {
        "supporting": ["WBC", "CRP"],
        "expected_pattern": {
            "WBC": "normal",
            "CRP": "normal"
        }
    },
    "Other": {
        "supporting": ["WBC", "CRP", "ESR"],
        "expected_pattern": {
            "WBC": "normal",  # Variable
            "CRP": "normal",
            "ESR": "normal"
        }
    }
}


def match_labs_to_disease(predicted_disease: str, lab_parameters: List[LabParameter]) -> Dict:
    """
    Match lab parameters to predicted disease and calculate agreement score.
    
    Returns:
        Dictionary with agreement status, score, and detailed analysis
    """
    if predicted_disease not in DISEASE_LAB_MARKERS:
        return {
            "agreement": "unknown",
            "score": 0.0,
            "details": "Disease not in clinical database"
        }
    
    disease_markers = DISEASE_LAB_MARKERS[predicted_disease]
    expected_pattern = disease_markers["expected_pattern"]
    supporting_markers = disease_markers["supporting"]
    
    # Create lab parameter lookup
    lab_dict = {param.name: param for param in lab_parameters}
    
    matches = []
    mismatches = []
    missing = []
    
    for marker in supporting_markers:
        if marker in lab_dict:
            lab_param = lab_dict[marker]
            expected_status = expected_pattern.get(marker, "normal")
            
            if lab_param.status == expected_status:
                matches.append({
                    "marker": marker,
                    "value": lab_param.value,
                    "status": lab_param.status,
                    "expected": expected_status,
                    "match": True
                })
            else:
                mismatches.append({
                    "marker": marker,
                    "value": lab_param.value,
                    "status": lab_param.status,
                    "expected": expected_status,
                    "match": False
                })
        else:
            missing.append(marker)
    
    # Calculate agreement score
    total_markers = len(supporting_markers)
    match_count = len(matches)
    
    if total_markers == 0:
        agreement_score = 0.0
    else:
        agreement_score = match_count / total_markers
    
    # Determine overall agreement status
    if agreement_score >= 0.75:
        agreement_status = "strong_agreement"
    elif agreement_score >= 0.5:
        agreement_status = "partial_support"
    elif agreement_score > 0:
        agreement_status = "partial_support"
    else:
        agreement_status = "inconsistent"
    
    return {
        "agreement": agreement_status,
        "score": agreement_score,
        "matches": matches,
        "mismatches": mismatches,
        "missing": missing,
        "details": f"{match_count}/{total_markers} markers match expected pattern"
    }


def calculate_combined_confidence(image_confidence: float, lab_agreement_score: float, 
                                   lab_weight: float = 0.3) -> Dict:
    """
    Late-fusion logic: Combine imaging confidence with lab agreement.
    
    Args:
        image_confidence: AI prediction confidence (0-1)
        lab_agreement_score: Lab parameter agreement score (0-1)
        lab_weight: Weight for lab evidence (default 0.3)
    
    Returns:
        Combined confidence and interpretation
    """
    image_weight = 1.0 - lab_weight
    
    combined_confidence = (image_weight * image_confidence) + (lab_weight * lab_agreement_score)
    
    # Determine confidence level
    if combined_confidence >= 0.8:
        level = "high"
    elif combined_confidence >= 0.6:
        level = "moderate"
    else:
        level = "low"
    
    return {
        "combined_confidence": combined_confidence,
        "image_confidence": image_confidence,
        "lab_agreement": lab_agreement_score,
        "confidence_level": level,
        "interpretation": f"Combined confidence: {combined_confidence:.2%} "
                         f"(Image: {image_confidence:.2%}, Lab: {lab_agreement_score:.2%})"
    }



