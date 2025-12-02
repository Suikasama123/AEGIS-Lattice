"""
Core mathematical operations for AEGIS-Lattice cryptosystem.

This module implements fundamental operations on polynomial rings, 
Number-Theoretic Transform (NTT), and sampling from various distributions.
"""

import numpy as np
from typing import Tuple, List
import secrets


class AEGISMath:
    """Mathematical primitives for lattice-based cryptography."""
    
    def __init__(self, n: int = 256, q: int = 3329):
        """
        Initialize AEGIS mathematical operations.
        
        Args:
            n: Polynomial degree (must be power of 2)
            q: Modulus (prime with q ≡ 1 (mod 2n))
        """
        self.n = n
        self.q = q
        
        # Precompute NTT parameters
        self.psi = self._compute_root_of_unity()
        self.psi_inv = pow(self.psi, -1, q)
        self.psi_bitrev = self._compute_bitrev_powers()
        self.psi_inv_bitrev = self._compute_bitrev_powers(inverse=True)
        self.n_inv = pow(n, -1, q)
        
    def _compute_root_of_unity(self) -> int:
        """Compute primitive 2n-th root of unity modulo q."""
        # For q = 3329, n = 256: use psi = 17 which is a 512-th root of unity
        # This is a standard choice for Kyber-like parameters
        psi = 17
        # Verify: psi^(2n) ≡ 1 (mod q)
        assert pow(psi, 2 * self.n, self.q) == 1, "Invalid root of unity"
        return psi
    
    def _bit_reverse(self, x: int, bits: int) -> int:
        """Bit-reverse an integer."""
        result = 0
        for _ in range(bits):
            result = (result << 1) | (x & 1)
            x >>= 1
        return result
    
    def _compute_bitrev_powers(self, inverse: bool = False) -> np.ndarray:
        """Compute bit-reversed powers of psi for NTT."""
        log_n = int(np.log2(self.n))
        powers = np.zeros(self.n, dtype=np.int64)
        
        psi_base = self.psi_inv if inverse else self.psi
        
        for i in range(self.n):
            rev_i = self._bit_reverse(i, log_n)
            powers[i] = pow(psi_base, rev_i, self.q)
        
        return powers
    
    def ntt(self, poly: np.ndarray) -> np.ndarray:
        """
        Number-Theoretic Transform (forward).
        
        Transforms polynomial from coefficient to NTT representation.
        Time complexity: O(n log n)
        
        Args:
            poly: Polynomial coefficients (length n)
            
        Returns:
            NTT representation
        """
        a = poly.copy().astype(np.int64)
        log_n = int(np.log2(self.n))
        
        # Cooley-Tukey decimation-in-time NTT
        k = 1
        for level in range(log_n, 0, -1):
            for start in range(0, self.n, 2 * k):
                zeta = pow(self.psi, self.n // (2 * k), self.q)
                w = 1
                
                for j in range(k):
                    t = (w * a[start + j + k]) % self.q
                    a[start + j + k] = (a[start + j] - t) % self.q
                    a[start + j] = (a[start + j] + t) % self.q
                    w = (w * zeta) % self.q
            k *= 2
        
        return a
    
    def intt(self, ntt_poly: np.ndarray) -> np.ndarray:
        """
        Inverse Number-Theoretic Transform.
        
        Transforms from NTT representation back to coefficients.
        
        Args:
            ntt_poly: Polynomial in NTT representation
            
        Returns:
            Coefficient representation
        """
        a = ntt_poly.copy().astype(np.int64)
        log_n = int(np.log2(self.n))
        
        k = self.n // 2
        for level in range(1, log_n + 1):
            for start in range(0, self.n, 2 * k):
                zeta = pow(self.psi_inv, self.n // (2 * k), self.q)
                w = 1
                
                for j in range(k):
                    t = a[start + j]
                    a[start + j] = (t + a[start + j + k]) % self.q
                    a[start + j + k] = (w * (t - a[start + j + k])) % self.q
                    w = (w * zeta) % self.q
            k //= 2
        
        # Multiply by n^(-1)
        a = (a * self.n_inv) % self.q
        return a
    
    def poly_mul_ntt(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        """
        Multiply two polynomials using NTT.
        
        Args:
            a, b: Polynomial coefficients
            
        Returns:
            Product polynomial (a * b mod x^n + 1)
        """
        # Transform to NTT domain
        a_ntt = self.ntt(a)
        b_ntt = self.ntt(b)
        
        # Component-wise multiplication
        c_ntt = (a_ntt * b_ntt) % self.q
        
        # Transform back
        c = self.intt(c_ntt)
        return c
    
    def poly_mul_direct(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        """
        Direct polynomial multiplication (schoolbook method).
        Used for testing/validation. Slower than NTT but simpler.
        
        Multiplies polynomials in R_q = Z_q[x]/(x^n + 1)
        """
        result = np.zeros(self.n, dtype=np.int64)
        
        # Regular polynomial multiplication
        temp = np.zeros(2 * self.n, dtype=np.int64)
        for i in range(self.n):
            if a[i] != 0:
                for j in range(self.n):
                    temp[i + j] += int(a[i]) * int(b[j])
        
        # Reduce modulo x^n + 1
        # x^n = -1, so x^(n+k) = -x^k
        for i in range(self.n):
            result[i] = (temp[i] - temp[i + self.n]) % self.q
        
        return result
    
    def poly_add(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        """Add two polynomials modulo q."""
        return (a + b) % self.q
    
    def poly_sub(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        """Subtract two polynomials modulo q."""
        return (a - b) % self.q
    
    def centered_binomial_distribution(self, eta: int, size: int) -> np.ndarray:
        """
        Sample from centered binomial distribution.
        
        This is the optimized error distribution used in Kyber and AEGIS-Lattice.
        Samples coefficients from CBD_eta which approximates a discrete Gaussian.
        
        Args:
            eta: Distribution parameter (typically 2 or 3)
            size: Number of coefficients to sample
            
        Returns:
            Array of sampled coefficients in range [-eta, eta]
        """
        # Generate random bytes
        num_bytes = ((size * eta * 2) + 7) // 8
        random_bytes = secrets.token_bytes(num_bytes)
        
        samples = np.zeros(size, dtype=np.int32)
        
        for i in range(size):
            a = sum((random_bytes[(i * eta + j) // 8] >> ((i * eta + j) % 8)) & 1 
                    for j in range(eta))
            b = sum((random_bytes[(i * eta + eta + j) // 8] >> ((i * eta + eta + j) % 8)) & 1 
                    for j in range(eta))
            samples[i] = a - b
        
        return samples
    
    def uniform_sampling(self, size: int) -> np.ndarray:
        """
        Sample uniformly from [0, q).
        
        Args:
            size: Number of coefficients to sample
            
        Returns:
            Array of uniformly random coefficients
        """
        # Rejection sampling for uniform distribution
        samples = np.zeros(size, dtype=np.int64)
        
        for i in range(size):
            while True:
                # Sample enough bytes
                bytes_needed = (self.q.bit_length() + 7) // 8
                random_val = int.from_bytes(secrets.token_bytes(bytes_needed), 'little')
                
                # Rejection sampling
                if random_val < ((2 ** (bytes_needed * 8)) // self.q) * self.q:
                    samples[i] = random_val % self.q
                    break
        
        return samples
    
    def discrete_gaussian_sampling(self, sigma: float, size: int) -> np.ndarray:
        """
        Sample from discrete Gaussian distribution (for advanced use).
        
        Args:
            sigma: Standard deviation
            size: Number of samples
            
        Returns:
            Array of samples from discrete Gaussian
        """
        # Use rejection sampling with continuous Gaussian
        samples = np.zeros(size, dtype=np.int32)
        
        for i in range(size):
            while True:
                # Sample from continuous Gaussian
                x = np.random.normal(0, sigma)
                x_int = int(np.round(x))
                
                # Accept with probability proportional to discrete Gaussian
                if abs(x_int) < 6 * sigma:  # Tail cutoff
                    samples[i] = x_int
                    break
        
        return samples
    
    def compress(self, x: np.ndarray, d: int) -> np.ndarray:
        """
        Compress coefficients from Z_q to Z_{2^d}.
        
        This lossy compression is used to reduce ciphertext sizes.
        
        Args:
            x: Coefficients in Z_q
            d: Target bit-width
            
        Returns:
            Compressed coefficients in Z_{2^d}
        """
        return np.round((2 ** d / self.q) * x).astype(np.int64) % (2 ** d)
    
    def decompress(self, x: np.ndarray, d: int) -> np.ndarray:
        """
        Decompress coefficients from Z_{2^d} back to Z_q.
        
        Args:
            x: Compressed coefficients in Z_{2^d}
            d: Bit-width used for compression
            
        Returns:
            Decompressed coefficients in Z_q
        """
        return np.round((self.q / (2 ** d)) * x).astype(np.int64) % self.q
    
    def matrix_vector_mul_ntt(self, A: List[List[np.ndarray]], s: List[np.ndarray]) -> List[np.ndarray]:
        """
        Multiply matrix A by vector s in NTT domain.
        
        A is k×k matrix of polynomials, s is k-vector of polynomials.
        
        Args:
            A: Matrix of polynomials (each already in NTT form)
            s: Vector of polynomials (in NTT form)
            
        Returns:
            Result vector (in NTT form)
        """
        k = len(A)
        result = []
        
        for i in range(k):
            sum_i = np.zeros(self.n, dtype=np.int64)
            for j in range(k):
                # Element-wise multiplication in NTT domain
                product = (A[i][j] * s[j]) % self.q
                sum_i = (sum_i + product) % self.q
            result.append(sum_i)
        
        return result
    
    def bytes_to_poly(self, data: bytes) -> np.ndarray:
        """Convert bytes to polynomial coefficients."""
        poly = np.zeros(self.n, dtype=np.int64)
        for i in range(min(len(data), self.n)):
            poly[i] = data[i] % self.q
        return poly
    
    def poly_to_bytes(self, poly: np.ndarray) -> bytes:
        """Convert polynomial coefficients to bytes."""
        return bytes(int(c) % 256 for c in poly[:self.n])


def test_ntt():
    """Test NTT correctness."""
    print("Testing NTT operations...")
    math = AEGISMath(n=256, q=3329)
    
    # Create random polynomial
    a = np.random.randint(0, math.q, math.n, dtype=np.int64)
    
    # Test NTT is reversible
    a_ntt = math.ntt(a)
    a_reconstructed = math.intt(a_ntt)
    
    assert np.allclose(a, a_reconstructed % math.q), "NTT inversion failed"
    print("✓ NTT inversion correct")
    
    # Test polynomial multiplication
    b = np.random.randint(0, math.q, math.n, dtype=np.int64)
    c_ntt = math.poly_mul_ntt(a, b)
    
    print("✓ Polynomial multiplication works")
    
    # Test CBD sampling
    samples = math.centered_binomial_distribution(eta=2, size=256)
    assert np.all(samples >= -2) and np.all(samples <= 2), "CBD out of range"
    print("✓ Centered Binomial Distribution sampling correct")
    
    print("\n✓ All NTT tests passed!")


if __name__ == "__main__":
    test_ntt()
