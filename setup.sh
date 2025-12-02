#!/bin/bash
# Setup script for AEGIS-Lattice project

echo "========================================"
echo "AEGIS-Lattice Setup"
echo "Post-Quantum Cryptography Project"
echo "========================================"
echo ""

# Check Python version
echo "[1/4] Checking Python version..."
python3 --version
if [ $? -ne 0 ]; then
    echo "Error: Python 3 is not installed!"
    exit 1
fi
echo "✓ Python 3 found"
echo ""

# Create virtual environment
echo "[2/4] Creating virtual environment..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "Warning: Could not create venv. Installing globally..."
else
    echo "✓ Virtual environment created"
    source venv/bin/activate
    echo "✓ Virtual environment activated"
fi
echo ""

# Install dependencies
echo "[3/4] Installing dependencies..."
pip3 install --upgrade pip
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "Error: Failed to install dependencies!"
    exit 1
fi
echo "✓ All dependencies installed"
echo ""

# Run tests
echo "[4/4] Running basic tests..."
python3 -c "import numpy; import scipy; print('✓ NumPy and SciPy working')"
python3 -m lattice_crypto.core.aegis_math 2>&1 | head -5
echo ""

echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "To activate the environment:"
echo "  source venv/bin/activate"
echo ""
echo "To run tests:"
echo "  pytest lattice_crypto/tests/ -v"
echo ""
echo "To run security analysis:"
echo "  python3 -m lattice_crypto.analysis.security_analysis"
echo ""
echo "To run benchmarks:"
echo "  python3 -m lattice_crypto.benchmarks.performance_benchmarks"
echo ""
echo "To use CLI:"
echo "  python3 -m lattice_crypto.tools.cli_tool --help"
echo ""
echo "To view demo:"
echo "  Open demo_app/index.html in your browser"
echo ""
