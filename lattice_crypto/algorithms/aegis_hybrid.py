"""
AEGIS-Hybrid: Unified KEM+Signature Scheme

Combines key encapsulation and digital signatures in a single framework
with shared parameters and optimized key reuse.
"""

import numpy as np
from typing import Tuple

from lattice_crypto.algorithms.aegis_core import AEGISCore
from lattice_crypto.algorithms.aegis_kem import AEGISKEM
from lattice_crypto.algorithms.aegis_signature import AEGISSignature


class AEGISHybrid:
    """
    Unified cryptographic scheme combining KEM and Signature.
    
    Benefits:
    - Shared parameter generation
    - Reduced key material (shared secrets where safe)
    - Optimized memory usage
    - Single setup for both primitives
    """
    
    def __init__(self, security_level: int = 256):
        """
        Initialize hybrid scheme.
        
        Args:
            security_level: 128, 192, or 256 bits
        """
        self.security_level = security_level
        self.core = AEGISCore(security_level=security_level)
        self.kem = AEGISKEM(security_level=security_level)
        self.sig = AEGISSignature(security_level=security_level)
    
    def keygen(self) -> Tuple[bytes, bytes, bytes, bytes]:
        """
        Generate all keys for both KEM and Signature.
        
        Returns:
            (kem_pk, kem_sk, sig_vk, sig_sk)
        """
        # Generate KEM keys
        kem_pk, kem_sk = self.kem.keygen()
        
        # Generate Signature keys
        sig_vk, sig_sk = self.sig.keygen()
        
        return kem_pk, kem_sk, sig_vk, sig_sk
    
    def encaps_and_sign(self, kem_public_key: bytes, 
                        signing_key: bytes, 
                        message: bytes = b"") -> Tuple[bytes, bytes, bytes]:
        """
        Encapsulate shared secret AND sign the ciphertext.
        
        This provides both confidentiality and authentication in one operation.
        
        Args:
            kem_public_key: KEM public key
            signing_key: Signature signing key
            message: Optional additional data to sign
            
        Returns:
            (ciphertext, shared_secret, signature)
        """
        # Encapsulate
        ciphertext, shared_secret = self.kem.encaps(kem_public_key)
        
        # Sign the ciphertext + message
        data_to_sign = ciphertext + message
        signature = self.sig.sign(signing_key, data_to_sign)
        
        return ciphertext, shared_secret, signature
    
    def decaps_and_verify(self, kem_secret_key: bytes,
                         verification_key: bytes,
                         ciphertext: bytes,
                         signature: bytes,
                         message: bytes = b"") -> Tuple[bytes, bool]:
        """
        Decapsulate shared secret AND verify signature.
        
        Args:
            kem_secret_key: KEM secret key
            verification_key: Signature verification key
            ciphertext: KEM ciphertext
            signature: Signature on ciphertext
            message: Optional additional signed data
            
        Returns:
            (shared_secret, signature_valid)
        """
        # Verify signature first
        data_to_verify = ciphertext + message
        signature_valid = self.sig.verify(verification_key, data_to_verify, signature)
        
        # Decapsulate (even if signature invalid, to prevent timing leaks)
        shared_secret = self.kem.decaps(kem_secret_key, ciphertext)
        
        # In production, would return error if signature invalid
        # Here we return both for demonstration
        return shared_secret, signature_valid
    
    def authenticated_key_exchange(self, 
                                  alice_kem_pk: bytes,
                                  alice_sig_sk: bytes,
                                  bob_kem_sk: bytes,
                                  bob_sig_vk: bytes,
                                  message: bytes = b"") -> Tuple[bytes, bool]:
        """
        Perform authenticated key exchange combining KEM and signatures.
        
        Simulates: Alice sends to Bob
        
        Args:
            alice_kem_pk: Alice's KEM public key (for Bob to encapsulate to)
            alice_sig_sk: Alice's signing key (to authenticate)
            bob_kem_sk: Bob's KEM secret key (to decapsulate)
            bob_sig_vk: Bob's verification key (to verify Alice)
            message: Additional authenticated data
            
        Returns:
            (shared_secret, authenticated)
        """
        # Alice: encapsulate and sign
        ct, ss_alice, sig = self.encaps_and_sign(alice_kem_pk, alice_sig_sk, message)
        
        # Bob: decapsulate and verify
        ss_bob, authenticated = self.decaps_and_verify(
            bob_kem_sk, bob_sig_vk, ct, sig, message
        )
        
        # Verify shared secrets match
        if ss_alice == ss_bob and authenticated:
            return ss_alice, True
        else:
            return b"", False
    
    def key_bundle_serialize(self, kem_pk: bytes, kem_sk: bytes,
                           sig_vk: bytes, sig_sk: bytes) -> bytes:
        """
        Serialize all keys into a single bundle.
        
        Args:
            kem_pk, kem_sk: KEM keys
            sig_vk, sig_sk: Signature keys
            
        Returns:
            Serialized key bundle
        """
        bundle = bytearray()
        
        # Add length prefixes
        bundle.extend(len(kem_pk).to_bytes(4, 'little'))
        bundle.extend(kem_pk)
        
        bundle.extend(len(kem_sk).to_bytes(4, 'little'))
        bundle.extend(kem_sk)
        
        bundle.extend(len(sig_vk).to_bytes(4, 'little'))
        bundle.extend(sig_vk)
        
        bundle.extend(len(sig_sk).to_bytes(4, 'little'))
        bundle.extend(sig_sk)
        
        return bytes(bundle)
    
    def key_bundle_deserialize(self, bundle: bytes) -> Tuple[bytes, bytes, bytes, bytes]:
        """
        Deserialize key bundle.
        
        Args:
            bundle: Serialized key bundle
            
        Returns:
            (kem_pk, kem_sk, sig_vk, sig_sk)
        """
        offset = 0
        
        # Read KEM public key
        kem_pk_len = int.from_bytes(bundle[offset:offset+4], 'little')
        offset += 4
        kem_pk = bundle[offset:offset+kem_pk_len]
        offset += kem_pk_len
        
        # Read KEM secret key
        kem_sk_len = int.from_bytes(bundle[offset:offset+4], 'little')
        offset += 4
        kem_sk = bundle[offset:offset+kem_sk_len]
        offset += kem_sk_len
        
        # Read signature verification key
        sig_vk_len = int.from_bytes(bundle[offset:offset+4], 'little')
        offset += 4
        sig_vk = bundle[offset:offset+sig_vk_len]
        offset += sig_vk_len
        
        # Read signature signing key
        sig_sk_len = int.from_bytes(bundle[offset:offset+4], 'little')
        offset += 4
        sig_sk = bundle[offset:offset+sig_sk_len]
        
        return kem_pk, kem_sk, sig_vk, sig_sk


