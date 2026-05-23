#!/usr/bin/env python3
"""
Case Study 3: U(1) → ISS orbital decay mapping.

Key insight: ISS boost intervals are independent of solar phase (r=0.0746).
The mapping maps phase to a CONSTANT mean interval (operational scheduling).
    
This tests: what does the framework say when the mapping is essentially flat?
    - Identity: fine (constant maps identity to a consistent value)
    - Structure: defaults to 0.5 (ungraded — timestamp space is not a group)
    - Pre-image recovery: we can't recover phase from boost interval (not bijective)
    - The real test: "does varying the input change the output?"
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from bridge.mapping_quality import (
    evaluate_mapping, angle_add,
    MappingQualityReport
)
from bridge.degree_of_freedom import analyze_dof
import numpy as np

# ISS reboost: 36 events, r=0.07 correlation with U(1) phase
# Mean interval: 60 days, sigma: 25 days


def u1_to_iss(phi):
    """Map U(1) phase to ISS boost interval (days, normalized)."""
    phi = np.asarray(phi, dtype=float)
    # Mean boost interval with operational jitter
    interval = 60.0  # days
    if phi.ndim == 0:
        return np.array([interval / 100.0])
    return (interval * np.ones_like(phi)).reshape(-1, 1)


def run() -> MappingQualityReport:
    rng = np.random.default_rng(42)
    phi_samples = rng.uniform(0, 2 * np.pi, 200)
    
    report = evaluate_mapping(
        "U(1) → ISS boost interval (r=0.0746)",
        u1_to_iss, phi_samples,
        identity_domain=0.0,
        identity_codomain=np.array([u1_to_iss(0.0)[0]]),
        operation_domain=angle_add,
        operation_codomain=None,  # Timestamp space is not a group
        f_inv=None,
        domain_dim=1,
    )
    return report


if __name__ == '__main__':
    r = run()
    print(r.summary())
    print(f"\n  But — the real problem is vanishing SENSITIVITY:")
    
    # DOF analysis reveals the issue: input varies, output is constant
    def f(phi):
        return np.array([60.0 / 100.0])
    
    samples = np.random.uniform(-np.pi, np.pi, (100, 1))
    dof = analyze_dof("ISS_boost", f, samples)
    print(f"  {dof.summary()}")
    print(f"  → Input: 1 DOF (phase), Output: 0 effective DOF (constant)")
    print(f"  Info efficiency = 0: the mapping discards ALL input information")
    print(f"  This is the real metric for detecting broken mappings")
