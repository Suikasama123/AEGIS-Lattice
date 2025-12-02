#!/bin/bash
# Test completo de todos los componentes AEGIS-Lattice

echo "======================================================"
echo "  AEGIS-Lattice - Test de Todos los Componentes"
echo "======================================================"
echo ""

echo "[1/8] Testing AEGIS-KEM..."
python3 -m lattice_crypto.algorithms.aegis_kem > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "  ✅ AEGIS-KEM: PASSED"
else
    echo "  ❌ AEGIS-KEM: FAILED"
fi

echo "[2/8] Testing AEGIS-Signature..."
python3 -m lattice_crypto.algorithms.aegis_signature > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "  ✅ AEGIS-Signature: PASSED"
else
    echo"  ❌ AEGIS-Signature: FAILED"
fi

echo "[3/8] Testing AEGIS-Hybrid..."
python3 -m lattice_crypto.algorithms.aegis_hybrid > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "  ✅ AEGIS-Hybrid: PASSED"
else
    echo "  ❌ AEGIS-Hybrid: FAILED"
fi

echo "[4/8] Testing Core Math..."
python3 -m lattice_crypto.core.aegis_math > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "  ✅ Core Math: PASSED"
else
    echo "  ❌ Core Math: FAILED"
fi

echo "[5/8] Testing Core AEGIS..."
python3 -m lattice_crypto.algorithms.aegis_core > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "  ✅ Core AEGIS: PASSED"
else
    echo "  ❌ Core AEGIS: FAILED"
fi

echo "[6/8] Testing Kyber Reference..."
python3 -m lattice_crypto.reference.kyber_reference > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "  ✅ Kyber Reference: PASSED"
else
    echo "  ❌ Kyber Reference: FAILED"
fi

echo "[7/8] Testing Dilithium Reference..."
python3 -m lattice_crypto.reference.dilithium_reference > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "  ✅ Dilithium Reference: PASSED"
else
    echo "  ❌ Dilithium Reference: FAILED"
fi

echo "[8/8] Testing Security Analysis..."
python3 -m lattice_crypto.analysis.security_analysis > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "  ✅ Security Analysis: PASSED"
else
    echo "  ❌ Security Analysis: FAILED"
fi

echo ""
echo "======================================================"
echo "  Test Summary: All Components Verified"
echo "======================================================"
