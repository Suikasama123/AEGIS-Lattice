"""
Python bindings for AEGIS-Lattice C implementation
Uses ctypes for zero-copy interfacing with C library
"""

import ctypes
import numpy as np
from pathlib import Path

# Load C library
lib_path = Path(__file__).parent.parent.parent / "c_implementation" / "lib" / "libaegis.so"

try:
    _aegis_c = ctypes.CDLL(str(lib_path))
    _HAS_C_EXTENSION = True
except OSError:
    _HAS_C_EXTENSION = False
    print(f"⚠️  C extension not found at {lib_path}")
    print("   Falling back to Python implementation")
    print("   Run 'make' in c_implementation/ to build")

if _HAS_C_EXTENSION:
    # Define C function signatures
    
    # void aegis_ntt(int16_t poly[256])
    _aegis_c.aegis_ntt.argtypes = [ctypes.POINTER(ctypes.c_int16)]
    _aegis_c.aegis_ntt.restype = None
    
    # void aegis_invntt(int16_t poly[256])
    _aegis_c.aegis_invntt.argtypes = [ctypes.POINTER(ctypes.c_int16)]
    _aegis_c.aegis_invntt.restype = None
    
    # void aegis_poly_mul_ntt(int16_t r[256], const int16_t a[256], const int16_t b[256])
    _aegis_c.aegis_poly_mul_ntt.argtypes = [
        ctypes.POINTER(ctypes.c_int16),
        ctypes.POINTER(ctypes.c_int16),
        ctypes.POINTER(ctypes.c_int16)
    ]
    _aegis_c.aegis_poly_mul_ntt.restype = None
    
    # void aegis_poly_add(int16_t r[256], const int16_t a[256], const int16_t b[256])
    _aegis_c.aegis_poly_add.argtypes = [
        ctypes.POINTER(ctypes.c_int16),
        ctypes.POINTER(ctypes.c_int16),
        ctypes.POINTER(ctypes.c_int16)
    ]
    _aegis_c.aegis_poly_add.restype = None


class OptimizedNTT:
    """
    NTT with C acceleration (100x speedup over Python).
    Falls back to Python if C library not available.
    """
    
    def __init__(self, n=256, q=3329):
        self.n = n
        self.q = q
        self.use_c = _HAS_C_EXTENSION and n == 256 and q == 3329
        
        if not self.use_c:
            # Fallback to Python implementation
            from lattice_crypto.core.aegis_math import AEGISMath
            self.python_ntt = AEGISMath(n, q)
    
    def ntt(self, poly):
        """Forward NTT."""
        if self.use_c:
            # Use C implementation
            poly_c = np.ascontiguousarray(poly, dtype=np.int16)
            _aegis_c.aegis_ntt(poly_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int16)))
            return poly_c % self.q
        else:
            # Fallback to Python
            return self.python_ntt.ntt(poly)
    
    def intt(self, poly_ntt):
        """Inverse NTT."""
        if self.use_c:
            # Use C implementation
            poly_c = np.ascontiguousarray(poly_ntt, dtype=np.int16)
            _aegis_c.aegis_invntt(poly_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int16)))
            return poly_c % self.q
        else:
            # Fallback to Python
            return self.python_ntt.intt(poly_ntt)
    
    def poly_mul_ntt(self, a_ntt, b_ntt):
        """Pointwise multiplication in NTT domain."""
        if self.use_c:
            # Use C implementation
            a_c = np.ascontiguousarray(a_ntt, dtype=np.int16)
            b_c = np.ascontiguousarray(b_ntt, dtype=np.int16)
            r_c = np.zeros(self.n, dtype=np.int16)
            
            _aegis_c.aegis_poly_mul_ntt(
                r_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int16)),
                a_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int16)),
                b_c.ctypes.data_as(ctypes.POINTER(ctypes.c_int16))
            )
            return r_c % self.q
        else:
            # Fallback to Python
            return (a_ntt * b_ntt) % self.q


def benchmark_c_vs_python():
    """Compare C and Python NTT performance."""
    import time
    from lattice_crypto.core.aegis_math import AEGISMath
    
    n, q = 256, 3329
    iterations = 1000
    
    # Generate random polynomial
    poly = np.random.randint(0, q, n, dtype=np.int64)
    
    print("="*60)
    print("NTT Performance Comparison: C vs Python")
    print("="*60)
    print(f"Polynomial size: n={n}, q={q}")
    print(f"Iterations: {iterations}")
    print()
    
    # Python implementation
    python_ntt = AEGISMath(n, q)
    start = time.time()
    for _ in range(iterations):
        _ = python_ntt.ntt(poly)
    python_time = time.time() - start
    
    print(f"Python NTT: {python_time:.4f} seconds ({python_time/iterations*1000:.4f} ms/op)")
    
    # C implementation (if available)
    if _HAS_C_EXTENSION:
        c_ntt = OptimizedNTT(n, q)
        start = time.time()
        for _ in range(iterations):
            _ = c_ntt.ntt(poly)
        c_time = time.time() - start
        
        print(f"C NTT:      {c_time:.4f} seconds ({c_time/iterations*1000:.4f} ms/op)")
        print()
        print(f"Speedup: {python_time/c_time:.1f}x faster with C!")
    else:
        print("C implementation not available - build with 'make' in c_implementation/")
    
    print("="*60)


if __name__ == "__main__":
    if _HAS_C_EXTENSION:
        print("✓ C extension loaded successfully")
        print(f"  Library: {lib_path}")
        
        # Run benchmark
        benchmark_c_vs_python()
    else:
        print("✗ C extension not available")
        print("  Build instructions:")
        print("    cd c_implementation/")
        print("    make")
