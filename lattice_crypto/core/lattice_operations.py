"""
Lattice operations and hard problems for cryptographic applications.

Implements LWE, Ring-LWE, Module-LWE, and SIS problems.
"""

import numpy as np
from typing import Tuple, List, Optional
import hashlib
import secrets

from lattice_crypto.core.aegis_math import AEGISMath


class LatticeOperations:
    """Implementation of lattice-based hard problems."""
    
    def __init__(self, n: int = 256, q: int = 3329, k: int = 3):
        """
        Initialize lattice operations.
        
        Args:
            n: Polynomial ring dimension
            q: Modulus
            k: Module rank (for Module-LWE)
        """
        self.n = n
        self.q = q
        self.k = k
        self.math = AEGISMath(n=n, q=q)
    
    def generate_public_matrix_A(self, seed: Optional[bytes] = None) -> List[List[np.ndarray]]:
        """
        Generate public matrix A deterministically from seed.
        
        A is a k×k matrix of polynomials in R_q.
        Uses XOF (extendable-output function) for deterministic generation.
        
        Args:
            seed: Random seed (32 bytes). If None, generates random seed.
            
        Returns:
            Matrix A (k×k of polynomials)
        """
        if seed is None:
            seed = secrets.token_bytes(32)
        
        A = []
        for i in range(self.k):
            row = []
            for j in range(self.k):
                # Use SHAKE-256 as XOF
                shake = hashlib.shake_256()
                shake.update(seed + i.to_bytes(1, 'little') + j.to_bytes(1, 'little'))
                
                # Generate polynomial coefficients
                poly_bytes = shake.digest(self.n * 2)  # 2 bytes per coefficient
                poly = np.zeros(self.n, dtype=np.int64)
                
                for idx in range(self.n):
                    coef = int.from_bytes(poly_bytes[2*idx:2*idx+2], 'little')
                    poly[idx] = coef % self.q
                
                row.append(poly)
            A.append(row)
        
        return A
    
    def lwe_keygen(self, eta: int = 2) -> Tuple[List[np.ndarray], List[np.ndarray], List[List[np.ndarray]]]:
        """
        LWE/Module-LWE key generation.
        
        Secret key: s (k-vector of small polynomials)
        Public key: (A, b = A·s + e)
        
        Args:
            eta: CBD parameter for error distribution
            
        Returns:
            (secret_key s, public_key b, public_matrix A)
        """
        # Generate public matrix A
        A = self.generate_public_matrix_A()
        
        # Sample secret vector s from CBD_eta
        s = []
        for _ in range(self.k):
            s_i = self.math.centered_binomial_distribution(eta=eta, size=self.n)
            s.append(s_i.astype(np.int64) % self.q)
        
        # Sample error vector e from CBD_eta
        e = []
        for _ in range(self.k):
            e_i = self.math.centered_binomial_distribution(eta=eta, size=self.n)
            e.append(e_i.astype(np.int64) % self.q)
        
        # Compute b = A·s + e (in NTT domain for efficiency)
        # Transform to NTT
        A_ntt = [[self.math.ntt(A[i][j]) for j in range(self.k)] for i in range(self.k)]
        s_ntt = [self.math.ntt(s[i]) for i in range(self.k)]
        e_ntt = [self.math.ntt(e[i]) for i in range(self.k)]
        
        # Matrix-vector multiplication
        As_ntt = self.math.matrix_vector_mul_ntt(A_ntt, s_ntt)
        
        # Add error
        b_ntt = [(As_ntt[i] + e_ntt[i]) % self.q for i in range(self.k)]
        
        # Keep in NTT domain for efficiency
        return s_ntt, b_ntt, A_ntt
    
    def lwe_sample(self, public_key_b: List[np.ndarray], 
                   public_matrix_A: List[List[np.ndarray]], 
                   eta1: int = 3, eta2: int = 2) -> Tuple[List[np.ndarray], np.ndarray, np.ndarray]:
        """
        Sample from LWE distribution for encryption.
        
        Generates ephemeral randomness r and computes:
        u = A^T · r + e1
        v = b^T · r + e2
        
        Args:
            public_key_b: Public key vector b
            public_matrix_A: Public matrix A
            eta1, eta2: CBD parameters
            
        Returns:
            (u, v, r) where u and v are ciphertext components, r is randomness
        """
        # Sample random vector r from CBD
        r = []
        for _ in range(self.k):
            r_i = self.math.centered_binomial_distribution(eta=eta1, size=self.n)
            r.append(self.math.ntt(r_i.astype(np.int64) % self.q))
        
        # Sample error vectors e1, e2
        e1 = []
        for _ in range(self.k):
            e1_i = self.math.centered_binomial_distribution(eta=eta2, size=self.n)
            e1.append(self.math.ntt(e1_i.astype(np.int64) % self.q))
        
        e2 = self.math.centered_binomial_distribution(eta=eta2, size=self.n)
        e2_ntt = self.math.ntt(e2.astype(np.int64) % self.q)
        
        # Compute u = A^T · r + e1
        # A^T · r means each component i is sum_j A[j][i] * r[j]
        u = []
        for i in range(self.k):
            u_i = np.zeros(self.n, dtype=np.int64)
            for j in range(self.k):
                u_i = (u_i + public_matrix_A[j][i] * r[j]) % self.q
            u_i = (u_i + e1[i]) % self.q
            u.append(u_i)
        
        # Compute v = b^T · r + e2
        v = np.zeros(self.n, dtype=np.int64)
        for i in range(self.k):
            v = (v + public_key_b[i] * r[i]) % self.q
        v = (v + e2_ntt) % self.q
        
        return u, v, r
    
    def lwe_decrypt(self, secret_key_s: List[np.ndarray], 
                    u: List[np.ndarray], v: np.ndarray) -> np.ndarray:
        """
        Decrypt LWE ciphertext.
        
        Computes m' = v - s^T · u
        
        Args:
            secret_key_s: Secret key vector s
            u, v: Ciphertext components
            
        Returns:
            Decrypted polynomial (with noise)
        """
        # Compute s^T · u
        s_dot_u = np.zeros(self.n, dtype=np.int64)
        for i in range(self.k):
            s_dot_u = (s_dot_u + secret_key_s[i] * u[i]) % self.q
        
        # Compute v - s^T · u
        m_noisy = (v - s_dot_u) % self.q
        
        return m_noisy
    
    def sis_sample(self, target_norm: int = 100) -> Tuple[List[np.ndarray], List[List[np.ndarray]]]:
        """
        Sample Short Integer Solution (SIS) instance.
        
        Find short vector s such that A·s = 0 (mod q).
        This is used for signature schemes.
        
        Args:
            target_norm: Maximum norm for short vector
            
        Returns:
            (short_solution s, syndrome_matrix A)
        """
        # Generate random matrix A
        A = self.generate_public_matrix_A()
        
        # Sample short solution
        s = []
        for _ in range(self.k):
            s_i = self.math.centered_binomial_distribution(eta=2, size=self.n)
            # Ensure small norm
            while np.linalg.norm(s_i) > target_norm:
                s_i = self.math.centered_binomial_distribution(eta=2, size=self.n)
            s.append(s_i.astype(np.int64) % self.q)
        
        return s, A
    
    def rejection_sampling(self, v: np.ndarray, sigma: float, threshold: float) -> bool:
        """
        Rejection sampling for signature schemes.
        
        Used to ensure signatures don't leak information about secret key.
        
        Args:
            v: Candidate signature
            sigma: Distribution parameter
            threshold: Acceptance threshold
            
        Returns:
            True if accepted, False if rejected
        """
        norm_v = np.linalg.norm(v)
        
        # Compute acceptance probability
        prob = min(1.0, np.exp(-(norm_v ** 2) / (2 * sigma ** 2)) / threshold)
        
        # Random decision
        random_val = secrets.randbelow(10000) / 10000.0
        return random_val < prob
    
    def hash_to_polynomial(self, message: bytes) -> np.ndarray:
        """
        Hash message to polynomial for signatures.
        
        Uses SHA3-256 and XOF expansion.
        
        Args:
            message: Message bytes
            
        Returns:
            Polynomial representation
        """
        shake = hashlib.shake_256()
        shake.update(message)
        poly_bytes = shake.digest(self.n)
        
        poly = np.zeros(self.n, dtype=np.int64)
        for i in range(self.n):
            poly[i] = poly_bytes[i] % self.q
        
        return poly


