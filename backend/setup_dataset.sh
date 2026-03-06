#!/bin/bash
# Setup script for downloading dataset and training model

echo "=========================================="
echo "Clinical Interpretability Dashboard Setup"
echo "=========================================="
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python3 is not installed"
    exit 1
fi

echo "Step 1: Setting up dataset directory structure..."
python3 scripts/download_dataset.py --sample-only

echo ""
echo "Step 2: Dataset setup complete!"
echo ""
echo "Next steps:"
echo "1. Download the Chest X-ray Pneumonia dataset from:"
echo "   https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia"
echo ""
echo "2. Extract it to: data/chestxray/"
echo "   Expected structure:"
echo "   data/chestxray/"
echo "   ├── train/"
echo "   │   ├── NORMAL/"
echo "   │   └── PNEUMONIA/"
echo "   ├── test/"
echo "   │   ├── NORMAL/"
echo "   │   └── PNEUMONIA/"
echo "   └── val/"
echo "       ├── NORMAL/"
echo "       └── PNEUMONIA/"
echo ""
echo "3. Train the model:"
echo "   python3 scripts/train_model.py --epochs 20"
echo ""
echo "4. Start the server:"
echo "   uvicorn app.main:app --reload"
echo ""
echo "For more details, see: DATASET_SETUP.md"



