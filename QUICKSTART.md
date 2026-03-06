# Quick Start Guide

## Prerequisites Check

Before starting, ensure you have:
- Python 3.8+ installed
- Node.js 16+ installed
- npm or yarn installed

## Step-by-Step Setup

### 1. Backend Setup (Terminal 1)

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn app.main:app --reload --port 8000
```

The backend API will be running at `http://localhost:8000`

### 2. Frontend Setup (Terminal 2)

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The frontend will be running at `http://localhost:3000`

### 3. Using the Dashboard

1. **Upload Medical Image**:
   - Select image type (X-ray, MRI, or Skin)
   - Choose an image file
   - Click "Analyze Image"
   - View prediction and explainability visualizations

2. **Upload Blood Report**:
   - Option 1: Upload CSV file (see `sample_blood_report.csv` for format)
   - Option 2: Enter lab values manually
   - View lab parameter summary table

3. **View Correlation**:
   - After uploading both image and lab data, the correlation panel will automatically update
   - See agreement status and combined confidence

## Testing

### Test Image Upload
- Use any medical image (X-ray, MRI, or skin image)
- The system will generate predictions and explainability visualizations

### Test Blood Report
- Use the provided `sample_blood_report.csv` file
- Or manually enter values:
  - WBC: 12.5
  - CRP: 5.2
  - ESR: 25

## Troubleshooting

### Backend Issues
- **Port 8000 already in use**: Change port in `uvicorn` command
- **Module not found**: Ensure virtual environment is activated and dependencies are installed
- **CUDA errors**: The system works on CPU, but GPU can be used if available

### Frontend Issues
- **Port 3000 already in use**: Vite will automatically use the next available port
- **API connection errors**: Ensure backend is running on port 8000
- **Build errors**: Delete `node_modules` and run `npm install` again

### Common Issues
- **CORS errors**: Check that backend CORS is configured for `http://localhost:3000`
- **Image processing errors**: Ensure image is in a supported format (JPEG, PNG)
- **Lab parsing errors**: Check CSV format matches the expected structure

## API Testing

You can test the API directly using curl:

```bash
# Health check
curl http://localhost:8000/api/health

# Image prediction (replace with actual image path)
curl -X POST "http://localhost:8000/api/predict?image_type=xray" \
  -F "file=@path/to/image.jpg"

# Parse blood report (replace with actual CSV path)
curl -X POST "http://localhost:8000/api/parse-blood-report" \
  -F "file=@sample_blood_report.csv"
```

## Next Steps

- Review the full README.md for detailed documentation
- Explore the explainability visualizations
- Test different image types and lab values
- Review clinical assumptions and limitations

## Support

For issues or questions, refer to the main README.md file.



