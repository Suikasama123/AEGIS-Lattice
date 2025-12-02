#!/usr/bin/env python3
"""
AEGIS-Lattice Command-Line Interface

Provides command-line access to cryptographic operations.
"""

import argparse
import sys
import os
from pathlib import Path

from lattice_crypto.algorithms import AEGISKEM, AEGISSignature


def cmd_keygen_kem(args):
    """Generate KEM keypair."""
    print(f"Generating AEGIS-KEM-{args.security_level} keypair...")
    
    kem = AEGISKEM(security_level=args.security_level)
    pk, sk = kem.keygen()
    
    # Write keys to files
    pk_path = Path(args.output) / "kem_public.key"
    sk_path = Path(args.output) / "kem_secret.key"
    
    pk_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(pk_path, 'wb') as f:
        f.write(pk)
    with open(sk_path, 'wb') as f:
        f.write(sk)
    
    print(f"✓ Public key:  {pk_path} ({len(pk)} bytes)")
    print(f"✓ Secret key:  {sk_path} ({len(sk)} bytes)")


def cmd_encaps(args):
    """Encapsulate shared secret."""
    print("Encapsulating shared secret...")
    
    # Read public key
    with open(args.public_key, 'rb') as f:
        pk = f.read()
    
    kem = AEGISKEM(security_level=args.security_level)
    ct, ss = kem.encaps(pk)
    
    # Write ciphertext
    ct_path = Path(args.output) if args.output else Path("ciphertext.bin")
    with open(ct_path, 'wb') as f:
        f.write(ct)
    
    # Write shared secret
    ss_path = Path(str(ct_path).replace('.bin', '_secret.key'))
    with open(ss_path, 'wb') as f:
        f.write(ss)
    
    print(f"✓ Ciphertext:     {ct_path} ({len(ct)} bytes)")
    print(f"✓ Shared secret:  {ss_path} ({len(ss)} bytes)")
    print(f"  Preview:        {ss[:16].hex()}...")


def cmd_decaps(args):
    """Decapsulate shared secret."""
    print("Decapsulating shared secret...")
    
    # Read secret key and ciphertext
    with open(args.secret_key, 'rb') as f:
        sk = f.read()
    with open(args.ciphertext, 'rb') as f:
        ct = f.read()
    
    kem = AEGISKEM(security_level=args.security_level)
    ss = kem.decaps(sk, ct)
    
    # Write shared secret
    ss_path = Path(args.output) if args.output else Path("decaps_secret.key")
    with open(ss_path, 'wb') as f:
        f.write(ss)
    
    print(f"✓ Shared secret:  {ss_path} ({len(ss)} bytes)")
    print(f"  Preview:        {ss[:16].hex()}...")


def cmd_keygen_sig(args):
    """Generate signature keypair."""
    print(f"Generating AEGIS-Signature-{args.security_level} keypair...")
    
    sig = AEGISSignature(security_level=args.security_level)
    vk, sk = sig.keygen()
    
    # Write keys
    vk_path = Path(args.output) / "sig_verification.key"
    sk_path = Path(args.output) / "sig_signing.key"
    
    vk_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(vk_path, 'wb') as f:
        f.write(vk)
    with open(sk_path, 'wb') as f:
        f.write(sk)
    
    print(f"✓ Verification key: {vk_path} ({len(vk)} bytes)")
    print(f"✓ Signing key:      {sk_path} ({len(sk)} bytes)")


def cmd_sign(args):
    """Sign a message."""
    print("Signing message...")
    
    # Read signing key
    with open(args.signing_key, 'rb') as f:
        sk = f.read()
    
    # Read message
    with open(args.message, 'rb') as f:
        message = f.read()
    
    sig_scheme = AEGISSignature(security_level=args.security_level)
    signature = sig_scheme.sign(sk, message)
    
    # Write signature
    sig_path = Path(args.output) if args.output else Path(str(args.message) + ".sig")
    with open(sig_path, 'wb') as f:
        f.write(signature)
    
    print(f"✓ Signature:  {sig_path} ({len(signature)} bytes)")
    print(f"  Message:    {args.message} ({len(message)} bytes)")


