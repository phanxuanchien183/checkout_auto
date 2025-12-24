#!/bin/bash
echo "Starting Hiwork API Server..."
echo ""
echo "API sẽ chạy tại: http://127.0.0.1:8000"
echo "Swagger UI: http://127.0.0.1:8000/docs"
echo ""
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

