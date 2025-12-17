#!/usr/bin/env python3
"""
Setup script for Inventory Management System
"""

import sys
import subprocess
import os

def check_python_version():
    """Check if Python version is 3.8 or higher"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required.")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python version: {sys.version.split()[0]}")

def create_venv():
    """Create virtual environment"""
    print("\n📦 Creating virtual environment...")
    try:
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        print("✅ Virtual environment created successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to create virtual environment: {e}")
        return False

def get_pip_command():
    """Get the correct pip command based on OS"""
    if sys.platform == "win32":
        return os.path.join("venv", "Scripts", "pip.exe")
    else:
        return os.path.join("venv", "bin", "pip")

def install_dependencies():
    """Install required dependencies"""
    print("\n📥 Installing dependencies...")
    pip_cmd = get_pip_command()
    
    try:
        # Upgrade pip
        subprocess.run([pip_cmd, "install", "--upgrade", "pip"], check=True)
        
        # Install requirements
        subprocess.run([pip_cmd, "install", "-r", "requirements.txt"], check=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def test_installation():
    """Test if installation was successful"""
    print("\n🧪 Testing installation...")
    python_cmd = os.path.join("venv", "Scripts", "python.exe") if sys.platform == "win32" else os.path.join("venv", "bin", "python")
    
    try:
        result = subprocess.run(
            [python_cmd, "-c", "from PyQt5.QtWidgets import QApplication; print('PyQt5 OK')"],
            capture_output=True,
            text=True,
            check=True
        )
        print("✅ PyQt5 installation verified")
        return True
    except subprocess.CalledProcessError:
        print("❌ PyQt5 test failed")
        return False

def print_instructions():
    """Print instructions for running the application"""
    print("\n" + "="*60)
    print("🎉 Setup Complete!")
    print("="*60)
    print("\nTo run the application:")
    
    if sys.platform == "win32":
        print("\n  1. Activate virtual environment:")
        print("     venv\\Scripts\\activate")
        print("\n  2. Run the application:")
        print("     python main.py")
        print("\n  3. To deactivate virtual environment:")
        print("     deactivate")
    else:
        print("\n  1. Activate virtual environment:")
        print("     source venv/bin/activate")
        print("\n  2. Run the application:")
        print("     python main.py")
        print("\n  3. To deactivate virtual environment:")
        print("     deactivate")
    
    print("\n" + "="*60)

def main():
    """Main setup function"""
    print("="*60)
    print("📦 Inventory Management System - Setup")
    print("="*60)
    
    # Check Python version
    check_python_version()
    
    # Create virtual environment
    if not create_venv():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Test installation
    if not test_installation():
        print("\n⚠️  Installation completed with warnings.")
        print("    You may need to install PyQt5 manually.")
    
    # Print instructions
    print_instructions()

if __name__ == "__main__":
    main()
