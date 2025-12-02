"""
AEGIS-Lattice: A Novel Post-Quantum Cryptographic Algorithm

This package implements a new lattice-based cryptographic scheme designed
for enhanced post-quantum security.
"""

__version__ = "1.0.0"
__author__ = "Doctoral Research Project"

from lattice_crypto.algorithms.aegis_kem import AEGISKEM
from lattice_crypto.algorithms.aegis_signature import AEGISSignature

__all__ = ['AEGISKEM', 'AEGISSignature']
