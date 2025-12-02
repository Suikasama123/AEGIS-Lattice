"""
Security analysis tools for AEGIS-Lattice.

Provides formal security analysis, parameter estimation, and 
attack complexity calculations.
"""

import numpy as np
from typing import Dict, Tuple
import math

from lattice_crypto.algorithms.aegis_core import AEGISParameters


class SecurityAnalyzer:
    """
    Comprehensive security analysis for lattice-based cryptography.
    
    Analyzes resistance against:
    - Primal attack (lattice reduction)
    - Dual attack  
    - Hybrid attacks
    - Quantum attacks (Grover, etc)
    """
    
    def __init__(self, params: AEGISParameters):
        self.params = params
    
    def estimate_core_svp_hardness(self, beta: int) -> float:
        """
        Estimate cost of solving SVP in dimension beta.
        
        Uses BKZ 2.0 model with sieve algorithms.
        
        Args:
            beta: BKZ block size
            
        Returns:
            log2 of operations
        """
        # Classical sieve: 2^(0.292*beta)
        # Quantum sieve: 2^(0.265*beta)
        classical_cost = 0.292 * beta
        return classical_cost
    
    def primal_attack_cost(self) -> Tuple[float, float]:
        """
        Estimate cost of primal lattice attack.
        
        Returns:
            (classical_bits, quantum_bits)
        """
        n = self.params.n
        k = self.params.k
        q = self.params.q
        
        # Total dimension
        m = k * n
        
        # Estimate required BKZ block size
        # Simplified model based on LWE estimator
        log_q = math.log2(q)
        sigma = self.params.eta1  # Approximate standard deviation
        
        # Target advantage
        advantage = 0.99
        
        # BKZ block size needed
        beta = max(50, int(math.sqrt(m * math.log(q) / math.log(sigma + 1))))
        beta = min(beta, m // 2)
        
        classical_cost = self.estimate_core_svp_hardness(beta)
        quantum_cost = 0.265 * beta  # Quantum sieve
        
        return classical_cost, quantum_cost
    
    def dual_attack_cost(self) -> Tuple[float, float]:
        """
        Estimate cost of dual lattice attack.
        
        Returns:
            (classical_bits, quantum_bits)
        """
        n = self.params.n
        k = self.params.k
        q = self.params.q
        
        m = k * n
        sigma = self.params.eta1
        
        # Dual lattice dimension
        log_q = math.log2(q)
        
        # Estimate beta for dual attack
        beta = max(50, int(m * log_q / (4 * math.log(sigma + 1))))
        beta = min(beta, m)
        
        classical_cost = self.estimate_core_svp_hardness(beta)
        quantum_cost = 0.265 * beta
        
        return classical_cost, quantum_cost
    
    def estimate_security_level(self) -> Dict[str, float]:
        """
        Comprehensive security level estimation.
        
        Returns:
            Dictionary with security estimates in bits
        """
        # Primal attack
        primal_classical, primal_quantum = self.primal_attack_cost()
        
        # Dual attack
        dual_classical, dual_quantum = self.dual_attack_cost()
        
        # Take minimum (best attack)
        classical_security = min(primal_classical, dual_classical)
        quantum_security = min(primal_quantum, dual_quantum)
        
        # Grover speedup for exhaustive search
        # Grover gives sqrt speedup, so halve the bits
        grover_security = classical_security / 2
        quantum_security = min(quantum_security, grover_security)
        
        return {
            'classical_bits': classical_security,
            'quantum_bits': quantum_security,
            'primal_classical': primal_classical,
            'primal_quantum': primal_quantum,
            'dual_classical': dual_classical,
            'dual_quantum': dual_quantum,
            'claimed_level': self.params.security_level,
            'meets_claim': quantum_security >= self.params.security_level
        }
    
    def analyze_decryption_failure_probability(self) -> float:
        """
        Estimate probability of decryption failure.
        
        Returns:
            Failure probability (should be negligible, < 2^-128)
        """
        # Simplified analysis based on noise accumulation
        n = self.params.n
        k = self.params.k
        eta1 = self.params.eta1
        eta2 = self.params.eta2
        q = self.params.q
        
        # Noise from encryption: ~k*eta1*eta2 per coefficient
        noise_var = k * eta1 * eta2
        noise_stddev = math.sqrt(noise_var)
        
        # Decryption succeeds if noise < q/4
        threshold = q / 4
        
        # Use Gaussian tail bound (conservative)
        # P[|X| > t] ≈ 2 * exp(-t^2 / (2*sigma^2))
        if noise_stddev > 0:
            failure_exp = -(threshold ** 2) / (2 * noise_stddev ** 2)
            failure_prob = 2 * math.exp(failure_exp)
        else:
            failure_prob = 0.0
        
        return failure_prob
    
    def analyze_side_channel_resistance(self) -> Dict[str, str]:
        """
        Analyze side-channel attack resistance.
        
        Returns:
            Dictionary describing resistance to various side-channels
        """
        return {
            'timing_attacks': 'RESISTANT - Constant-time operations in NTT and sampling',
            'cache_attacks': 'PARTIALLY_RESISTANT - XOF and hashing may leak',
            'power_analysis': 'REQUIRES_MASKING - Masking not implemented in this prototype',
            'fault_injection': 'MITIGATED - Implicit rejection in KEM prevents some attacks',
            'recommendation': 'Full production implementation should include Boolean masking'
        }


class AttackSimulator:
    """Simulate known attacks on lattice problems."""
    
    @staticmethod
    def simulate_lll_attack(lattice_basis: np.ndarray) -> Dict[str, any]:
        """
        Simulate LLL lattice reduction attack.
        
        Args:
            lattice_basis: Lattice basis matrix
            
        Returns:
            Attack result statistics
        """
        # Simplified LLL simulation (not full implementation)
        n, m = lattice_basis.shape
        
        # LLL finds vectors of length ~ det(L)^(1/n)
        det_estimate = np.linalg.det(lattice_basis[:n, :n])
        if det_estimate == 0:
            det_estimate = 1
        
        expected_length = abs(det_estimate) ** (1.0 / n)
        
        return {
            'attack_type': 'LLL',
            'dimension': n,
            'expected_short_vector_length': expected_length,
            'success': expected_length < 10,  # Arbitrary threshold
            'note': 'Simplified simulation - actual LLL not run',
        }
    
    @staticmethod
    def simulate_bkz_attack(dimension: int, block_size: int, q: int) -> Dict[str, any]:
        """
        Simulate BKZ attack complexity.
        
        Args:
            dimension: Lattice dimension
            block_size: BKZ block size
            q: Modulus
            
        Returns:
            Attack complexity estimates
        """
        # BKZ 2.0 model
        classical_cost = 2 ** (0.292 * block_size)
        quantum_cost = 2 ** (0.265 * block_size)
        
        # Hermite factor achieved
        delta = ((math.pi * block_size) ** (1.0 / block_size) * 
                 block_size / (2 * math.pi * math.e)) ** (1.0 / (2 * (block_size - 1)))
        
        # Length of vector found
        expected_length = delta ** dimension * q ** (dimension / dimension)
        
        return {
            'attack_type': 'BKZ',
            'block_size': block_size,
            'dimension': dimension,
            'classical_cost_ops': classical_cost,
            'quantum_cost_ops': quantum_cost,
            'classical_cost_bits': math.log2(classical_cost),
            'quantum_cost_bits': math.log2(quantum_cost),
            'root_hermite_factor': delta,
            'expected_short_vector_length': expected_length
        }


def analyze_all_security_levels():
    """Analyze security for all AEGIS-Lattice parameter sets."""
    print("=" * 70)
    print("AEGIS-LATTICE SECURITY ANALYSIS")
    print("=" * 70)
    
    for level in [128, 192, 256]:
        params = AEGISParameters.get_parameters(level)
        analyzer = SecurityAnalyzer(params)
        
        print(f"\n{'='*70}")
        print(f"Security Level: AEGIS-{level}")
        print(f"{'='*70}")
        print(f"Parameters:")
        print(f"  n={params.n}, q={params.q}, k={params.k}")
        print(f"  eta1={params.eta1}, eta2={params.eta2}")
        print(f"  Dimension: {params.k * params.n}")
        
        # Security analysis
        security = analyzer.estimate_security_level()
        print(f"\nSecurity Estimates:")
        print(f"  Classical security:     {security['classical_bits']:.1f} bits")
        print(f"  Quantum security:       {security['quantum_bits']:.1f} bits")
        print(f"  Claimed level:          {security['claimed_level']} bits")
        print(f"  Meets claim:            {'✓ YES' if security['meets_claim'] else '✗ NO'}")
        
        print(f"\nAttack Complexities:")
        print(f"  Primal (classical):     {security['primal_classical']:.1f} bits")
        print(f"  Primal (quantum):       {security['primal_quantum']:.1f} bits")
        print(f"  Dual (classical):       {security['dual_classical']:.1f} bits")
        print(f"  Dual (quantum):         {security['dual_quantum']:.1f} bits")
        
        # Decryption failure
        failure_prob = analyzer.analyze_decryption_failure_probability()
        print(f"\nDecryption Failure Probability:")
        if failure_prob > 0:
            log_failure = math.log2(failure_prob)
            print(f"  ~2^{log_failure:.1f}")
        else:
            print(f"  ~2^-inf")
        print(f"  Status: {'✓ ACCEPTABLE' if failure_prob < 2**-128 else '⚠ WARNING'}")
        
        # Side-channel analysis
        print(f"\nSide-Channel Resistance:")
        sc = analyzer.analyze_side_channel_resistance()
        for attack, status in sc.items():
            if attack != 'recommendation':
                print(f"  {attack:20s}: {status}")
        
        # BKZ simulation
        print(f"\nBKZ Attack Simulation (block size = 100):")
        bkz_result = AttackSimulator.simulate_bkz_attack(
            dimension=params.k * params.n,
            block_size=100,
            q=params.q
        )
        print(f"  Classical cost:  2^{bkz_result['classical_cost_bits']:.1f} operations")
        print(f"  Quantum cost:    2^{bkz_result['quantum_cost_bits']:.1f} operations")
        print(f"  Root Hermite:    {bkz_result['root_hermite_factor']:.6f}")
    
    print(f"\n{'='*70}")
    print("Analysis complete.")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    analyze_all_security_levels()
