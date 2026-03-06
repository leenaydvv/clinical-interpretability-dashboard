"""MIMIC-IV lab data parser (rule-based only, no ML training)."""
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional
from app.clinical_logic.lab_parser import LabParameter, get_normal_ranges


class MIMICLabParser:
    """
    MIMIC-IV lab data parser.
    
    Dataset: https://mimic.mit.edu/
    
    Note: This is for rule-based clinical matching only.
    No machine learning training is performed on lab data.
    Lab data is used only for late-fusion with imaging predictions.
    """
    
    def __init__(self, data_dir: Optional[str] = None):
        """
        Initialize MIMIC-IV lab parser.
        
        Args:
            data_dir: Optional path to MIMIC-IV data directory
                     If None, expects manual entry or CSV upload
        """
        self.data_dir = Path(data_dir) if data_dir else None
        
        # MIMIC-IV lab events table columns of interest
        self.lab_columns = {
            'itemid': 'Lab item ID',
            'valuenum': 'Numeric value',
            'valueuom': 'Unit of measurement',
            'label': 'Lab test name'
        }
        
        # Mapping of MIMIC item IDs to standard lab names
        # These are example mappings - adjust based on actual MIMIC-IV schema
        self.itemid_mapping = {
            # WBC (White Blood Cell Count)
            51300: 'WBC',  # Example item ID
            51301: 'WBC',
            # CRP (C-Reactive Protein)
            50889: 'CRP',
            # ESR (Erythrocyte Sedimentation Rate)
            51249: 'ESR',
            # Hemoglobin
            51222: 'Hemoglobin',
            # Glucose
            50931: 'Glucose',
            # Platelet
            51265: 'Platelet',
        }
    
    def parse_mimic_labevents(self, labevents_file: str) -> List[LabParameter]:
        """
        Parse MIMIC-IV labevents.csv file.
        
        Args:
            labevents_file: Path to MIMIC-IV labevents.csv
        
        Returns:
            List of LabParameter objects
        """
        if not Path(labevents_file).exists():
            raise FileNotFoundError(f"MIMIC-IV labevents file not found: {labevents_file}")
        
        # Load lab events
        # Note: MIMIC-IV files can be very large, consider chunking
        df = pd.read_csv(labevents_file, chunksize=10000) if Path(labevents_file).stat().st_size > 1000000 else pd.read_csv(labevents_file)
        
        parameters = []
        
        # Process in chunks if needed
        if isinstance(df, pd.io.parsers.TextFileReader):
            for chunk in df:
                parameters.extend(self._process_chunk(chunk))
        else:
            parameters = self._process_chunk(df)
        
        return parameters
    
    def _process_chunk(self, chunk: pd.DataFrame) -> List[LabParameter]:
        """Process a chunk of lab events."""
        parameters = []
        
        for _, row in chunk.iterrows():
            itemid = row.get('itemid')
            if itemid not in self.itemid_mapping:
                continue
            
            lab_name = self.itemid_mapping[itemid]
            value = row.get('valuenum')
            unit = row.get('valueuom', '')
            
            if pd.isna(value):
                continue
            
            # Get normal ranges
            ranges = get_normal_ranges(lab_name)
            status = "normal"
            if value < ranges['min']:
                status = "low"
            elif value > ranges['max']:
                status = "high"
            
            parameters.append(LabParameter(
                name=lab_name,
                value=float(value),
                unit=unit,
                normal_range_min=ranges['min'],
                normal_range_max=ranges['max'],
                status=status
            ))
        
        return parameters
    
    def parse_csv_export(self, csv_file: str) -> List[LabParameter]:
        """
        Parse a CSV export of MIMIC-IV lab data.
        
        This is a convenience method for pre-processed CSV files.
        """
        df = pd.read_csv(csv_file)
        return self._process_chunk(df)


# Note: MIMIC-IV requires data use agreement and credentials
# This parser is designed to work with:
# 1. Pre-processed CSV exports (no direct MIMIC-IV access required)
# 2. Manual entry through the dashboard
# 3. Standard lab report formats



