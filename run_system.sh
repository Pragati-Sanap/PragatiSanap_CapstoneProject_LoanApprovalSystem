#!/bin/bash

# Startup script for Loan Approval System
# Runs both FastAPI backend and Streamlit frontend

echo "🚀 Loan Approval System Startup"
echo "======================================"
echo ""

# Activate virtual environment
echo "Activating Python virtual environment..."
source venv/bin/activate

echo "✓ Virtual environment activated"
echo ""

# Check if ports are available
echo "Checking if ports are available..."
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null ; then
    echo "❌ Port 8000 already in use"
    exit 1
fi

if lsof -Pi :8501 -sTCP:LISTEN -t >/dev/null ; then
    echo "❌ Port 8501 already in use"
    exit 1
fi

echo "✓ Ports available"
echo ""

# Start FastAPI backend in background
echo "Starting FastAPI backend on http://localhost:8000"
uvicorn src.gateway.fastapi_gateway:create_api_gateway --reload --port 8000 &
API_PID=$!

sleep 3

# Start Streamlit frontend
echo "Starting Streamlit UI on http://localhost:8501"
streamlit run src/ui/streamlit_app.py

# Cleanup
kill $API_PID 2>/dev/null
