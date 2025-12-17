# Installation Guide

## Prerequisites

Before installing the Inventory Management System, ensure you have:

- **Python 3.8 or higher** installed on your system
- **pip** (Python package installer)
- **Git** (for cloning the repository)

## Installation Methods

### Method 1: Automated Setup (Recommended)

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/inventory_management.git
cd inventory_management
```

2. **Run the setup script**
```bash
# Windows
python setup.py

# Linux/Mac
python3 setup.py
```

3. **Activate virtual environment and run**
```bash
# Windows
venv\Scripts\activate
python main.py

# Linux/Mac
source venv/bin/activate
python main.py
```

### Method 2: Manual Setup

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/inventory_management.git
cd inventory_management
```

2. **Create virtual environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python main.py
```

## Verifying Installation

After installation, verify that everything works:

```python
# Test PyQt5 installation
python -c "from PyQt5.QtWidgets import QApplication; print('✅ PyQt5 installed successfully')"

# Check Python version
python --version
```

## Troubleshooting

### Issue: PyQt5 installation fails

**Solution:**
```bash
# Try installing PyQt5 separately
pip install PyQt5==5.15.9

# If still fails, try with pip upgrade
pip install --upgrade pip
pip install PyQt5
```

### Issue: "No module named 'PyQt5'"

**Solution:**
Make sure your virtual environment is activated:
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### Issue: Permission denied on Linux/Mac

**Solution:**
```bash
# Give execute permission to setup script
chmod +x setup.py

# Or use sudo for system-wide installation (not recommended)
sudo pip install -r requirements.txt
```

### Issue: Database file not found

**Solution:**
The database file (`inventory.db`) is created automatically on first run. Make sure:
- You have write permissions in the application directory
- The application is running from the correct directory

### Issue: Application won't start on Linux

**Solution:**
Install required system dependencies:
```bash
# Ubuntu/Debian
sudo apt-get install python3-pyqt5 python3-pyqt5.qtwidgets

# Fedora
sudo dnf install python3-qt5

# Arch Linux
sudo pacman -S python-pyqt5
```

## Platform-Specific Notes

### Windows
- Ensure Windows Defender or antivirus isn't blocking Python
- Run PowerShell or CMD as Administrator if permissions issues occur
- Use `py` instead of `python` if you have multiple Python versions

### macOS
- You may need to install Xcode Command Line Tools:
  ```bash
  xcode-select --install
  ```
- If PyQt5 installation fails, try using Homebrew:
  ```bash
  brew install pyqt5
  ```

### Linux
- Some distributions require additional Qt5 packages
- Make sure Python3 development headers are installed:
  ```bash
  sudo apt-get install python3-dev  # Ubuntu/Debian
  ```

## Uninstallation

To completely remove the application:

1. **Deactivate virtual environment** (if active)
```bash
deactivate
```

2. **Remove project directory**
```bash
# Windows
rmdir /s /q inventory_management

# Linux/Mac
rm -rf inventory_management
```

3. **Remove database** (optional)
The database is stored in the project directory and will be removed with step 2.

## Next Steps

After successful installation:
1. Read the [README.md](README.md) for feature overview
2. Check [USAGE.md](USAGE.md) for detailed usage instructions
3. Review [CONTRIBUTING.md](CONTRIBUTING.md) if you want to contribute

## Getting Help

If you encounter issues not covered here:
- Check [existing issues](https://github.com/yourusername/inventory_management/issues)
- Create a [new issue](https://github.com/yourusername/inventory_management/issues/new)
- Contact support at your.email@example.com
