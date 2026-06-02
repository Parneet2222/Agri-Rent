#!/usr/bin/env python3
"""
AgriTools Platform - Simple Startup Script
This script will start both backend and frontend reliably
"""

import subprocess
import sys
import time
import webbrowser
import threading
import os

def start_backend():
    """Start the backend FastAPI server"""
    print("🚀 Starting Backend API Server...")
    print("   URL: http://localhost:5000")
    
    # Start backend in a separate process
    backend_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "agritools_app:app", "--host", "127.0.0.1", "--port", "5000", "--log-level", "info"],
        stdout=None,
        stderr=None
    )
    
    # Wait a bit for backend to start
    time.sleep(3)
    
    if backend_process.poll() is None:
        print("✅ Backend started successfully!")
        return backend_process
    else:
        print("❌ Backend failed to start!")
        return None

def start_frontend():
    """Start the frontend Streamlit app"""
    print("🌐 Starting Frontend Website...")
    print("   URL: http://localhost:8501")
    
    # Start frontend using streamlit
    frontend_process = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "agritools_app.py", "--server.port", "8501", "--server.headless", "true"],
        stdout=None,
        stderr=None
    )
    
    # Wait a bit for frontend to start
    time.sleep(5)
    
    if frontend_process.poll() is None:
        print("✅ Frontend started successfully!")
        return frontend_process
    else:
        print("❌ Frontend failed to start!")
        return None

def main():
    print("🌱 AgriTools Platform - Starting...")
    print("=" * 50)
    
    # Start backend
    backend_process = start_backend()
    if not backend_process:
        print("❌ Cannot start frontend without backend. Exiting.")
        return
    
    # Start frontend
    frontend_process = start_frontend()
    if not frontend_process:
        print("❌ Frontend failed to start. Stopping backend...")
        backend_process.terminate()
        return
    
    print("\n🎉 AgriTools Platform is now running!")
    print("📱 Frontend Website: http://localhost:8501")
    print("🔧 Backend API: http://localhost:5000")
    
    # Try to open browser
    try:
        webbrowser.open("http://localhost:8501")
    except:
        pass
    
    print("\n⚠️  Keep this terminal open. Press Ctrl+C to stop.")
    
    try:
        # Monitor both processes
        while True:
            if backend_process.poll() is not None:
                print("❌ Backend stopped unexpectedly!")
                break
            if frontend_process.poll() is not None:
                print("❌ Frontend stopped unexpectedly!")
                break
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping services...")
        if backend_process:
            backend_process.terminate()
        if frontend_process:
            frontend_process.terminate()
        print("✅ All services stopped")

if __name__ == "__main__":
    main()

