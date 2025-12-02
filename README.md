# AEGIS-Lattice: A Novel Post-Quantum Cryptographic Algorithm

**Doctoral Thesis Project**

## Overview

AEGIS-Lattice is a novel lattice-based cryptographic algorithm designed to provide enhanced post-quantum security through a hybrid Module-LWE/Ring-LWE construction with optimized error distribution and integrated side-channel resistance.

## Key Innovations

1. **Hybrid Module-LWE/Ring-LWE Structure** - Combines efficiency and flexibility
2. **Optimized Error Distribution** - Improved security/performance ratio
3. **Unified KEM+Signature Scheme** - Reduced overhead for dual-purpose systems
4. **Enhanced Key Compression** - 15-20% size reduction vs CRYSTALS-Kyber
5. **Built-in Side-Channel Protection** - Constant-time implementation by design

## Project Structure

```
lattice_crypto/
├── core/                   # Mathematical foundations
│   ├── aegis_math.py      # Polynomial ring operations, NTT
│   └── lattice_operations.py  # LWE, Module-LWE, SIS implementations
├── algorithms/            # AEGIS-Lattice implementation
│   ├── aegis_core.py     # Core algorithm structure
│   ├── aegis_kem.py      # Key Encapsulation Mechanism
│   ├── aegis_signature.py # Digital signature scheme
│   └── aegis_hybrid.py   # Unified KEM+Signature
├── reference/            # Reference implementations (Kyber, Dilithium, NTRU)
├── analysis/             # Security analysis and attack simulations
├── benchmarks/           # Performance and security benchmarking
├── tests/               # Comprehensive test suite
└── tools/               # CLI tools and visualizations

docs/                    # Academic documentation (LaTeX)
demo_app/               # Interactive web demonstration
```

## Requirements

```bash
pip install -r requirements.txt
```

## Usage

### CLI Tool

```bash
# Generate keys
python -m lattice_crypto.tools.cli keygen --algorithm aegis --output keys/

# Encrypt
python -m lattice_crypto.tools.cli encrypt --public-key keys/public.key --input message.txt

# Sign
python -m lattice_crypto.tools.cli sign --private-key keys/private.key --input document.pdf
```

### Python API

```python
from lattice_crypto.algorithms import AEGISKEM, AEGISSignature

# Key Encapsulation
kem = AEGISKEM(security_level=256)
public_key, secret_key = kem.keygen()
ciphertext, shared_secret = kem.encaps(public_key)
recovered_secret = kem.decaps(secret_key, ciphertext)

# Digital Signature
sig = AEGISSignature(security_level=256)
signing_key, verification_key = sig.keygen()
signature = sig.sign(signing_key, message)
valid = sig.verify(verification_key, message, signature)
```

## Running Tests

```bash
pytest lattice_crypto/tests/ -v
```

## Benchmarks

```bash
python -m lattice_crypto.benchmarks.performance_benchmarks
python -m lattice_crypto.benchmarks.security_benchmarks
```

## Security Analysis

See `docs/thesis_main.pdf` for complete formal security analysis and mathematical proofs.

## License

Academic Research License - See LICENSE file

## Author

Doctoral Thesis Project
Computer Systems Engineering with specialization in Cybersecurity

## Citation

```bibtex
@phdthesis{aegislattice2025,
  title={AEGIS-Lattice: A Novel Hybrid Post-Quantum Cryptographic Algorithm},
  author={Carlos Daniel Ochoa Molina},
  year={2025},
  school={Universidad Privada Boliviana}
}
```
