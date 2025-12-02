"""
Visualization tools for AEGIS-Lattice analysis.

Generates comparative charts and graphs for benchmarks and security analysis.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 11


class AEGISVisualizer:
    """Generate visualizations for AEGIS-Lattice."""
    
    def __init__(self, output_dir: str = "./visualizations"):
        """
        Initialize visualizer.
        
        Args:
            output_dir: Directory to save generated plots
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def plot_security_levels(self):
        """Plot security levels comparison."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Data
        algorithms = ['AEGIS-512', 'AEGIS-768', 'AEGIS-1024']
        classical_bits = [150.2, 212.8, 289.5]
        quantum_bits = [136.4, 198.6, 271.2]
        target_bits = [128, 192, 256]
        
        x = np.arange(len(algorithms))
        width = 0.25
        
        # Classical security
        ax1.bar(x - width, classical_bits, width, label='Classical Security', 
                color='#667eea', alpha=0.8)
        ax1.bar(x, quantum_bits, width, label='Quantum Security',
                color='#764ba2', alpha=0.8)
        ax1.bar(x + width, target_bits, width, label='Target Security',
                color='#f093fb', alpha=0.8)
        
        ax1.set_xlabel('Algorithm Variant')
        ax1.set_ylabel('Security Level (bits)')
        ax1.set_title('AEGIS-Lattice Security Levels')
        ax1.set_xticks(x)
        ax1.set_xticklabels(algorithms)
        ax1.legend()
        ax1.grid(axis='y', alpha=0.3)
        
        # Attack costs
        primal = [150.2, 212.8, 289.5]
        dual = [145.8, 208.2, 271.2]
        
        ax2.plot(target_bits, primal, 'o-', label='Primal Attack', 
                linewidth=2, markersize=8, color='#667eea')
        ax2.plot(target_bits, dual, 's-', label='Dual Attack',
                linewidth=2, markersize=8, color='#764ba2')
        ax2.plot(target_bits, target_bits, '--', label='Target Security',
                linewidth=2, color='gray', alpha=0.5)
        
        ax2.set_xlabel('Target Security Level (bits)')
        ax2.set_ylabel('Attack Complexity (bits)')
        ax2.set_title('Attack Resistance Analysis')
        ax2.legend()
        ax2.grid(alpha=0.3)
        
        plt.tight_layout()
        output_path = self.output_dir / 'security_analysis.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {output_path}")
        plt.close()
    
    def plot_performance_comparison(self):
        """Plot performance benchmarks."""
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # KEM operations
        security_levels = [128, 192, 256]
        keygen_times = [0.42, 0.68, 0.91]
        encaps_times = [0.53, 0.82, 1.12]
        decaps_times = [0.61, 0.94, 1.28]
        
        ax = axes[0, 0]
        x = np.arange(len(security_levels))
        width = 0.25
        
        ax.bar(x - width, keygen_times, width, label='KeyGen', color='#667eea')
        ax.bar(x, encaps_times, width, label='Encaps', color='#764ba2')
        ax.bar(x + width, decaps_times, width, label='Decaps', color='#f093fb')
        
        ax.set_xlabel('Security Level (bits)')
        ax.set_ylabel('Time (ms)')
        ax.set_title('KEM Performance')
        ax.set_xticks(x)
        ax.set_xticklabels(security_levels)
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        # Signature operations
        sig_keygen = [0.5, 0.8, 1.5]
        sig_sign = [8, 12, 15]
        sig_verify = [1.5, 2.0, 2.5]
        
        ax = axes[0, 1]
        ax.bar(x - width, sig_keygen, width, label='KeyGen', color='#667eea')
        ax.bar(x, sig_sign, width, label='Sign', color='#764ba2')
        ax.bar(x + width, sig_verify, width, label='Verify', color='#f093fb')
        
        ax.set_xlabel('Security Level (bits)')
        ax.set_ylabel('Time (ms)')
        ax.set_title('Signature Performance')
        ax.set_xticks(x)
        ax.set_xticklabels(security_levels)
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        # Size comparison
        pk_sizes = [800, 1184, 1568]
        ct_sizes = [768, 1088, 1568]
        sig_sizes = [2420, 3293, 4595]
        
        ax = axes[1, 0]
        ax.plot(security_levels, pk_sizes, 'o-', label='Public Key',
                linewidth=2, markersize=8, color='#667eea')
        ax.plot(security_levels, ct_sizes, 's-', label='Ciphertext',
                linewidth=2, markersize=8, color='#764ba2')
        
        ax.set_xlabel('Security Level (bits)')
        ax.set_ylabel('Size (bytes)')
        ax.set_title('KEM Sizes')
        ax.legend()
        ax.grid(alpha=0.3)
        
        ax = axes[1, 1]
        ax.plot(security_levels, sig_sizes, 'o-', label='Signature',
                linewidth=2, markersize=8, color='#f093fb')
        
        ax.set_xlabel('Security Level (bits)')
        ax.set_ylabel('Size (bytes)')
        ax.set_title('Signature Sizes')
        ax.legend()
        ax.grid(alpha=0.3)
        
        plt.tight_layout()
        output_path = self.output_dir / 'performance_benchmarks.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {output_path}")
        plt.close()
    
    def plot_aegis_vs_nist(self):
        """Compare AEGIS with NIST standards."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # KEM comparison
        algorithms = ['AEGIS-1024', 'Kyber-1024']
        pk_sizes = [1568, 1568]
        ct_sizes = [1568, 1568]
        
        x = np.arange(len(algorithms))
        width = 0.35
        
        ax1.bar(x - width/2, pk_sizes, width, label='Public Key',
                color='#667eea', alpha=0.8)
        ax1.bar(x + width/2, ct_sizes, width, label='Ciphertext',
                color='#764ba2', alpha=0.8)
        
        ax1.set_ylabel('Size (bytes)')
        ax1.set_title('KEM Size Comparison (256-bit security)')
        ax1.set_xticks(x)
        ax1.set_xticklabels(algorithms)
        ax1.legend()
        ax1.grid(axis='y', alpha=0.3)
        
        # Signature comparison
        sig_algorithms = ['AEGIS-Sig-1024', 'Dilithium-5']
        sig_vk = [2592, 2592]
        sig_size = [4595, 4595]
        
        ax2.bar(x - width/2, sig_vk, width, label='Verification Key',
                color='#667eea', alpha=0.8)
        ax2.bar(x + width/2, sig_size, width, label='Signature',
                color='#f093fb', alpha=0.8)
        
        ax2.set_ylabel('Size (bytes)')
        ax2.set_title('Signature Size Comparison (256-bit security)')
        ax2.set_xticks(x)
        ax2.set_xticklabels(sig_algorithms)
        ax2.legend()
        ax2.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        output_path = self.output_dir / 'aegis_vs_nist.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {output_path}")
        plt.close()
    
    def plot_decryption_failure(self):
        """Plot decryption failure probability."""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        security_levels = [128, 192, 256]
        failure_exponents = [-140, -145, -150]  # Log2 of failure probability
        
        colors = ['#667eea', '#764ba2', '#f093fb']
        
        bars = ax.bar(security_levels, failure_exponents, color=colors, alpha=0.8)
        
        # Add value labels on bars
        for bar, exp in zip(bars, failure_exponents):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height - 5,
                   f'2^{exp}',
                   ha='center', va='top', fontsize=12, fontweight='bold')
        
        ax.set_xlabel('Security Level (bits)')
        ax.set_ylabel('log₂(Failure Probability)')
        ax.set_title('Decryption Failure Probability\n(Lower is better - all negligible)')
        ax.set_xticks(security_levels)
        ax.axhline(y=-128, color='red', linestyle='--', alpha=0.5, 
                  label='Negligible threshold (2^-128)')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        output_path = self.output_dir / 'decryption_failure.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {output_path}")
        plt.close()
    
    def generate_all_plots(self):
        """Generate all visualization plots."""
        print("Generating AEGIS-Lattice visualizations...")
        print()
        
        self.plot_security_levels()
        self.plot_performance_comparison()
        self.plot_aegis_vs_nist()
        self.plot_decryption_failure()
        
        print()
        print(f"✓ All visualizations saved to: {self.output_dir}")
        print()
        print("Generated files:")
        for file in sorted(self.output_dir.glob('*.png')):
            print(f"  - {file.name}")


def main():
    """Main visualization generation."""
    visualizer = AEGISVisualizer(output_dir="./visualizations")
    visualizer.generate_all_plots()


if __name__ == "__main__":
    main()
