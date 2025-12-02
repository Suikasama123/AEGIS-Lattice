#!/bin/bash
# Script maestro de verificación completa
# Ejecuta TODOS los tests y ejemplos para asegurar funcionalidad 100%

echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║                                                                  ║"
echo "║         AEGIS-Lattice - Verificación Completa del Sistema       ║"
echo "║                  Doctoral Thesis Project - 2025                  ║"
echo "║                                                                  ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

# Colores
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Contadores
PASSED=0
FAILED=0

# Función para ejecutar test
run_test() {
    local name="$1"
    local command="$2"
    
    echo -n "  Testing $name... "
    
    if eval "$command" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ PASSED${NC}"
        ((PASSED++))
        return 0
    else
        echo -e "${RED}✗ FAILED${NC}"
        ((FAILED++))
        return 1
    fi
}

# Función para ejecutar demo
run_demo() {
    local name="$1"
    local file="$2"
    
    echo -n "  Running $name... "
    
    if timeout 30s python3 "$file" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ COMPLETED${NC}"
        ((PASSED++))
        return 0
    else
        echo -e "${RED}✗ FAILED${NC}"
        ((FAILED++))
        return 1
    fi
}

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " FASE 1: Verificación de Dependencias"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

run_test "Python 3.10+" "python3 --version | grep -E 'Python 3\.(1[0-9]|[2-9][0-9])'"
run_test "NumPy" "python3 -c 'import numpy'"
run_test "SciPy" "python3 -c 'import scipy'"
run_test "Pytest" "python3 -c 'import pytest'"
run_test "Matplotlib" "python3 -c 'import matplotlib'"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " FASE 2: Tests Unitarios de Componentes Core"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

run_test "Core Math (NTT)" "python3 -m lattice_crypto.core.aegis_math"
run_test "Lattice Operations" "python3 -c 'from lattice_crypto.core import LatticeOperations; print(\"OK\")'"
run_test "AEGIS Core Parameters" "python3 -m lattice_crypto.algorithms.aegis_core"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " FASE 3: Tests de Algoritmos Principales"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

run_test "AEGIS-KEM (3 niveles)" "python3 -m lattice_crypto.algorithms.aegis_kem"
run_test "AEGIS-Signature (3 niveles)" "python3 -m lattice_crypto.algorithms.aegis_signature"
run_test "AEGIS-Hybrid (3 niveles)" "python3 -m lattice_crypto.algorithms.aegis_hybrid"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " FASE 4: Tests de Referencias (Kyber/Dilithium)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

run_test "Kyber Reference" "python3 -m lattice_crypto.reference.kyber_reference"
run_test "Dilithium Reference" "python3 -m lattice_crypto.reference.dilithium_reference"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " FASE 5: Tests de Análisis y Herramientas"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

run_test "Security Analysis" "python3 -m lattice_crypto.analysis.security_analysis"
run_test "Performance Benchmarks" "python3 -c 'from lattice_crypto.benchmarks import performance_benchmarks; print(\"OK\")'"
run_test "CLI Tool" "python3 -m lattice_crypto.tools.cli_tool --help"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " FASE 6: Suite Completa de Tests (Pytest)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if pytest lattice_crypto/tests/ -v --tb=short > /tmp/aegis_pytest.log 2>&1; then
    echo -e "  ${GREEN}✓ All pytest tests PASSED${NC}"
    ((PASSED++))
else
    echo -e "  ${RED}✗ Some pytest tests FAILED${NC}"
    echo "  Check /tmp/aegis_pytest.log for details"
    ((FAILED++))
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " FASE 7: Ejemplos Ejecutables"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

run_demo "KEM Example" "ejemplo_kem.py"

if [ -f "ejemplos/ejemplo_tls_hibrido.py" ]; then
    run_demo "TLS Hybrid Example" "ejemplos/ejemplo_tls_hibrido.py"
fi

if [ -f "ejemplos/ejemplo_firma_documentos.py" ]; then
    run_demo "Document Signing Example" "ejemplos/ejemplo_firma_documentos.py"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " FASE 8: Verificación de Documentación"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

check_file() {
    local name="$1"
    local file="$2"
    
    echo -n "  Checking $name... "
    
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓ EXISTS${NC}"
        ((PASSED++))
    else
        echo -e "${RED}✗ MISSING${NC}"
        ((FAILED++))
    fi
}

