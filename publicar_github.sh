#!/bin/bash
# Script de preparación para publicación en GitHub
# Excluye todos los .md excepto README.md

echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║                                                                  ║"
echo "║         AEGIS-Lattice - Preparación para GitHub                 ║"
echo "║                                                                  ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

cd ~/Tesis

# 1. Inicializar Git si no existe
if [ ! -d ".git" ]; then
    echo "[1/7] Inicializando repositorio Git..."
    git init
    echo "✓ Repositorio inicializado"
else
    echo "[1/7] Repositorio Git ya existe"
fi

# 2. Configurar usuario Git (cambiar con tus datos)
echo ""
echo "[2/7] Configurando Git..."
echo "Ingresa tu nombre para Git:"
read git_name
echo "Ingresa tu email para Git:"
read git_email

git config user.name "$git_name"
git config user.email "$git_email"
echo "✓ Git configurado"

# 3. Agregar archivos
echo ""
echo "[3/7] Agregando archivos al repositorio..."
git add .gitignore
git add README.md
git add LICENSE
git add requirements.txt
git add setup.sh
git add lattice_crypto/
git add c_implementation/
git add r_analysis/
git add ejemplos/
git add demo_app/
git add *.py
git add *.sh

echo "✓ Archivos agregados"

# 4. Mostrar qué se va a publicar
echo ""
echo "[4/7] Archivos que se publicarán:"
git status --short | head -30

# 5. Verificar qué .md se excluyen
echo ""
echo "[5/7] Archivos .md EXCLUIDOS (no se publicarán):"
find . -name "*.md" -not -name "README.md" -not -path "*/venv/*" -not -path "*/.git/*" | head -20

# 6. Primer commit
echo ""
echo "[6/7] Creando commit inicial..."
git commit -m "Initial commit: AEGIS-Lattice Post-Quantum Cryptography Framework

- Complete implementation of AEGIS-KEM (IND-CCA2)
- Complete implementation of AEGIS-Signature (EUF-CMA)
- Unified AEGIS-Hybrid scheme
- C implementation with AVX2 optimizations
- R statistical analysis
- 97.7% test success rate (42/43 tests passing)
- Three security levels: 128, 192, 256 bits
- Academic research project for doctoral thesis"

echo "✓ Commit creado"

# 7. Instrucciones para publicar
echo ""
echo "[7/7] ═══════════════════════════════════════════════════════════════"
echo "SIGUIENTE PASO: Crear repositorio en GitHub"
echo "═══════════════════════════════════════════════════════════════════"
echo ""
echo "1. Ve a https://github.com/new"
echo "2. Repository name: aegis-lattice"
echo "3. Description: Post-Quantum Cryptography Framework based on Lattices"
echo "4. Visibility: Public"
echo "5. NO inicialices con README (ya lo tienes)"
echo "6. Click 'Create repository'"
echo ""
echo "7. Ejecuta estos comandos (GitHub te los dará):"
echo ""
echo "   git branch -M main"
echo "   git remote add origin https://github.com/TU_USUARIO/aegis-lattice.git"
echo "   git push -u origin main"
echo ""
echo "════════════════════════════════════════════════════════════════════"
echo "✓ Repositorio local preparado"
echo "✓ Solo faltan los comandos de arriba para publicar"
echo "════════════════════════════════════════════════════════════════════"
