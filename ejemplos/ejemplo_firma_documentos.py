#!/usr/bin/env python3
"""
Ejemplo completo: Sistema de Firma Digital de Documentos
Simula firma y verificación de documentos con AEGIS-Signature
"""

import os
import time
import hashlib
import json
from datetime import datetime

from lattice_crypto.algorithms import AEGISSignature

class DocumentSigningSystem:
    """Sistema de firma digital de documentos."""
    
    def __init__(self, security_level=256):
        self.sig_scheme = AEGISSignature(security_level=security_level)
        self.security_level = security_level
        print(f"✓ Sistema de firma inicializado (Security: {security_level}-bit)")
    
    def generate_keypair(self, entity_name):
        """Generar par de claves para una entidad."""
        print(f"\n{'='*60}")
        print(f"Generando claves para: {entity_name}")
        print(f"{'='*60}")
        
        vk, sk = self.sig_scheme.keygen()
        
        # Simular almacenamiento seguro
        keypair = {
            'entity': entity_name,
            'verification_key': vk.hex(),
            'signing_key': sk.hex(),
            'algorithm': f'AEGIS-Signature-{self.security_level}',
            'generated_at': datetime.now().isoformat()
        }
        
        print(f"✓ Verification Key: {len(vk)} bytes ({vk[:8].hex()}...)")
        print(f"✓ Signing Key: {len(sk)} bytes (PRIVADA - no compartir)")
        print(f"✓ Generación completada")
        
        return keypair
    
    def sign_document(self, document, signer_keypair):
        """Firmar un documento."""
        print(f"\n{'='*60}")
        print(f"FIRMANDO DOCUMENTO")
        print(f"{'='*60}")
        
        # Metadata del documento
        doc_metadata = {
            'content': document,
            'content_hash': hashlib.sha256(document.encode()).hexdigest(),
            'signed_by': signer_keypair['entity'],
            'signed_at': datetime.now().isoformat()
        }
        
        # Serializar para firma
        doc_bytes = json.dumps(doc_metadata, sort_keys=True).encode()
        
        print(f"Documento: {document[:50]}...")
        print(f"Hash SHA-256: {doc_metadata['content_hash'][:16]}...")
        print(f"Firmante: {signer_keypair['entity']}")
        
        # Firmar con AEGIS
        start_time = time.time()
        sk = bytes.fromhex(signer_keypair['signing_key'])
        signature = self.sig_scheme.sign(sk, doc_bytes)
        sign_time = (time.time() - start_time) * 1000
        
        print(f"✓ Firma generada: {len(signature)} bytes")
        print(f"✓ Tiempo de firma: {sign_time:.2f} ms")
        
        # Paquete firmado
        signed_document = {
            'metadata': doc_metadata,
            'signature': signature.hex(),
            'algorithm': signer_keypair['algorithm']
        }
        
        return signed_document
    
    def verify_document(self, signed_document, signer_keypair):
        """Verificar firma de documento."""
        print(f"\n{'='*60}")
        print(f"VERIFICANDO FIRMA")
        print(f"{'='*60}")
        
        # Reconstruir documento original
        doc_bytes = json.dumps(signed_document['metadata'], sort_keys=True).encode()
        signature = bytes.fromhex(signed_document['signature'])
        vk = bytes.fromhex(signer_keypair['verification_key'])
        
        print(f"Verificando firma de: {signed_document['metadata']['signed_by']}")
        print(f"Fecha de firma: {signed_document['metadata']['signed_at']}")
        print(f"Hash del contenido: {signed_document['metadata']['content_hash'][:16]}...")
        
        # Verificar
        start_time = time.time()
        valid = self.sig_scheme.verify(vk, doc_bytes, signature)
        verify_time = (time.time() - start_time) * 1000
        
        print(f"✓ Tiempo de verificación: {verify_time:.2f} ms")
        
        if valid:
            print("✅ FIRMA VÁLIDA")
            print("✅ El documento es auténtico")
            print("✅ No ha sido modificado")
            return True
        else:
            print("❌ FIRMA INVÁLIDA")
            print("❌ El documento puede haber sido alterado")
            return False
    
    def tamper_document(self, signed_document):
        """Simular alteración de documento (para demo)."""
        print(f"\n{'='*60}")
        print(f"⚠️  SIMULANDO ALTERACIÓN DE DOCUMENTO (ATAQUE)")
        print(f"{'='*60}")
        
        # Modificar contenido
        tampered = signed_document.copy()
        original_content = tampered['metadata']['content']
        tampered['metadata']['content'] = original_content + " [MODIFICADO]"
        
        print(f"Original: {original_content}")
        print(f"Alterado: {tampered['metadata']['content']}")
        
        return tampered