check_file "README (ES)" "README_ES.md"
check_file "README (EN)" "README.md"
check_file "Thesis (LaTeX)" "docs/thesis_main.tex"
check_file "Implementation Guide" "docs/implementation_guide.md"
check_file "Presentation" "docs/presentacion_academica.md"
check_file "Use Cases" "docs/casos_de_uso.md"
check_file "Paper Draft" "docs/paper_draft.tex"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " FASE 9: Verificación de Estructura del Proyecto"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

check_dir() {
    local name="$1"
    local dir="$2"
    
    echo -n "  Checking $name... "
    
    if [ -d "$dir" ]; then
        local count=$(find "$dir" -name "*.py" | wc -l)
        echo -e "${GREEN}✓ EXISTS${NC} ($count Python files)"
        ((PASSED++))
    else
        echo -e "${RED}✗ MISSING${NC}"
        ((FAILED++))
    fi
}

check_dir "Core Module" "lattice_crypto/core"
check_dir "Algorithms Module" "lattice_crypto/algorithms"
check_dir "Analysis Module" "lattice_crypto/analysis"
check_dir "Benchmarks Module" "lattice_crypto/benchmarks"
check_dir "Tests Module" "lattice_crypto/tests"
check_dir "Tools Module" "lattice_crypto/tools"
check_dir "Reference Module" "lattice_crypto/reference"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " FASE 10: Test de Integración End-to-End"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

echo -n "  Full integration test... "

# Test completo de integración
python3 << 'ENDPYTHON' > /dev/null 2>&1
from lattice_crypto.algorithms import AEGISKEM, AEGISSignature
from lattice_crypto.algorithms.aegis_hybrid import AEGISHybrid

# KEM
kem = AEGISKEM(256)
pk, sk = kem.keygen()
ct, ss1 = kem.encaps(pk)
ss2 = kem.decaps(sk, ct)
assert ss1 == ss2

# Signature
sig = AEGISSignature(256)
vk, sk = sig.keygen()
msg = b"test"
signature = sig.sign(sk, msg)
assert sig.verify(vk, msg, signature)

# Hybrid
hybrid = AEGISHybrid(256)
kpk, ksk, spk, ssk = hybrid.keygen()
ct, ss, sig = hybrid.encaps_and_sign(kpk, ssk, msg)
ss2, valid = hybrid.decaps_and_verify(ksk, spk, ct, sig, msg)
assert ss == ss2 and valid

print("OK")
ENDPYTHON

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ PASSED${NC}"
    ((PASSED++))
else
    echo -e "${RED}✗ FAILED${NC}"
    ((FAILED++))
fi

echo ""
echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║                                                                  ║"
echo "║                      RESUMEN FINAL                               ║"
echo "║                                                                  ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

TOTAL=$((PASSED + FAILED))
PERCENTAGE=$((PASSED * 100 / TOTAL))

echo "  Total de verificaciones: $TOTAL"
echo -e "  Pasadas:                 ${GREEN}$PASSED${NC}"
echo -e "  Fallidas:                ${RED}$FAILED${NC}"
echo "  Porcentaje de éxito:     $PERCENTAGE%"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}╔════════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                                                                ║${NC}"
    echo -e "${GREEN}║     ✓✓✓  TODOS LOS TESTS PASARON EXITOSAMENTE  ✓✓✓           ║${NC}"
    echo -e "${GREEN}║                                                                ║${NC}"
    echo -e "${GREEN}║     El proyecto AEGIS-Lattice está 100% funcional             ║${NC}"
    echo -e "${GREEN}║     Listo para presentación doctoral                          ║${NC}"
    echo -e "${GREEN}║                                                                ║${NC}"
    echo -e "${GREEN}╚════════════════════════════════════════════════════════════════╝${NC}"
    exit 0
else
    echo -e "${YELLOW}╔════════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${YELLOW}║                                                                ║${NC}"
    echo -e "${YELLOW}║     ⚠️  ALGUNAS VERIFICACIONES FALLARON  ⚠️                    ║${NC}"
    echo -e "${YELLOW}║                                                                ║${NC}"
    echo -e "${YELLOW}║     Por favor revisa los errores arriba                       ║${NC}"
    echo -e "${YELLOW}║                                                                ║${NC}"
    echo -e "${YELLOW}╚════════════════════════════════════════════════════════════════╝${NC}"
    exit 1
fi
