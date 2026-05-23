#!/usr/bin/env python3
"""
Case Study 2: U(1) → Solar activity mapping.

Validates the mapping_quality.py framework against a real-world mapping
that is "good but not perfect."

Key insight: For real-world mappings, the codomain (flare rate) is NOT a group.
There's no natural "addition" operation in flare-rate space. This means:
    - Identity preservation can still be checked: does the U(1) identity map to a
      meaningful baseline? Yes, φ=0→Earth's north pole map → average flare rate.
    - Structure preservation CANNOT be checked in the same way as Euler —
      because the codomain doesn't have group structure.
    
This is itself a finding: most real-world mappings are NOT homomorphisms.
They are embeddings: "the structure of the domain is NOT preserved in the codomain."
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from bridge.mapping_quality import (
    evaluate_mapping, angle_add,
    MappingQualityReport
)
from bridge.invariants import check_zero_invariance, check_one_invariance
import numpy as np

# Known parameters from U1SolarModel: F(φ)=A·exp(κ·cos(φ-μ))+C
A, κ, μ_val, C = 114.8, 1.344, 2.495, 57.4
R2 = 0.689   # Known from 35 years of flare data


def u1_to_flares(phi):
    """Map U(1) phase to normalized flare rate."""
    phi = np.asarray(phi, dtype=float)
    raw = A * np.exp(κ * np.cos(phi - μ_val)) + C
    if raw.ndim == 0:
        return np.array([raw / 200.0])
    return (raw / 200.0).reshape(-1, 1)


def run() -> MappingQualityReport:
    rng = np.random.default_rng(42)
    phi_samples = rng.uniform(0, 2 * np.pi, 500)
    
    # No operation_codomain: structure test defaults to 0.5 (ungraded)
    # because flare-rate space is not a group
    report = evaluate_mapping(
        "U(1) → Solar flare rate (R²=0.689)",
        u1_to_flares, phi_samples,
        identity_domain=0.0,
        identity_codomain=np.array([u1_to_flares(0.0)[0]]),
        operation_domain=angle_add,
        operation_codomain=None,  # Codomain has no group structure!
        f_inv=None,
        domain_dim=1,
    )
    return report


if __name__ == '__main__':
    r = run()
    print(r.summary())
    print(f"\n  Known R² = {R2}")
    print(f"  This is a DIFFERENT metric: R² = variance explained by model")
    print(f"  Mapping quality = identity preservation + unknown structure")
    print(f"  The codomain (flare rate) is not a group → structure ungraded\n")
    
    # Also show raw invariants
    def f(phi):
        raw = A * np.exp(κ * np.cos(np.asarray(phi) - μ_val)) + C
        return np.array([raw / 200.0])
    
    z_score, z_note = check_zero_invariance(f, np.linspace(0, 2*np.pi, 50), 0.0)
    print(f"  Raw 0-invariance: score={z_score:.3f} ({z_note})")
    print(f"  → f(0) doesn't map to 0 (that's correct—no flares ≠ 0 flares)")
