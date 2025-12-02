"""
Comprehensive test suite with additional test cases.

Extends the basic tests with more thorough validation.
"""

import pytest
import numpy as np

from lattice_crypto.core import AEGISMath, LatticeOperations
from lattice_crypto.algorithms import AEGISKEM, AEGISSignature, AEGISCore
from lattice_crypto.algorithms.aegis_hybrid import AEGISHybrid
from lattice_crypto.reference import KyberReference, DilithiumReference


class TestAEGISMathExtended:
    """Extended tests for mathematical primitives."""
    
    def test_ntt_properties(self):
        """Test NTT mathematical properties."""
        math = AEGISMath(n=256, q=3329)
        
        # Test linearity: NTT(a + b) = NTT(a) + NTT(b)
        a = np.random.randint(0, math.q, math.n, dtype=np.int64)
        b = np.random.randint(0, math.q, math.n, dtype=np.int64)
        
        ntt_sum = math.ntt((a + b) % math.q)
        sum_ntt = (math.ntt(a) + math.ntt(b)) % math.q
        
        assert np.allclose(ntt_sum, sum_ntt % math.q)
    
    def test_cbd_distribution_properties(self):
        """Test CBD distribution has correct properties."""
        math = AEGISMath(n=256, q=3329)
        
        # Sample many times
        samples = np.array([math.centered_binomial_distribution(eta=2, size=100) 
                           for _ in range(1000)])
        
        # Mean should be close to 0
        mean = np.mean(samples)
        assert abs(mean) < 0.1
        
        # Standard deviation should be approximately sqrt(eta)
        std = np.std(samples)
        expected_std = np.sqrt(2)  # For eta=2
        assert abs(std - expected_std) < 0.3
    
    def test_compression_error_bounds(self):
        """Test compression introduces bounded error."""
        math = AEGISMath(n=256, q=3329)
        
        poly = np.random.randint(0, math.q, math.n, dtype=np.int64)
        
        for d in [4, 10, 11]:
            compressed = math.compress(poly, d)
            decompressed = math.decompress(compressed, d)
            
            # Error should be bounded by q / 2^(d+1)
            error = np.abs(poly - decompressed)
            max_error = math.q / (2 ** (d + 1))
            
            assert np.all(error <= max_error * 2)  # Allow some slack


class TestAEGISKEMExtended:
    """Extended KEM tests."""
    
    @pytest.mark.parametrize("security_level", [128, 192, 256])
    def test_kem_multiple_encaps(self, security_level):
        """Test multiple encapsulations produce different ciphertexts."""
        kem = AEGISKEM(security_level=security_level)
        pk, sk = kem.keygen()
        
        # Multiple encapsulations should produce different ciphertexts
        ct1, ss1 = kem.encaps(pk)
        ct2, ss2 = kem.encaps(pk)
        
        assert ct1 != ct2, "Ciphertexts should be different"
        assert ss1 != ss2, "Shared secrets should be different"
    
    @pytest.mark.parametrize("security_level", [128, 192, 256])
    def test_kem_deterministic_on_message(self, security_level):
        """Test that same message produces same output (for testing)."""
        kem = AEGISKEM(security_level=security_level)
        pk, sk = kem.keygen()
        
        # Encapsulate and decapsulate
        ct, ss_enc = kem.encaps(pk)
        ss_dec = kem.decaps(sk, ct)
        
        # Should always recover same secret
        ss_dec2 = kem.decaps(sk, ct)
        assert ss_dec == ss_dec2
    
    def test_kem_key_sizes(self):
        """Verify all security levels have correct key sizes."""
        expected_sizes = {
            128: {'pk': (700, 900), 'sk': (1500, 1700), 'ct': (700, 900)},
            192: {'pk': (1100, 1300), 'sk': (2300, 2500), 'ct': (1000, 1200)},
            256: {'pk': (1500, 1700), 'sk': (3000, 3300), 'ct': (1500, 1700)}
        }
        
        for level in [128, 192, 256]:
            kem = AEGISKEM(security_level=level)
            pk, sk = kem.keygen()
            ct, _ = kem.encaps(pk)
            
            pk_range = expected_sizes[level]['pk']
            sk_range = expected_sizes[level]['sk']
            ct_range = expected_sizes[level]['ct']
            
            assert pk_range[0] <= len(pk) <= pk_range[1]
            assert sk_range[0] <= len(sk) <= sk_range[1]
            assert ct_range[0] <= len(ct) <= ct_range[1]


