# Sample Blood Reports

This directory contains 5 sample blood report CSV files for testing the Clinical Interpretability Dashboard.

## Files

### 1. blood_report_1_pneumonia.csv
**Scenario**: Strong indicators of pneumonia/infection
- WBC: 13.2 (↑ High) - Elevated white blood cells
- CRP: 8.5 (↑ High) - High inflammation marker
- ESR: 32 (↑ High) - Elevated sedimentation rate
- **Expected Agreement**: Strong support for pneumonia prediction

### 2. blood_report_2_normal.csv
**Scenario**: All values within normal ranges
- WBC: 7.5 (✓ Normal)
- CRP: 1.2 (✓ Normal)
- ESR: 8 (✓ Normal)
- **Expected Agreement**: Supports "Normal" imaging prediction

### 3. blood_report_3_effusion.csv
**Scenario**: Moderate inflammation, possible effusion
- WBC: 9.8 (✓ Normal, slightly elevated)
- CRP: 4.1 (↑ High) - Moderate inflammation
- ESR: 18 (✓ Normal)
- **Expected Agreement**: Partial support for effusion

### 4. blood_report_4_infiltration.csv
**Scenario**: Indicators of lung infiltration/infection
- WBC: 11.5 (↑ High) - Elevated
- CRP: 6.8 (↑ High) - High inflammation
- ESR: 25 (↑ High) - Elevated
- **Expected Agreement**: Strong support for infiltration

### 5. blood_report_5_mixed.csv
**Scenario**: Low values, possible anemia or other condition
- WBC: 5.2 (✓ Normal, lower end)
- CRP: 0.8 (✓ Normal) - Low inflammation
- ESR: 5 (✓ Normal) - Low
- Platelet: 180 (↓ Low) - Slightly low
- **Expected Agreement**: May conflict with infection predictions

## Usage

1. **In the Dashboard**:
   - Go to "Blood Report Upload" section
   - Click "Upload CSV"
   - Select one of these files
   - Click "Parse Report"

2. **Via API**:
   ```bash
   curl -X POST "http://localhost:8000/api/parse-blood-report" \
        -F "file=@sample_reports/blood_report_1_pneumonia.csv"
   ```

## Clinical Notes

- These are **test data only** - not real patient data
- Values are designed to test different correlation scenarios
- Use with corresponding imaging predictions to see agreement patterns
- All values use standard clinical reference ranges

## Testing Scenarios

**Test 1**: Upload pneumonia image + blood_report_1_pneumonia.csv
→ Expected: Strong agreement, high combined confidence

**Test 2**: Upload normal image + blood_report_2_normal.csv
→ Expected: Strong agreement, supports normal finding

**Test 3**: Upload effusion image + blood_report_3_effusion.csv
→ Expected: Partial support, moderate confidence

**Test 4**: Upload infiltration image + blood_report_4_infiltration.csv
→ Expected: Strong agreement, high confidence

**Test 5**: Upload any abnormal image + blood_report_5_mixed.csv
→ Expected: Inconsistent/conflicting, lower confidence



