#!/usr/bin/env python3
"""
Demostración de AEGIS-KEM para establecer secreto compartido.
"""
from lattice_crypto.algorithms import AEGISKEM

print("="*60)
print("DEMO: Establecer Secreto Compartido con AEGIS-KEM")
print("="*60)

# ====== ALICE (Receptor) ======
print("\n[ALICE] Generando claves...")
kem_alice = AEGISKEM(security_level=256)
pk_alice, sk_alice = kem_alice.keygen()
print(f"  ✓ Clave pública: {len(pk_alice)} bytes")
print(f"  ✓ Clave secreta: {len(sk_alice)} bytes")

# Alice publica su clave pública
print("\n[ALICE] Publicando clave pública...")

# ====== BOB (Sender) ======
print("\n[BOB] Encapsulando secreto compartido...")
kem_bob = AEGISKEM(security_level=256)
ct, ss_bob = kem_bob.encaps(pk_alice)
print(f"  ✓ Ciphertext: {len(ct)} bytes")
print(f"  ✓ Shared Secret (Bob): {ss_bob[:16].hex()}...")

# Bob envía ciphertext a Alice
print("\n[BOB] Enviando ciphertext a Alice...")

# ====== ALICE (Decapsulación) ======
print("\n[ALICE] Recibiendo ciphertext y decapsulando...")
ss_alice = kem_alice.decaps(sk_alice, ct)
print(f"  ✓ Shared Secret (Alice): {ss_alice[:16].hex()}...")

# ====== VERIFICACIÓN ======
print("\n" + "="*60)
if ss_alice == ss_bob:
    print("✅ ¡ÉXITO! Secreto compartido establecido correctamente")
    print("="*60)
    print(f"\nAmbos tienen el mismo secreto de 32 bytes:")
    print(f"  {ss_alice.hex()}")
    print(f"\nPueden usar este secreto para:")
    print("  • Cifrado simétrico (AES-256, ChaCha20)")
    print("  • Autenticación (HMAC)")
    print("  • Derivar más claves con KDF")
    print("\n" + "="*60)
else:
    print("❌ ERROR: Secretos no coinciden")
    print("="*60)