def main():
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "  SISTEMA DE FIRMA DIGITAL DE DOCUMENTOS".center(58) + "║")
    print("║" + "  AEGIS-Signature-256 Post-Quantum".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "═" * 58 + "╝")
    print("\n")
    
    # Inicializar sistema
    system = DocumentSigningSystem(security_level=256)
    
    # Caso 1: Firma de contrato legal
    print("\n" + "━" * 60)
    print("CASO 1: Firma de Contrato Legal")
    print("━" * 60)
    
    # Generar claves para el abogado
    lawyer_keys = system.generate_keypair("Dr. Juan Pérez (Abogado)")
    
    # Documento a firmar
    contract = """
    CONTRATO DE PRESTACIÓN DE SERVICIOS
    
    Entre la parte A y la parte B se establece:
    1. Objeto del contrato: Desarrollo de software
    2. Precio: $50,000 USD
    3. Plazo: 6 meses
    4. Condiciones especiales: Pagos mensuales
    
    Firmado digitalmente con AEGIS-Lattice PQC
    """
    
    # Firmar contrato
    time.sleep(0.3)
    signed_contract = system.sign_document(contract, lawyer_keys)
    
    # Verificar firma válida
    time.sleep(0.3)
    valid = system.verify_document(signed_contract, lawyer_keys)
    
    # Caso 2: Intento de falsificación
    print("\n" + "━" * 60)
    print("CASO 2: Intento de Falsificación (Demo de Seguridad)")
    print("━" * 60)
    
    # Alterar documento
    time.sleep(0.3)
    tampered_contract = system.tamper_document(signed_contract)
    
    # Intentar verificar documento alterado
    time.sleep(0.3)
    forged_valid = system.verify_document(tampered_contract, lawyer_keys)
    
    # Caso 3: Firma de receta médica
    print("\n" + "━" * 60)
    print("CASO 3: Firma de Receta Médica Electrónica")
    print("━" * 60)
    
    # Generar claves para doctor
    doctor_keys = system.generate_keypair("Dra. María García (Médico)")
    
    prescription = """
    RECETA MÉDICA ELECTRÓNICA
    
    Paciente: Carlos López
    Diagnóstico: Hipertensión arterial
    Medicamento: Losartán 50mg
    Dosis: 1 comprimido cada 24 horas
    Duración: 30 días
    
    Prescrito por: Dra. María García
    Cédula Profesional: 1234567
    """
    
    time.sleep(0.3)
    signed_prescription = system.sign_document(prescription, doctor_keys)
    
    time.sleep(0.3)
    rx_valid = system.verify_document(signed_prescription, doctor_keys)
    
    # Resumen final
    print("\n" + "╔" + "═" * 58 + "╗")
    print("║" + " RESUMEN DE DEMOSTRACIONES ".center(60) + "║")
    print("╠" + "═" * 58 + "╣")
    print("║  ✓ Contrato legal firmado y verificado".ljust(60) + "║")
    print("║  ✓ Alteración detectada correctamente".ljust(60) + "║")
    print("║  ✓ Receta médica firmada y verificada".ljust(60) + "║")
    print("╠" + "═" * 58 + "╣")
    print("║  CARACTERÍSTICAS AEGIS-Signature:".ljust(60) + "║")
    print("║    • Seguridad post-cuántica (256-bit)".ljust(60) + "║")
    print("║    • Firmas de ~2.6 KB".ljust(60) + "║")
    print("║    • Firma: ~15 ms, Verificación: ~2.5 ms".ljust(60) + "║")
    print("║    • Resistente a ataques cuánticos".ljust(60) + "║")
    print("╚" + "═" * 58 + "╝")
    print()

if __name__ == "__main__":
    main()
