
import os
import subprocess
import sys
import time

PORT = os.environ.get("PORT", "10000")

# Start FastAPI backend
backend = subprocess.Popen([
    sys.executable,
    "-m",
    "uvicorn",
    "backend.main:app",
    "--host",
    "127.0.0.1",
    "--port",
    "8000"
])

# Start Streamlit frontend
frontend = subprocess.Popen([
    sys.executable,
    "-m",
    "streamlit",
    "run",
    "frontend/app.py",
    "--server.address",
    "0.0.0.0",
    "--server.port",
    PORT,
    "--server.headless",
    "true"
])

try:
    frontend.wait()
finally:
    frontend.terminate()
    backend.terminate()
