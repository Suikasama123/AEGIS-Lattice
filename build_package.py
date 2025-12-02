#!/usr/bin/env python3
"""
Script de empaquetamiento y deployment de AEGIS-Lattice
Prepara el proyecto para distribución en PyPI
"""

import os
import sys
import subprocess
from pathlib import Path

def create_setup_py():
    """Crear setup.py para PyPI."""
    setup_content = '''#!/usr/bin/env python3
"""
AEGIS-Lattice: Post-Quantum Cryptography Framework
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="aegis-lattice",
    version="1.0.0",
    author="[Your Name]",
    author_email="[your.email@example.com]",
    description="Post-Quantum Cryptography Framework based on Lattices",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/[username]/aegis-lattice",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Security :: Cryptography",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "aegis=lattice_crypto.tools.cli_tool:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
'''
    
    with open("setup.py", "w") as f:
        f.write(setup_content)
    
    print("✓ Created setup.py")

def create_manifest():
    """Crear MANIFEST.in para incluir archivos adicionales."""
    manifest_content = '''include README.md
include README_ES.md
include LICENSE
include requirements.txt
recursive-include lattice_crypto *.py
recursive-include docs *.md *.tex
recursive-include ejemplos *.py
recursive-include demo_app *.html
'''
    
    with open("MANIFEST.in", "w") as f:
        f.write(manifest_content)
    
    print("✓ Created MANIFEST.in")

def create_license():
    """Crear archivo LICENSE (MIT)."""
    license_content = '''MIT License

Copyright (c) 2025 [Your Name]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
'''
    
    with open("LICENSE", "w") as f:
        f.write(license_content)
    
    print("✓ Created LICENSE")

def create_pyproject_toml():
    """Crear pyproject.toml (PEP 518)."""
    pyproject_content = '''[build-system]
requires = ["setuptools>=45", "wheel", "setuptools_scm[toml]>=6.2"]
build-backend = "setuptools.build_meta"

[project]
name = "aegis-lattice"
version = "1.0.0"
description = "Post-Quantum Cryptography Framework based on Lattices"
readme = "README.md"
license = {file = "LICENSE"}
authors = [
    {name = "[Your Name]", email = "[your.email@example.com]"}
]
keywords = ["cryptography", "post-quantum", "lattice", "pqc", "kem", "signature"]
classifiers = [
    "Development Status :: 4 - Beta",
    "Intended Audience :: Developers",
    "Topic :: Security :: Cryptography",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3.10",
]
requires-python = ">=3.10"
dependencies = [
    "numpy>=1.24",
    "scipy>=1.10",
    "sympy>=1.12",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "pytest-cov>=4.0",
    "hypothesis>=6.0",
]
viz = [
    "matplotlib>=3.5",
    "seaborn>=0.12",
    "plotly>=5.0",
]
all = [
    "aegis-lattice[dev,viz]",
]

[project.urls]
Homepage = "https://github.com/[username]/aegis-lattice"
Documentation = "https://aegis-lattice.readthedocs.io"
Repository = "https://github.com/[username]/aegis-lattice"
Changelog = "https://github.com/[username]/aegis-lattice/releases"

[project.scripts]
aegis = "lattice_crypto.tools.cli_tool:main"

[tool.pytest.ini_options]
testpaths = ["lattice_crypto/tests"]
python_files = "test_*.py"
python_functions = "test_*"
addopts = "-v --tb=short"

[tool.coverage.run]
source = ["lattice_crypto"]
omit = ["*/tests/*", "*/examples/*"]

[tool.coverage.report]
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "raise AssertionError",
    "raise NotImplementedError",
    "if __name__ == .__main__.:",
]
'''
    
    with open("pyproject.toml", "w") as f:
        f.write(pyproject_content)
    
    print("✓ Created pyproject.toml")

def build_package():
    """Construir paquete de distribución."""
    print("\n" + "="*60)
    print("Building distribution packages...")
    print("="*60)
    
    # Limpiar builds anteriores
    subprocess.run(["rm", "-rf", "build", "dist", "*.egg-info"], shell=True)
    
    # Build
    try:
        subprocess.run([sys.executable, "-m", "build"], check=True)
        print("✓ Build successful")
        print("  Packages created in dist/")
        
        # Listar archivos creados
        dist_files = list(Path("dist").glob("*"))
        for f in dist_files:
            print(f"    - {f.name}")
    
    except subprocess.CalledProcessError as e:
        print(f"✗ Build failed: {e}")
        return False
    
    return True

def install_locally():
    """Instalar paquete localmente para pruebas."""
    print("\n" + "="*60)
    print("Installing package locally...")
    print("="*60)
    
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-e", "."], check=True)
        print("✓ Package installed in editable mode")
        print("  You can now use: aegis --help")
    except subprocess.CalledProcessError as e:
        print(f"✗ Installation failed: {e}")
        return False
    
    return True

def run_tests():
    """Ejecutar tests para verificar paquete."""
    print("\n" + "="*60)
    print("Running tests...")
    print("="*60)
    
    try:
        subprocess.run([sys.executable, "-m", "pytest", "lattice_crypto/tests/", "-v"], check=True)
        print("✓ All tests passed")
    except subprocess.CalledProcessError as e:
        print(f"✗ Tests failed: {e}")
        return False
    
    return True

def main():
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "  AEGIS-Lattice - Package Builder".center(58) + "║")
    print("║" + "  PyPI Distribution Preparation".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "═" * 58 + "╝")
    print("\n")
    
    # Paso 1: Crear archivos de configuración
    print("[1/6] Creating package configuration files...")
    create_setup_py()
    create_manifest()
    create_license()
    create_pyproject_toml()
    print()
    
    # Paso 2: Verificar estructura
    print("[2/6] Verifying project structure...")
    required_dirs = ["lattice_crypto", "docs", "ejemplos"]
    all_exist = all(Path(d).exists() for d in required_dirs)
    
    if all_exist:
        print("✓ All required directories present")
    else:
        print("✗ Missing required directories")
        return
    print()
    
    # Paso 3: Build package
    print("[3/6] Building distribution package...")
    if not build_package():
        print("Build failed. Stopping.")
        return
    print()
    
    # Paso 4: Install locally
    print("[4/6] Installing package locally (editable mode)...")
    if not install_locally():
        print("Installation failed. Stopping.")
        return
    print()
    
    # Paso 5: Run tests
   print("[5/6] Running test suite...")
    if not run_tests():
        print("⚠️  Tests failed, but package is built")
    print()
    
    # Paso 6: Summary
    print("[6/6] Deployment Summary")
    print("="*60)
    print("✓ Package built successfully")
    print("✓ Available in dist/:")
    for f in Path("dist").glob("*"):
        print(f"    • {f.name}")
    print()
    print("Next steps:")
    print("  1. Test locally: aegis --help")
    print("  2. Upload to TestPyPI: twine upload --repository testpypi dist/*")
    print("  3. Install from TestPyPI: pip install -i https://test.pypi.org/simple/ aegis-lattice")
    print("  4. Upload to PyPI: twine upload dist/*")
    print("="*60)
    print()

if __name__ == "__main__":
    main()