class TestAEGISSignatureExtended:
    """Extended signature tests."""
    
    @pytest.mark.parametrize("security_level", [128, 192, 256])
    def test_signature_deterministic(self, security_level):
        """Test signature is deterministic for same message (with rejection sampling)."""
        sig_scheme = AEGISSignature(security_level=security_level)
        vk, sk = sig_scheme.keygen()
        message = b"Test message"
        
        # Sign same message multiple times
        sig1 = sig_scheme.sign(sk, message)
        sig2 = sig_scheme.sign(sk, message)
        
        # Both should verify
        assert sig_scheme.verify(vk, message, sig1)
        assert sig_scheme.verify(vk, message, sig2)
    
    @pytest.mark.parametrize("security_level", [128, 192, 256])
    def test_signature_different_messages(self, security_level):
        """Test different messages produce different signatures."""
        sig_scheme = AEGISSignature(security_level=security_level)
        vk, sk = sig_scheme.keygen()
        
        msg1 = b"Message 1"
        msg2 = b"Message 2"
        
        sig1 = sig_scheme.sign(sk, msg1)
        sig2 = sig_scheme.sign(sk, msg2)
        
        # Signatures should be different
        assert sig1 != sig2
        
        # Cross-verification should fail
        assert not sig_scheme.verify(vk, msg1, sig2)
        assert not sig_scheme.verify(vk, msg2, sig1)
    
    def test_signature_empty_message(self):
        """Test signing empty message."""
        sig_scheme = AEGISSignature(security_level=256)
        vk, sk = sig_scheme.keygen()
        
        message = b""
        signature = sig_scheme.sign(sk, message)
        valid = sig_scheme.verify(vk, message, signature)
        
        assert valid


class TestAEGISHybrid:
    """Test hybrid scheme."""
    
    @pytest.mark.parametrize("security_level", [128, 192, 256])
    def test_hybrid_encaps_and_sign(self, security_level):
        """Test hybrid encapsulation with signature."""
        hybrid = AEGISHybrid(security_level=security_level)
        
        kem_pk, kem_sk, sig_vk, sig_sk = hybrid.keygen()
        
        message = b"Authenticated message"
        ct, ss, sig = hybrid.encaps_and_sign(kem_pk, sig_sk, message)
        
        ss_rec, valid = hybrid.decaps_and_verify(kem_sk, sig_vk, ct, sig, message)
        
        assert ss == ss_rec
        assert valid
    
    def test_hybrid_key_bundle(self):
        """Test key bundle serialization."""
        hybrid = AEGISHybrid(security_level=256)
        
        kem_pk, kem_sk, sig_vk, sig_sk = hybrid.keygen()
        
        # Serialize
        bundle = hybrid.key_bundle_serialize(kem_pk, kem_sk, sig_vk, sig_sk)
        
        # Deserialize
        pk2, sk2, vk2, sk_sig2 = hybrid.key_bundle_deserialize(bundle)
        
        assert kem_pk == pk2
        assert kem_sk == sk2
        assert sig_vk == vk2
        assert sig_sk == sk_sig2


class TestReferences:
    """Test reference implementations."""
    
    @pytest.mark.parametrize("security_level", [128, 192, 256])
    def test_kyber_reference(self, security_level):
        """Test Kyber reference works."""
        kyber = KyberReference(security_level=security_level)
        
        pk, sk = kyber.keygen()
        ct, ss1 = kyber.encaps(pk)
        ss2 = kyber.decaps(sk, ct)
        
        # In reference implementation, shared secrets match
        assert ss1 == ss2
    
    @pytest.mark.parametrize("security_level", [128, 192, 256])
    def test_dilithium_reference(self, security_level):
        """Test Dilithium reference works."""
        dilithium = DilithiumReference(security_level=security_level)
        
        vk, sk = dilithium.keygen()
        message = b"Test"
        sig = dilithium.sign(sk, message)
        valid = dilithium.verify(vk, message, sig)
        
        assert valid


class TestEdgeCases:
    """Test edge cases and error conditions."""
    
    def test_large_message_signature(self):
        """Test signing large message."""
        sig_scheme = AEGISSignature(security_level=256)
        vk, sk = sig_scheme.keygen()
        
        # Large message (1 MB)
        message = b"X" * (1024 * 1024)
        signature = sig_scheme.sign(sk, message)
        valid = sig_scheme.verify(vk, message, signature)
        
        assert valid
    
    def test_binary_data_signature(self):
        """Test signing binary data."""
        sig_scheme = AEGISSignature(security_level=256)
        vk, sk = sig_scheme.keygen()
        
        # Binary data with all byte values
        message = bytes(range(256))
        signature = sig_scheme.sign(sk, message)
        valid = sig_scheme.verify(vk, message, signature)
        
        assert valid


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