def cmd_verify(args):
    """Verify a signature."""
    print("Verifying signature...")
    
    # Read verification key
    with open(args.verification_key, 'rb') as f:
        vk = f.read()
    
    # Read message
    with open(args.message, 'rb') as f:
        message = f.read()
    
    # Read signature
    with open(args.signature, 'rb') as f:
        signature = f.read()
    
    sig_scheme = AEGISSignature(security_level=args.security_level)
    valid = sig_scheme.verify(vk, message, signature)
    
    if valid:
        print("✓ Signature is VALID")
        return 0
    else:
        print("✗ Signature is INVALID")
        return 1


def main():
    parser = argparse.ArgumentParser(
        description="AEGIS-Lattice: Post-Quantum Cryptography CLI Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate KEM keypair
  %(prog)s keygen-kem --security-level 256 --output ./keys/

  # Encapsulate shared secret
  %(prog)s encaps --public-key ./keys/kem_public.key --output ./ciphertext.bin

  # Decapsulate shared secret
  %(prog)s decaps --secret-key ./keys/kem_secret.key --ciphertext ./ciphertext.bin

  # Generate signature keypair
  %(prog)s keygen-sig --security-level 256 --output ./keys/

  # Sign a document
  %(prog)s sign --signing-key ./keys/sig_signing.key --message ./document.pdf

  # Verify a signature
  %(prog)s verify --verification-key ./keys/sig_verification.key \\
                  --message ./document.pdf --signature ./document.pdf.sig
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # KEM keygen
    keygen_kem_parser = subparsers.add_parser('keygen-kem', help='Generate KEM keypair')
    keygen_kem_parser.add_argument('--security-level', type=int, choices=[128, 192, 256],
                                    default=256, help='Security level in bits')
    keygen_kem_parser.add_argument('--output', type=str, default='./keys/',
                                    help='Output directory for keys')
    
    # Encapsulate
    encaps_parser = subparsers.add_parser('encaps', help='Encapsulate shared secret')
    encaps_parser.add_argument('--public-key', required=True, help='Public key file')
    encaps_parser.add_argument('--security-level', type=int, choices=[128, 192, 256],
                               default=256, help='Security level')
    encaps_parser.add_argument('--output', help='Output ciphertext file')
    
    # Decapsulate
    decaps_parser = subparsers.add_parser('decaps', help='Decapsulate shared secret')
    decaps_parser.add_argument('--secret-key', required=True, help='Secret key file')
    decaps_parser.add_argument('--ciphertext', required=True, help='Ciphertext file')
    decaps_parser.add_argument('--security-level', type=int, choices=[128, 192, 256],
                               default=256, help='Security level')
    decaps_parser.add_argument('--output', help='Output shared secret file')
    
    # Signature keygen
    keygen_sig_parser = subparsers.add_parser('keygen-sig', help='Generate signature keypair')
    keygen_sig_parser.add_argument('--security-level', type=int, choices=[128, 192, 256],
                                    default=256, help='Security level in bits')
    keygen_sig_parser.add_argument('--output', type=str, default='./keys/',
                                    help='Output directory for keys')
    
    # Sign
    sign_parser = subparsers.add_parser('sign', help='Sign a message')
    sign_parser.add_argument('--signing-key', required=True, help='Signing key file')
    sign_parser.add_argument('--message', required=True, help='Message file to sign')
    sign_parser.add_argument('--security-level', type=int, choices=[128, 192, 256],
                            default=256, help='Security level')
    sign_parser.add_argument('--output', help='Output signature file')
    
    # Verify
    verify_parser = subparsers.add_parser('verify', help='Verify a signature')
    verify_parser.add_argument('--verification-key', required=True, help='Verification key file')
    verify_parser.add_argument('--message', required=True, help='Message file')
    verify_parser.add_argument('--signature', required=True, help='Signature file')
    verify_parser.add_argument('--security-level', type=int, choices=[128, 192, 256],
                               default=256, help='Security level')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    try:
        if args.command == 'keygen-kem':
            cmd_keygen_kem(args)
        elif args.command == 'encaps':
            cmd_encaps(args)
        elif args.command == 'decaps':
            cmd_decaps(args)
        elif args.command == 'keygen-sig':
            cmd_keygen_sig(args)
        elif args.command == 'sign':
            cmd_sign(args)
        elif args.command == 'verify':
            return cmd_verify(args)
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