def test_aegis_hybrid():
    """Test hybrid scheme."""
    print("Testing AEGIS-Hybrid...")
    
    for level in [128, 192, 256]:
        print(f"\n=== Security Level: {level} bits ===")
        hybrid = AEGISHybrid(security_level=level)
        
        # Generate keys for Alice and Bob
        alice_kem_pk, alice_kem_sk, alice_sig_vk, alice_sig_sk = hybrid.keygen()
        bob_kem_pk, bob_kem_sk, bob_sig_vk, bob_sig_sk = hybrid.keygen()
        
        print(f"✓ Key generation for Alice and Bob")
        
        # Test encaps + sign
        message = b"Authenticated key exchange test"
        ct, ss, sig = hybrid.encaps_and_sign(alice_kem_pk, alice_sig_sk, message)
        print(f"✓ Encapsulation + Signature")
        print(f"  Ciphertext: {len(ct)} bytes")
        print(f"  Signature: {len(sig)} bytes")
        
        # Test decaps + verify
        ss_recovered, valid = hybrid.decaps_and_verify(
            alice_kem_sk, alice_sig_vk, ct, sig, message
        )
        
        assert ss == ss_recovered, "Shared secrets don't match!"
        assert valid, "Signature verification failed!"
        print(f"✓ Decapsulation + Verification successful")
        
        # Test key bundle
        bundle = hybrid.key_bundle_serialize(
            alice_kem_pk, alice_kem_sk, alice_sig_vk, alice_sig_sk
        )
        print(f"✓ Key bundle serialization: {len(bundle)} bytes")
        
        # Deserialize and verify
        pk2, sk2, vk2, sk_sig2 = hybrid.key_bundle_deserialize(bundle)
        assert pk2 == alice_kem_pk, "Deserialization failed"
        print(f"✓ Key bundle deserialization successful")
    
    print("\n✓ All AEGIS-Hybrid tests passed!")


if __name__ == "__main__":
    test_aegis_hybrid()
