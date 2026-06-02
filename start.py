#!/usr/bin/env python3
"""
AgriTools Platform - Simple Startup
Just run this file to start everything!
"""

import subprocess
import sys
import time
import webbrowser

def main():
    print("🌱 AgriTools Platform - Starting...")
    print("=" * 50)
    
    # Install packages if needed
    print("💡 Installing required packages...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ Packages installed successfully!")
    except:
        print("⚠️  Some packages may not be installed. Continuing...")
    
    print("\n🚀 Starting AgriTools Platform...")
    print("💡 This will open in your browser automatically")
    
    # Start the combined application
    try:
        process = subprocess.Popen([sys.executable, "agritools_app.py"])
        
        # Wait a moment then open browser
        time.sleep(8)
        try:
            webbrowser.open("http://localhost:8501")
        except:
            pass
        
        print("\n🎉 AgriTools Platform is running!")
        print("📱 Frontend: http://localhost:8501")
        print("🔧 Backend: http://localhost:5000")
        print("\n⚠️  Keep this window open. Press Ctrl+C to stop.")
        
        # Keep running
        process.wait()
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping services...")
        if 'process' in locals():
            process.terminate()
        print("✅ All services stopped")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