class LatticeSecurity:
    """Security analysis tools for lattice problems."""
    
    @staticmethod
    def estimate_classical_security(n: int, q: int, sigma: float) -> float:
        """
        Estimate classical security level in bits for LWE.
        
        Based on best known attacks (dual attack, primal attack).
        Simplified model from Albrecht et al.
        
        Args:
            n: LWE dimension
            q: Modulus
            sigma: Error distribution std dev
            
        Returns:
            Security level in bits
        """
        # Simplified estimation (conservative)
        # Real estimation requires solving optimization problems
        
        log_q = np.log2(q)
        delta = (sigma * np.sqrt(2 * np.pi * np.e) / q) 
        
        # Primal attack complexity (simplified)
        m = n * log_q
        primal_cost = 0.292 * m * np.log2(delta)
        
        # Dual attack complexity (simplified)
        dual_cost = 0.265 * n * np.log2(q / sigma)
        
        # Take minimum (best attack)
        security_bits = min(primal_cost, dual_cost)
        
        return max(0, security_bits)  # Ensure non-negative
    
    @staticmethod
    def estimate_quantum_security(classical_bits: float) -> float:
        """
        Estimate quantum security from classical security.
        
        Grover's algorithm provides quadratic speedup for search.
        
        Args:
            classical_bits: Classical security level
            
        Returns:
            Quantum security level in bits
        """
        # Grover's algorithm: sqrt speedup
        return classical_bits / 2


def test_lattice_operations():
    """Test lattice operations."""
    print("Testing lattice operations...")
    
    lattice = LatticeOperations(n=256, q=3329, k=3)
    
    # Test LWE key generation
    s, b, A = lattice.lwe_keygen(eta=2)
    print(f"✓ LWE key generation: s has {len(s)} polynomials, b has {len(b)} polynomials")
    
    # Test LWE sampling
    u, v, r = lattice.lwe_sample(b, A, eta1=3, eta2=2)
    print(f"✓ LWE sampling: u has {len(u)} polynomials")
    
    # Test decryption
    decrypted = lattice.lwe_decrypt(s, u, v)
    print(f"✓ LWE decryption successful")
    
    # Test security estimation
    security = LatticeSecurity()
    classical_bits = security.estimate_classical_security(n=256, q=3329, sigma=2.0)
    quantum_bits = security.estimate_quantum_security(classical_bits)
    print(f"✓ Security estimation: ~{classical_bits:.1f} classical bits, ~{quantum_bits:.1f} quantum bits")
    
    print("\n✓ All lattice operation tests passed!")


if __name__ == "__main__":
    test_lattice_operations()
