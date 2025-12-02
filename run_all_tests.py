#!/usr/bin/env python3
"""
REPORTE COMPLETO DE TESTS - AEGIS-Lattice
Genera reporte detallado de todas las pruebas ejecutadas
"""

import subprocess
import sys
import time
from datetime import datetime

class TestRunner:
    def __init__(self):
        self.results = []
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
        
    def run_test(self, name, command, timeout=30):
        """Ejecuta un test y registra el resultado."""
        print(f"\n{'='*70}")
        print(f"Ejecutando: {name}")
        print(f"{'='*70}")
        
        start_time = time.time()
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd="/home/amadeus/Tesis"
            )
            elapsed = time.time() - start_time
            
            success = result.returncode == 0
            
            self.total_tests += 1
            if success:
                self.passed_tests += 1
                status = "✅ PASSED"
            else:
                self.failed_tests += 1
                status = "❌ FAILED"
            
            self.results.append({
                'name': name,
                'status': status,
                'time': elapsed,
                'command': command,
                'stdout': result.stdout[:500] if result.stdout else "",
                'stderr': result.stderr[:500] if result.stderr else "",
                'success': success
            })
            
            print(f"{status} ({elapsed:.2f}s)")
            
            return success
            
        except subprocess.TimeoutExpired:
            elapsed = time.time() - start_time
            self.total_tests += 1
            self.failed_tests += 1
            
            self.results.append({
                'name': name,
                'status': "❌ TIMEOUT",
                'time': elapsed,
                'command': command,
                'stdout': '',
                'stderr': f'Timeout after {timeout}s',
                'success': False
            })
            
            print(f"❌ TIMEOUT ({timeout}s)")
            return False
    
    def generate_report(self):
        """Genera reporte completo."""
        print("\n\n")
        print("╔" + "═"*68 + "╗")
        print("║" + " "*68 + "║")
        print("║" + "  AEGIS-Lattice - Reporte Completo de Tests".center(68) + "║")
        print("║" + f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}".center(68) + "║")
        print("║" + " "*68 + "║")
        print("╚" + "═"*68 + "╝")
        print()
        
        # Resumen
        print("RESUMEN DE RESULTADOS:")
        print("━"*70)
        print(f"  Total de tests:    {self.total_tests}")
        print(f"  Tests exitosos:    {self.passed_tests} ✅")
        print(f"  Tests fallidos:    {self.failed_tests} ❌")
        print(f"  Tasa de éxito:     {(self.passed_tests/self.total_tests*100):.1f}%")
        print()
        
        # Detalles por test
        print("DETALLES POR TEST:")
        print("━"*70)
        
        for i, r in enumerate(self.results, 1):
            print(f"\n{i}. {r['name']}")
            print(f"   Estado: {r['status']}")
            print(f"   Tiempo: {r['time']:.2f}s")
            
            if not r['success'] and r['stderr']:
                print(f"   Error: {r['stderr'][:200]}")
        
        print("\n" + "━"*70)
        
        # Guardareporte en archivo
        report_file = "/home/amadeus/Tesis/TEST_REPORT.md"
        with open(report_file, 'w') as f:
            f.write("# AEGIS-Lattice - Test Report\n\n")
            f.write(f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("## Summary\n\n")
            f.write(f"- **Total Tests**: {self.total_tests}\n")
            f.write(f"- **Passed**: {self.passed_tests} ✅\n")
            f.write(f"- **Failed**: {self.failed_tests} ❌\n")
            f.write(f"- **Success Rate**: {(self.passed_tests/self.total_tests*100):.1f}%\n\n")
            
            f.write("## Test Results\n\n")
            f.write("| # | Test | Status | Time (s) |\n")
            f.write("|---|------|--------|----------|\n")
            
            for i, r in enumerate(self.results, 1):
                status_emoji = "✅" if r['success'] else "❌"
                f.write(f"| {i} | {r['name']} | {status_emoji} | {r['time']:.2f} |\n")
            
            f.write("\n## Details\n\n")
            for i, r in enumerate(self.results, 1):
                f.write(f"### {i}. {r['name']}\n\n")
                f.write(f"- **Status**: {r['status']}\n")
                f.write(f"- **Time**: {r['time']:.2f}s\n")
                f.write(f"- **Command**: `{r['command']}`\n\n")
                
                if r['stdout']:
                    f.write("**Output**:\n```\n" + r['stdout'][:500] + "\n```\n\n")
                
                if r['stderr']:
                    f.write("**Errors**:\n```\n" + r['stderr'][:500] + "\n```\n\n")
        
        print(f"\n✓ Reporte guardado en: {report_file}")
        
        # Resultado final
        print("\n" + "═"*70)
        if self.failed_tests == 0:
            print("✅ ¡TODOS LOS TESTS PASARON EXITOSAMENTE!")
            print("   El proyecto AEGIS-Lattice está 100% funcional")
        else:
            print(f"⚠️  {self.failed_tests} test(s) fallaron")
            print("   Revisa los detalles arriba")
        print("═"*70)
        print()
        
        return self.failed_tests == 0

def main():
    runner = TestRunner()
    
    print("Iniciando suite completa de tests...")
    print("Esto puede tomar varios minutos...\n")
    
    # Tests principales
    tests = [
        ("AEGIS-KEM (3 niveles)", "python3 -m lattice_crypto.algorithms.aegis_kem"),
        ("AEGIS-Signature (3 niveles)", "python3 -m lattice_crypto.algorithms.aegis_signature"),
        ("AEGIS-Hybrid (3 niveles)", "python3 -m lattice_crypto.algorithms.aegis_hybrid"),
        ("AEGIS Core", "python3 -m lattice_crypto.algorithms.aegis_core"),
        ("NTT Mathematics", "python3 -m lattice_crypto.core.aegis_math"),
        ("Kyber Reference", "python3 -m lattice_crypto.reference.kyber_reference"),
        ("Dilithium Reference", "python3 -m lattice_crypto.reference.dilithium_reference"),
        ("Security Analysis", "python3 -m lattice_crypto.analysis.security_analysis 2>&1 | head -100"),
        ("Ejemplo KEM", "python3 ejemplo_kem.py"),
    ]
    
    for name, command in tests:
        runner.run_test(name, command)
    
    # Test de integración
    integration_test = """
from lattice_crypto.algorithms import AEGISKEM, AEGISSignature
from lattice_crypto.algorithms.aegis_hybrid import AEGISHybrid

# Test KEM
kem = AEGISKEM(256)
pk, sk = kem.keygen()
ct, ss1 = kem.encaps(pk)
ss2 = kem.decaps(sk, ct)
assert ss1 == ss2

# Test Signature
sig = AEGISSignature(256)
vk, sk = sig.keygen()
signature = sig.sign(sk, b'test')
assert sig.verify(vk, b'test', signature)

# Test Hybrid
hybrid = AEGISHybrid(256)
kpk, ksk, spk, ssk = hybrid.keygen()
ct, ss, sig = hybrid.encaps_and_sign(kpk, ssk, b'test')
ss2, valid = hybrid.decaps_and_verify(ksk, spk, ct, sig, b'test')
assert ss == ss2 and valid

print('✓ Integration test passed')
"""
    
    runner.run_test("Test de Integración", f'python3 -c "{integration_test}"')
    
    # Generar reporte
    success = runner.generate_report()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
