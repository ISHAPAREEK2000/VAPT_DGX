#!/bin/bash
echo "========================================="
echo " Starting VAPT Multi-Agent Engine (Demo) "
echo "========================================="
echo ""
echo "=> Navigating to Project Directory..."
cd /Users/apple/Desktop/HTTPS/vapt_system || exit

echo "=> Activating Python Virtual Environment..."
source venv/bin/activate

echo "=> Booting FastAPI Orchestrator and Web UI..."
echo "=> URL: http://localhost:8000"
echo "=> (Press CTRL+C to stop the server)"
echo ""
uvicorn app.main:app --host 0.0.0.0 --port 8000 --env-file .env
