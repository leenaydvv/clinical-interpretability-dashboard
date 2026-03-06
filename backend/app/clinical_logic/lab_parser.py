"""Blood report parsing and lab parameter extraction."""
import pandas as pd
import re
from typing import Dict, List, Optional
from pydantic import BaseModel


class LabParameter(BaseModel):
    """Model for lab parameter."""
    name: str
    value: float
    unit: str
    normal_range_min: float
    normal_range_max: float
    status: str  # "normal", "high", "low"


def parse_csv_blood_report(file_path: str) -> List[LabParameter]:
    """Parse CSV blood report."""
    try:
        df = pd.read_csv(file_path)
        parameters = []
        
        # Common lab parameter mappings
        parameter_mappings = {
            'wbc': 'WBC',
            'white blood cell': 'WBC',
            'rbc': 'RBC',
            'red blood cell': 'RBC',
            'hemoglobin': 'Hemoglobin',
            'hgb': 'Hemoglobin',
            'hb': 'Hemoglobin',
            'crp': 'CRP',
            'c-reactive protein': 'CRP',
            'esr': 'ESR',
            'erythrocyte sedimentation rate': 'ESR',
            'glucose': 'Glucose',
            'blood sugar': 'Glucose',
            'platelet': 'Platelet',
            'plt': 'Platelet',
        }
        
        for _, row in df.iterrows():
            param_name = str(row.iloc[0]).lower()
            value = None
            unit = ""
            
            # Try to extract value and unit
            for col in df.columns[1:]:
                cell_value = str(row[col])
                # Extract numeric value
                match = re.search(r'(\d+\.?\d*)', cell_value)
                if match:
                    value = float(match.group(1))
                    # Extract unit
                    unit_match = re.search(r'([a-zA-Z/]+)', cell_value)
                    if unit_match:
                        unit = unit_match.group(1)
                    break
            
            if value is not None:
                # Map to standard name
                standard_name = None
                for key, val in parameter_mappings.items():
                    if key in param_name:
                        standard_name = val
                        break
                
                if standard_name:
                    # Get normal ranges (simplified - in production, use comprehensive database)
                    ranges = get_normal_ranges(standard_name)
                    status = "normal"
                    if value < ranges['min']:
                        status = "low"
                    elif value > ranges['max']:
                        status = "high"
                    
                    parameters.append(LabParameter(
                        name=standard_name,
                        value=value,
                        unit=unit,
                        normal_range_min=ranges['min'],
                        normal_range_max=ranges['max'],
                        status=status
                    ))
        
        return parameters
    except Exception as e:
        raise ValueError(f"Error parsing CSV: {str(e)}")


def parse_manual_entry(data: Dict) -> List[LabParameter]:
    """Parse manually entered lab data."""
    parameters = []
    
    for param_name, param_data in data.items():
        value = param_data.get('value')
        unit = param_data.get('unit', '')
        
        if value is not None:
            ranges = get_normal_ranges(param_name)
            status = "normal"
            if value < ranges['min']:
                status = "low"
            elif value > ranges['max']:
                status = "high"
            
            parameters.append(LabParameter(
                name=param_name,
                value=value,
                unit=unit,
                normal_range_min=ranges['min'],
                normal_range_max=ranges['max'],
                status=status
            ))
    
    return parameters


def get_normal_ranges(parameter_name: str) -> Dict[str, float]:
    """Get normal ranges for lab parameters (simplified clinical ranges)."""
    ranges = {
        'WBC': {'min': 4.0, 'max': 11.0, 'unit': '×10³/μL'},
        'RBC': {'min': 4.5, 'max': 5.5, 'unit': '×10⁶/μL'},
        'Hemoglobin': {'min': 12.0, 'max': 16.0, 'unit': 'g/dL'},
        'CRP': {'min': 0.0, 'max': 3.0, 'unit': 'mg/L'},
        'ESR': {'min': 0.0, 'max': 20.0, 'unit': 'mm/hr'},
        'Glucose': {'min': 70.0, 'max': 100.0, 'unit': 'mg/dL'},
        'Platelet': {'min': 150.0, 'max': 450.0, 'unit': '×10³/μL'},
    }
    
    return ranges.get(parameter_name, {'min': 0.0, 'max': 100.0, 'unit': ''})



