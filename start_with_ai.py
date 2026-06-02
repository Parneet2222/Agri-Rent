#!/usr/bin/env python3
"""
AgriTools Platform - AI-Enhanced Startup Script
This script will start the platform with AI features if dependencies are available
"""

import subprocess
import sys
import os
import time
import webbrowser

def check_dependencies():
    """Check if AI dependencies are available"""
    missing_deps = []
    
    try:
        import pandas
        import numpy
        import sklearn
        print("✅ AI dependencies found - Full AI features available")
        return True
    except ImportError as e:
        print(f"⚠️  AI dependencies missing: {e}")
        print("   The platform will run with basic features only")
        print("   To install AI dependencies, run: python install_ai_dependencies.py")
        return False

def start_platform():
    """Start the AgriTools platform"""
    print("🌱 Starting AgriTools Platform...")
    print("=" * 50)
    
    # Check dependencies
    ai_available = check_dependencies()
    
    if ai_available:
        print("🚀 Starting with full AI features...")
    else:
        print("🚀 Starting with basic features...")
    
    print("\n📱 Frontend will be available at: http://localhost:8501")
    print("🔧 Backend API will be available at: http://localhost:5000")
    print("\n⚠️  Keep this terminal open. Press Ctrl+C to stop.")
    
    try:
        # Start the main application
        import agritools_app
    except KeyboardInterrupt:
        print("\n🛑 Stopping AgriTools Platform...")
        print("✅ Platform stopped successfully")

if __name__ == "__main__":
    start_platform()
