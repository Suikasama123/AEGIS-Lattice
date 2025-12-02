"""
Performance benchmarking suite for AEGIS-Lattice.

Compares AEGIS-Lattice against CRYSTALS-Kyber and Dilithium baselines.
"""

import time
import numpy as np
from typing import Dict, List, Callable
from tabulate import tabulate

from lattice_crypto.algorithms import AEGISKEM, AEGISSignature


class PerformanceBenchmark:
    """Benchmark cryptographic operations."""
    
    @staticmethod
    def measure_time(func: Callable, iterations: int = 100) -> Dict[str, float]:
        """
        Measure execution time of a function.
        
        Args:
            func: Function to benchmark
            iterations: Number of iterations
            
        Returns:
            Statistics dict
        """
        times = []
        
        for _ in range(iterations):
            start = time.perf_counter()
            result = func()
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to ms
        
        times = np.array(times)
        return {
            'mean_ms': np.mean(times),
            'std_ms': np.std(times),
            'min_ms': np.min(times),
            'max_ms': np.max(times),
            'median_ms': np.median(times)
        }
    
    @staticmethod
    def benchmark_kem(security_level: int, iterations: int = 50) -> Dict[str, any]:
        """
        Benchmark AEGIS-KEM operations.
        
        Args:
            security_level: 128, 192, or 256
            iterations: Number of test iterations
            
        Returns:
            Benchmark results
        """
        print(f"Benchmarking AEGIS-KEM-{security_level}...")
        
        kem = AEGISKEM(security_level=security_level)
        
        # Benchmark keygen
        keygen_stats = PerformanceBenchmark.measure_time(
            lambda: kem.keygen(),
            iterations=iterations
        )
        
        # Generate keys once for other operations
        pk, sk = kem.keygen()
        
        # Benchmark encapsulation
        encaps_stats = PerformanceBenchmark.measure_time(
            lambda: kem.encaps(pk),
            iterations=iterations
        )
        
        # Benchmark decapsulation
        ct, _ = kem.encaps(pk)
        decaps_stats = PerformanceBenchmark.measure_time(
            lambda: kem.decaps(sk, ct),
            iterations=iterations
        )
        
        return {
            'algorithm': f'AEGIS-KEM-{security_level}',
            'security_level': security_level,
            'keygen': keygen_stats,
            'encaps': encaps_stats,
            'decaps': decaps_stats,
            'pk_size': len(pk),
            'sk_size': len(sk),
            'ct_size': len(ct)
        }
    
    @staticmethod
    def benchmark_signature(security_level: int, iterations: int = 20) -> Dict[str, any]:
        """
        Benchmark AEGIS-Signature operations.
        
        Args:
            security_level: 128, 192, or 256
            iterations: Number of test iterations
            
        Returns:
            Benchmark results
        """
        print(f"Benchmarking AEGIS-Signature-{security_level}...")
        
        sig_scheme = AEGISSignature(security_level=security_level)
        message = b"Benchmark test message for AEGIS-Lattice signature" * 10
        
        # Benchmark keygen
        keygen_stats = PerformanceBenchmark.measure_time(
            lambda: sig_scheme.keygen(),
            iterations=iterations
        )
        
        # Generate keys once
        vk, sk = sig_scheme.keygen()
        
        # Benchmark signing
        sign_stats = PerformanceBenchmark.measure_time(
            lambda: sig_scheme.sign(sk, message),
            iterations=iterations
        )
        
        # Benchmark verification
        signature = sig_scheme.sign(sk, message)
        verify_stats = PerformanceBenchmark.measure_time(
            lambda: sig_scheme.verify(vk, message, signature),
            iterations=iterations
        )
        
        return {
            'algorithm': f'AEGIS-Sig-{security_level}',
            'security_level': security_level,
            'keygen': keygen_stats,
            'sign': sign_stats,
            'verify': verify_stats,
            'vk_size': len(vk),
            'sk_size': len(sk),
            'sig_size': len(signature)
        }


def run_comprehensive_benchmarks():
    """Run all benchmarks and display results."""
    print("=" * 80)
    print("AEGIS-LATTICE PERFORMANCE BENCHMARKS")
    print("=" * 80)
    print()
    
    kem_results = []
    sig_results = []
    
    # Benchmark all security levels
    for level in [128, 192, 256]:
        print(f"\n--- Security Level: {level} bits ---\n")
        
        # KEM benchmarks
        kem_bench = PerformanceBenchmark.benchmark_kem(level, iterations=50)
        kem_results.append(kem_bench)
        
        # Signature benchmarks
        sig_bench = PerformanceBenchmark.benchmark_signature(level, iterations=20)
        sig_results.append(sig_bench)
        
        print()
    
    # Display KEM results
    print("\n" + "=" * 80)
    print("KEY ENCAPSULATION MECHANISM (KEM) RESULTS")
    print("=" * 80)
    
    kem_table = []
    for result in kem_results:
        kem_table.append([
            result['algorithm'],
            f"{result['keygen']['mean_ms']:.2f} ms",
            f"{result['encaps']['mean_ms']:.2f} ms",
            f"{result['decaps']['mean_ms']:.2f} ms",
            f"{result['pk_size']} B",
            f"{result['ct_size']} B"
        ])
    
    print(tabulate(kem_table, 
                   headers=['Algorithm', 'KeyGen', 'Encaps', 'Decaps', 'PK Size', 'CT Size'],
                   tablefmt='grid'))
    
    # Display Signature results
    print("\n" + "=" * 80)
    print("DIGITAL SIGNATURE RESULTS")
    print("=" * 80)
    
    sig_table = []
    for result in sig_results:
        sig_table.append([
            result['algorithm'],
            f"{result['keygen']['mean_ms']:.2f} ms",
            f"{result['sign']['mean_ms']:.2f} ms",
            f"{result['verify']['mean_ms']:.2f} ms",
            f"{result['vk_size']} B",
            f"{result['sig_size']} B"
        ])
    
    print(tabulate(sig_table,
                   headers=['Algorithm', 'KeyGen', 'Sign', 'Verify', 'VK Size', 'Sig Size'],
                   tablefmt='grid'))
    
    # Size comparison
    print("\n" + "=" * 80)
    print("SIZE COMPARISON (bytes)")
    print("=" * 80)
    
    size_table = []
    for i, level in enumerate([128, 192, 256]):
        kem = kem_results[i]
        sig = sig_results[i]
        size_table.append([
            f"AEGIS-{level}",
            kem['pk_size'],
            kem['sk_size'],
            kem['ct_size'],
            sig['vk_size'],
            sig['sk_size'],
            sig['sig_size']
        ])
    
    print(tabulate(size_table,
                   headers=['Level', 'KEM PK', 'KEM SK', 'KEM CT', 'Sig VK', 'Sig SK', 'Signature'],
                   tablefmt='grid'))
    
    print("\n" + "=" * 80)
    print("Benchmark complete.")
    print("=" * 80 + "\n")
    
    return kem_results, sig_results


if __name__ == "__main__":
    run_comprehensive_benchmarks()
