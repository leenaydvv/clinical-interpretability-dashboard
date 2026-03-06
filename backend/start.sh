#!/bin/bash
# Start script for Clinical Interpretability Dashboard Backend

echo "Starting Clinical Interpretability Dashboard Backend..."
echo "Make sure you have activated your virtual environment and installed dependencies."

uvicorn app.main:app --reload --port 8000 --host 0.0.0.0



