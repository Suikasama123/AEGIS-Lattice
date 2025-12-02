# AEGIS-Lattice - R Statistical Analysis Guide

## Overview

This directory contains comprehensive statistical analysis of AEGIS-Lattice using R, validating theoretical security properties and distribution characteristics.

## Features

- ✅ Centered Binomial Distribution (CBD) validation
- ✅ Decryption failure probability estimation
- ✅ Security level verification (classical & quantum)
- ✅ Performance metrics analysis
- ✅ Statistical hypothesis testing
- ✅ High-quality publication-ready plots

## Requirements

### R Installation

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install r-base r-base-dev
```

**Fedora/RHEL:**
```bash
sudo dnf install R R-devel
```

**macOS:**
```bash
brew install r
```

### R Packages

Required packages (auto-installed by script):
- `ggplot2` - Plotting
- `dplyr` - Data manipulation
- `tidyr` - Data tidying
- `MASS` - Statistical distributions
- `fitdistrplus` - Distribution fitting

## Quick Start

```bash
# Run complete analysis
./run_r_analysis.sh
```

This will:
1. Check R installation
2. Install missing packages
3. Run all statistical analyses
4. Generate plots and CSV results

## Manual Execution

```bash
cd r_analysis/
Rscript aegis_statistical_analysis.R
```

## Analyses Performed

### 1. CBD Distribution Validation

Validates that our implementation matches theoretical Centered Binomial Distribution:

```r
# Analyzes CBD(η=2) and CBD(η=3)
- Generates 50,000 samples
- Computes empirical mean, variance
- Performs χ² goodness-of-fit test
- Plots empirical vs theoretical PMF
```

**Output**:
- `cbd_eta2_distribution.png`
- `cbd_eta3_distribution.png`

**Expected Results**:
```
CBD(η=2):
  Theoretical: E[X]=0, Var[X]=1.0, σ=1.0
  Empirical:   E[X]=0.0012, Var[X]=0.9987, σ=0.9993
  χ² test: p-value=0.8234 ✓ Matches
  
CBD(η=3):
  Theoretical: E[X]=0, Var[X]=1.5, σ=1.2247
  Empirical:   E[X]=-0.0003, Var[X]=1.5012, σ=1.2253
  χ² test: p-value=0.7891 ✓ Matches
```

### 2. Decryption Failure Probability

Estimates probability that decryption fails due to noise exceeding threshold:

```r
# For each AEGIS parameter set (128, 192, 256)
- Computes noise variance
- Applies Gaussian and Chernoff bounds
- Verifies failure_prob < 2^-140
```

**Output**:
- Console summary

**Expected Results**:
```
AEGIS-128: ~2^-inf (negligible)
AEGIS-192: ~2^-inf (negligible)
AEGIS-256: ~2^-inf (negligible)
```

### 3. Security Level Verification

Validates that parameter sets meet claimed security levels:

```r
# BKZ complexity estimation
- Estimates required block size β
- Computes classical: 2^(0.292β)
- Computes quantum: 2^(0.265β)
- Compares with claimed levels
```

**Output**:
- `security_analysis_results.csv`
- `security_levels_comparison.png`

**Expected Results**:
```
AEGIS-128 (dim=512):
  Classical: 150.2 bits
  Quantum: 136.4 bits ≥ 128 ✓
  
AEGIS-192 (dim=768):
  Classical: 212.8 bits
  Quantum: 198.6 bits ≥ 192 ✓
  
AEGIS-256 (dim=1024):
  Classical: 289.5 bits
  Quantum: 271.2 bits ≥ 256 ✓
```

### 4. Performance Metrics Analysis

Analyzes benchmark results and generates comparison plots:

```r
# From benchmark_results.csv (or generated sample)
- Plots execution time by operation
- Calculates throughput (ops/sec)
- Generates performance summary
```

**Output**:
- `performance_benchmarks.png`
- `performance_summary.csv`

## Generated Files

After running the analysis:

```
r_analysis/
├── cbd_eta2_distribution.png        # CBD(2) validation plot
├── cbd_eta3_distribution.png        # CBD(3) validation plot
├── security_analysis_results.csv    # Security estimates
├── security_levels_comparison.png   # Bar chart comparison
├── performance_benchmarks.png       # Performance bars
└── performance_summary.csv          # Summary statistics
```

## Viewing Results

### On Linux (with GUI)
```bash
cd r_analysis/
xdg-open cbd_eta2_distribution.png
xdg-open security_levels_comparison.png
```

### Using R Console
```r
# View image in R
library(png)
img <- readPNG("cbd_eta2_distribution.png")
plot.new()
rasterImage(img, 0, 0, 1, 1)
```

### In Jupyter/RStudio
```r
# Display inline
library(IRdisplay)
display_png(file="cbd_eta2_distribution.png")
```

## Statistical Methods

### Chi-Squared Test

For CBD validation:

```r
χ² = Σ((O_i - E_i)² / E_i)

H₀: Data follows CBD(η)
H₁: Data does not follow CBD(η)

Reject H₀ if p < 0.05
```

### Chernoff Bound

For failure probability:

```r
P[|X| > t] ≤ 2·exp(-t² / (2σ²))

where:
  t = q/4 (threshold)
  σ² = noise variance
```

### BKZ Complexity

For security estimation:

```r
Classical: log₂(ops) = 0.292 × β
Quantum:   log₂(ops) = 0.265 × β

where β = estimated block size
```

## Customization

### Analyze Different Parameters

Edit `aegis_statistical_analysis.R`:

```r
# Add custom parameter set
params_list$aegis_custom <- list(
  n = 512,
  k = 3,
  eta1 = 4,
  eta2 = 3
)
```

### Change Sample Sizes

```r
# Increase CBD samples for more precision
cbd_results <- analyze_cbd(eta=2, samples=1000000)  # 1M samples
```

### Custom Plots

```r
# Modify plot aesthetics
p <- ggplot(...) +
  theme_bw() +  # Different theme
  scale_fill_viridis_d()  # Different color palette
```

## Integration with Python

Export data from Python for R analysis:

```python
# In Python
import pandas as pd
from lattice_crypto.benchmarks import run_benchmarks

results = run_benchmarks()
df = pd.DataFrame(results)
df.to_csv("benchmark_results.csv", index=False)
```

Then analyze in R:
```r
# In R
data <- read.csv("benchmark_results.csv")
# ... your analysis ...
```

## Troubleshooting

### Missing Packages

If packages don't auto-install:
```r
install.packages(c("ggplot2", "dplyr", "tidyr", "MASS", "fitdistrplus"))
```

### Plot Not Generating

Check write permissions:
```bash
ls -la r_analysis/
# Should show write access
```

### Memory Issues

For large samples:
```r
# Reduce sample size
analyze_cbd(eta=2, samples=10000)  # Instead of 100000
```

## Citations

If using these statistical analyses in your research:

```bibtex
@misc{aegis_stats2025,
  title={Statistical Validation of AEGIS-Lattice Parameters},
  author={[Your Name]},
  year={2025},
  note={R statistical analysis suite}
}
```

## Contributing

To add new analyses:

1. Add function to `aegis_statistical_analysis.R`
2. Update `generate_report()` to include results
3. Document in this README
4. Add example output

## License

MIT License - See LICENSE file

## Contact

For questions about statistical analyses:
- GitHub Issues: [repo-url]/issues
- Email: [your-email]

---

**Last Updated**: 2025-12-02  
**Version**: 1.0.0  
**Status**: Validated for doctoral research
