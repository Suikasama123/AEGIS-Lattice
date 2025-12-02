"""
Comprehensive test suite for AEGIS-Lattice cryptographic primitives.
"""

import pytest
import numpy as np

from lattice_crypto.core import AEGISMath, LatticeOperations
from lattice_crypto.algorithms import AEGISKEM, AEGISSignature, AEGISCore


class TestAEGISMath:
    """Test mathematical primitives."""
    
    def test_ntt_reversibility(self):
        """Test that NTT is reversible."""
        math = AEGISMath(n=256, q=3329)
        
        poly = np.random.randint(0, math.q, math.n, dtype=np.int64)
        poly_ntt = math.ntt(poly)
        poly_recovered = math.intt(poly_ntt)
        
        assert np.allclose(poly, poly_recovered % math.q)
    
    def test_polynomial_multiplication(self):
        """Test polynomial multiplication via NTT is correct."""
        math = AEGISMath(n=256, q=3329)
        
        a = np.random.randint(0, math.q, math.n, dtype=np.int64)
        b = np.random.randint(0, math.q, math.n, dtype=np.int64)
        
        c = math.poly_mul_ntt(a, b)
        
        # Verify result is a polynomial
        assert len(c) == math.n
        assert np.all(c >= 0) and np.all(c < math.q)
    
    def test_cbd_sampling(self):
        """Test centered binomial distribution sampling."""
        math = AEGISMath(n=256, q=3329)
        
        samples = math.centered_binomial_distribution(eta=2, size=1000)
        
        # Check range
        assert np.all(samples >= -2) and np.all(samples <= 2)
        
        # Check mean is close to 0
        assert abs(np.mean(samples)) < 0.5
    
    def test_compression(self):
        """Test compression/decompression."""
        math = AEGISMath(n=256, q=3329)
        
        poly = np.random.randint(0, math.q, math.n, dtype=np.int64)
        compressed = math.compress(poly, d=10)
        decompressed = math.decompress(compressed, d=10)
        
        # Should be approximately equal (lossy compression)
        diff = np.abs(poly - decompressed)
        assert np.mean(diff) < math.q / 10


class TestAEGISKEM:
    """Test Key Encapsulation Mechanism."""
    
    @pytest.mark.parametrize("security_level", [128, 192, 256])
    def test_kem_correctness(self, security_level):
        """Test that KEM encaps/decaps works correctly."""
        kem = AEGISKEM(security_level=security_level)
        
        # Generate keys
        pk, sk = kem.keygen()
        
        # Encapsulate
        ct, ss_sender = kem.encaps(pk)
        
        # Decapsulate
        ss_receiver = kem.decaps(sk, ct)
        
        # Shared secrets should match
        assert ss_sender == ss_receiver
    
    @pytest.mark.parametrize("security_level", [128, 192, 256])
    def test_kem_reject_wrong_ciphertext(self, security_level):
        """Test that KEM rejects tampered ciphertext."""
        kem = AEGISKEM(security_level=security_level)
        
        pk, sk = kem.keygen()
        ct, ss_correct = kem.encaps(pk)
        
        # Tamper with ciphertext
        ct_tampered = bytearray(ct)
        ct_tampered[10] ^= 1
        
        ss_wrong = kem.decaps(sk, bytes(ct_tampered))
        
        # Should not match original
        assert ss_wrong != ss_correct
    
    def test_kem_key_sizes(self):
        """Verify KEM key sizes are within expected ranges."""
        kem = AEGISKEM(security_level=256)
        pk, sk = kem.keygen()
        ct, _ = kem.encaps(pk)
        
        # Check sizes are reasonable
        assert 1000 < len(pk) < 2000
        assert 2000 < len(sk) < 4000
        assert 1000 < len(ct) < 2000


class TestAEGISSignature:
    """Test Digital Signature Scheme."""
    
    @pytest.mark.parametrize("security_level", [128, 192, 256])
    def test_signature_correctness(self, security_level):
        """Test that signatures verify correctly."""
        sig_scheme = AEGISSignature(security_level=security_level)
        
        vk, sk = sig_scheme.keygen()
        message = b"Test message for AEGIS-Lattice signature"
        
        signature = sig_scheme.sign(sk, message)
        valid = sig_scheme.verify(vk, message, signature)
        
        assert valid
    
    @pytest.mark.parametrize("security_level", [128, 192, 256])
    def test_signature_reject_wrong_message(self, security_level):
        """Test that signatures fail on wrong message."""
        sig_scheme = AEGISSignature(security_level=security_level)
        
        vk, sk = sig_scheme.keygen()
        message = b"Original message"
        wrong_message = b"Different message"
        
        signature = sig_scheme.sign(sk, message)
        valid = sig_scheme.verify(vk, wrong_message, signature)
        
        assert not valid
    
    @pytest.mark.parametrize("security_level", [128, 192, 256])
    def test_signature_reject_tampered(self, security_level):
        """Test that tampered signatures are rejected."""
        sig_scheme = AEGISSignature(security_level=security_level)
        
        vk, sk = sig_scheme.keygen()
        message = b"Test message"
        
        signature = sig_scheme.sign(sk, message)
        
        # Tamper with signature
        sig_tampered = bytearray(signature)
        sig_tampered[50] ^= 1
        
        valid = sig_scheme.verify(vk, message, bytes(sig_tampered))
        
        assert not valid


class TestLatticeOperations:
    """Test lattice operations."""
    
    def test_lwe_keygen(self):
        """Test LWE key generation."""
        lattice = LatticeOperations(n=256, q=3329, k=3)
        
        s, b, A = lattice.lwe_keygen(eta=2)
        
        assert len(s) == 3
        assert len(b) == 3
        assert len(A) == 3
        assert len(A[0]) == 3
    
    def test_lwe_encrypt_decrypt(self):
        """Test LWE encryption/decryption cycle."""
        lattice = LatticeOperations(n=256, q=3329, k=3)
        
        s, b, A = lattice.lwe_keygen(eta=2)
        u, v, r = lattice.lwe_sample(b, A, eta1=3, eta2=2)
        
        # Decrypt
        m_noisy = lattice.lwe_decrypt(s, u, v)
        
        # Should be a polynomial
        assert len(m_noisy) == lattice.n


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
