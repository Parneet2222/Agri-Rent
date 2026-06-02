#!/usr/bin/env python3
"""
Install AI dependencies for AgriTools Platform
This script will install the required packages for AI features
"""

import subprocess
import sys
import os

def install_package(package):
    """Install a package using pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ Successfully installed {package}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install {package}: {e}")
        return False

def main():
    print("🤖 Installing AI dependencies for AgriTools Platform...")
    print("=" * 60)
    
    # Required packages for AI features
    packages = [
        "scikit-learn",
        "pandas", 
        "numpy",
        "python-dotenv",
        "requests-oauthlib",
        "beautifulsoup4"
    ]
    
    success_count = 0
    total_packages = len(packages)
    
    for package in packages:
        print(f"Installing {package}...")
        if install_package(package):
            success_count += 1
    
    print("\n" + "=" * 60)
    print(f"Installation complete: {success_count}/{total_packages} packages installed successfully")
    
    if success_count == total_packages:
        print("🎉 All AI dependencies installed successfully!")
        print("You can now run the AgriTools Platform with full AI features.")
    else:
        print("⚠️  Some packages failed to install. The platform will work with basic features.")
        print("You can try installing the failed packages manually:")
        for package in packages:
            print(f"  pip install {package}")
    
    print("\nTo start the platform, run:")
    print("  python agritools_app.py")

if __name__ == "__main__":
    main()
