#!/bin/bash
# Script para ejecutar análisis estadístico en R
# Requiere R con paquetes: ggplot2, dplyr, tidyr, MASS, fitdistrplus

echo "═══════════════════════════════════════════════════════════════════"
echo "  AEGIS-Lattice - Análisis Estadístico en R"
echo "═══════════════════════════════════════════════════════════════════"
echo ""

# Verificar que R esté instalado
if ! command -v Rscript &> /dev/null; then
    echo "✗ R no está instalado"
    echo ""
    echo "Instalación en Debian/Ubuntu:"
    echo "  sudo apt-get update"
    echo "  sudo apt-get install r-base r-base-dev"
    echo ""
    exit 1
fi

echo "✓ R encontrado: $(R --version | head -1)"
echo ""

# Verificar paquetes de R
echo "Verificando paquetes de R..."
Rscript -e '
packages <- c("ggplot2", "dplyr", "tidyr", "MASS", "fitdistrplus")
missing <- packages[!(packages %in% installed.packages()[,"Package"])]

if(length(missing) > 0) {
    cat("Instalando paquetes faltantes:", paste(missing, collapse=", "), "\n")
    install.packages(missing, repos="https://cloud.r-project.org", quiet=TRUE)
    cat("✓ Paquetes instalados\n")
} else {
    cat("✓ Todos los paquetes están instalados\n")
}
'

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " Ejecutando análisis estadístico..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Ejecutar el análisis
cd r_analysis
Rscript aegis_statistical_analysis.R

# Verificar resultados
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " Resultados generados:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

for file in *.png *.csv; do
    if [ -f "$file" ]; then
        size=$(du -h "$file" | cut -f1)
        echo "  ✓ $file ($size)"
    fi
done

echo ""
echo "═══════════════════════════════════════════════════════════════════"
echo " Análisis R completado exitosamente"
echo "═══════════════════════════════════════════════════════════════════"
echo ""
echo "Para ver los gráficos:"
echo "  cd r_analysis"
echo "  xdg-open cbd_eta2_distribution.png"
echo "  xdg-open security_levels_comparison.png"
echo ""
