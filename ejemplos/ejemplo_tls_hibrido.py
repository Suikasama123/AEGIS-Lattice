#!/usr/bin/env python3
"""
Ejemplo completo: TLS Post-Cuántico con AEGIS-Lattice
Simula handshake híbrido (X25519 + AEGIS-KEM)
"""

import os
import time
import hashlib
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from lattice_crypto.algorithms import AEGISKEM

class HybridTLSHandshake:
    """Implementación de TLS 1.3 híbrido con PQC."""
    
    def __init__(self):
        self.aegis_kem = AEGISKEM(security_level=256)
    
    def server_hello(self):
        """Servidor genera sus claves."""
        print("=" * 60)
        print("SERVIDOR: Generando claves para handshake")
        print("=" * 60)
        
        # Clave clásica (X25519)
        x25519_private = x25519.X25519PrivateKey.generate()
        x25519_public = x25519_private.public_key()
        
        # Clave post-cuántica (AEGIS-KEM)
        aegis_pk, aegis_sk = self.aegis_kem.keygen()
        
        print(f"✓ X25519 Public Key: {len(x25519_public.public_bytes_raw())} bytes")
        print(f"✓ AEGIS Public Key: {len(aegis_pk)} bytes")
        print()
        
        return {
            'x25519_private': x25519_private,
            'x25519_public': x25519_public,
            'aegis_pk': aegis_pk,
            'aegis_sk': aegis_sk
        }
    
    def client_key_exchange(self, server_keys):
        """Cliente realiza key exchange híbrido."""
        print("=" * 60)
        print("CLIENTE: Realizando key exchange híbrido")
        print("=" * 60)
        
        # 1. Key exchange clásico (X25519)
        client_x25519_private = x25519.X25519PrivateKey.generate()
        client_x25519_public = client_x25519_private.public_key()
        
        # Derivar secreto compartido clásico
        classic_shared = client_x25519_private.exchange(server_keys['x25519_public'])
        print(f"✓ Classic ECDH Secret: {classic_shared[:8].hex()}...")
        
        # 2. Key exchange post-cuántico (AEGIS-KEM)
        ct, pq_shared = self.aegis_kem.encaps(server_keys['aegis_pk'])
        print(f"✓ PQ KEM Ciphertext: {len(ct)} bytes")
        print(f"✓ PQ Shared Secret: {pq_shared[:8].hex()}...")
        print()
        
        # 3. Combinar ambos secretos (híbrido)
        combined_secret = classic_shared + pq_shared
        
        # 4. Derivar master secret con HKDF
        master_secret = HKDF(
            algorithm=hashes.SHA256(),
            length=48,
            salt=None,
            info=b"TLS 1.3 Hybrid PQ Handshake"
        ).derive(combined_secret)
        
        print(f"✓ Combined Master Secret: {master_secret[:16].hex()}...")
        print()
        
        return {
            'client_x25519_public': client_x25519_public,
            'ct': ct,
            'master_secret': master_secret
        }
    
    def server_derive_secret(self, server_keys, client_data):
        """Servidor deriva el mismo secreto."""
        print("=" * 60)
        print("SERVIDOR: Derivando secreto compartido")
        print("=" * 60)
        
        # 1. Derivar secreto ECDH
        classic_shared = server_keys['x25519_private'].exchange(
            client_data['client_x25519_public']
        )
        print(f"✓ Classic ECDH Secret: {classic_shared[:8].hex()}...")
        
        # 2. Decapsular secreto PQ
        pq_shared = self.aegis_kem.decaps(server_keys['aegis_sk'], client_data['ct'])
        print(f"✓ PQ Shared Secret: {pq_shared[:8].hex()}...")
        print()
        
        # 3. Combinar y derivar master secret
        combined_secret = classic_shared + pq_shared
        master_secret = HKDF(
            algorithm=hashes.SHA256(),
            length=48,
            salt=None,
            info=b"TLS 1.3 Hybrid PQ Handshake"
        ).derive(combined_secret)
        
        print(f"✓ Combined Master Secret: {master_secret[:16].hex()}...")
        print()
        
        return master_secret
    
    def verify_handshake(self, client_secret, server_secret):
        """Verificar que ambos lados tienen el mismo secreto."""
        print("=" * 60)
        print("VERIFICACIÓN: Comparando secretos")
        print("=" * 60)
        
        if client_secret == server_secret:
            print("✅ HANDSHAKE EXITOSO!")
            print("✅ Cliente y servidor tienen el mismo master secret")
            print("✅ Conexión TLS híbrida establecida (clásica + PQ)")
            print()
            return True
        else:
            print("❌ ERROR: Secretos no coinciden")
            return False

def main():
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "  TLS 1.3 HÍBRIDO: X25519 + AEGIS-KEM-256".center(58) + "║")
    print("║" + "  Demostración de Handshake Post-Cuántico".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "═" * 58 + "╝")
    print("\n")
    
    tls = HybridTLSHandshake()
    
    # Paso 1: Server Hello
    time.sleep(0.5)
    server_keys = tls.server_hello()
    
    # Paso 2: Client Key Exchange
    time.sleep(0.5)
    client_data = tls.client_key_exchange(server_keys)
    
    # Paso 3: Server deriva secreto
    time.sleep(0.5)
    server_secret = tls.server_derive_secret(server_keys, client_data)
    
    # Paso 4: Verificar handshake
    time.sleep(0.5)
    success = tls.verify_handshake(client_data['master_secret'], server_secret)
    
    if success:
        print("━" * 60)
        print("RESUMEN DEL HANDSHAKE:")
        print("━" * 60)
        print(f"• Seguridad Clásica: X25519 (128 bits)")
        print(f"• Seguridad PQ: AEGIS-KEM-256 (256 bits)")
        print(f"• Overhead total: {len(client_data['ct']) + 32} bytes")
        print(f"• Tiempo aprox: ~3 ms (KEM operations)")
        print("━" * 60)
        print()
        print("🔒 La conexión ahora está protegida contra:")
        print("   ✓ Ataques clásicos (factorización, DLP)")
        print("   ✓ Ataques cuánticos (Shor's algorithm)")
        print("   ✓ Harvest-now-decrypt-later attacks")
        print()

if __name__ == "__main__":
    main()
