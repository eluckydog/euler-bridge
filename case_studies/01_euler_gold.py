#!/usr/bin/env python3
"""
Case Study 1: Euler's formula — the gold standard for mapping quality.

This validates the mapping_quality.py framework against the one mapping
that is known to be a perfect isomorphism: e^{iθ} = cosθ + i sinθ.

Expected: all scores ≈ 1.0
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from bridge.mapping_quality import (
    evaluate_mapping, euler_map, euler_inv, angle_add, u1_multiply,
    MappingQualityReport
)
import numpy as np


def run() -> MappingQualityReport:
    theta = np.linspace(-np.pi, np.pi, 500)
    
    report = evaluate_mapping(
        "Euler e^{iθ}=cos+isin (gold standard)",
        euler_map, theta,
        identity_domain=0.0,
        identity_codomain=np.array([1.0, 0.0]),
        operation_domain=angle_add,
        operation_codomain=u1_multiply,
        f_inv=euler_inv,
        domain_dim=1,
    )
    return report


if __name__ == '__main__':
    r = run()
    print(r.summary())
    
    # Assertions
    assert r.zero_score > 0.999, f"Identity broken: {r.zero_score}"
    assert r.one_score > 0.999, f"Structure broken: {r.one_score}"
    assert r.dof_info_efficiency > 0.999, f"DOF broken: {r.dof_info_efficiency}"
    assert r.pre_image_recovery > 0.999, f"Recovery broken: {r.pre_image_recovery}"
    print("  ✅ All assertions passed — Euler maintains gold standard")
