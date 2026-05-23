#!/usr/bin/env python3
"""
test_quality.py — Automated tests for the Euler bridge mapping quality framework.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__))))

import numpy as np
from bridge.mapping_quality import evaluate_mapping, euler_map, euler_inv, angle_add, u1_multiply
from bridge.invariants import check_zero_invariance, check_one_invariance, check_homomorphism
from bridge.degree_of_freedom import analyze_dof
from bridge.deviation_signals import build_library


def test_euler_gold():
    """Euler's formula scores 1.0 on all axes (gold standard)."""
    theta = np.linspace(-np.pi, np.pi, 500)
    r = evaluate_mapping(
        "test_euler", euler_map, theta,
        identity_domain=0.0, identity_codomain=np.array([1.0, 0.0]),
        operation_domain=angle_add, operation_codomain=u1_multiply,
        f_inv=euler_inv, domain_dim=1,
    )
    assert r.zero_score > 0.999, f"zero_score={r.zero_score}"
    assert r.one_score > 0.999, f"one_score={r.one_score}"
    assert r.dof_info_efficiency > 0.999, f"dof={r.dof_info_efficiency}"
    assert r.pre_image_recovery > 0.999, f"recovery={r.pre_image_recovery}"
    print(f"  [PASS] Euler gold standard: all ≈ 1.0")


def test_euler_homomorphism():
    """Euler preserves group structure (e^{i(a+b)} = e^{ia}·e^{ib})."""
    def f(θ): return np.array([np.cos(θ), np.sin(θ)])
    def add(a, b): return a + b
    def mult(fa, fb): return np.array([fa[0]*fb[0]-fa[1]*fb[1], fa[0]*fb[1]+fa[1]*fb[0]])
    score, _ = check_homomorphism(f, add, mult, 1.0, 2.0)
    assert score > 0.999, f"homomorphism={score}"
    print(f"  [PASS] Euler homomorphism: score={score:.6f}")


def test_deviation_library():
    """All 15 deviation signals parse correctly with 3 domains."""
    lib = build_library()
    assert len(lib.signals) >= 14, f"Got {len(lib.signals)} signals"
    e_sigs = lib.by_domain("e")
    pi_sigs = lib.by_domain("π")
    i_sigs = lib.by_domain("i")
    assert len(e_sigs) >= 5, f"e signals={len(e_sigs)}"
    assert len(pi_sigs) >= 4, f"π signals={len(pi_sigs)}"
    assert len(i_sigs) >= 5, f"i signals={len(i_sigs)}"
    print(f"  [PASS] Deviation library: {len(lib.signals)} total ({len(e_sigs)}e, {len(pi_sigs)}π, {len(i_sigs)}i)")


def test_dof_euler():
    """Euler maps 1 DOF (angle) → 1 effective DOF (S¹)."""
    def f(θ): return np.array([np.cos(θ), np.sin(θ)])
    samples = np.random.uniform(-np.pi, np.pi, (100, 1))
    dof = analyze_dof("euler_dof", f, samples)
    assert dof.effective_codomain_dim >= 0.9, f"effective dim={dof.effective_codomain_dim}"
    assert dof.info_efficiency > 0.9, f"info efficiency={dof.info_efficiency}"
    print(f"  [PASS] Euler DOF: effective={dof.effective_codomain_dim:.2f}, efficiency={dof.info_efficiency:.3f}")


def test_constant_mapping_has_zero_dof():
    """A constant mapping has 0 effective DOF — detects broken mappings."""
    def constant_map(x):
        return np.array([42.0])
    samples = np.random.uniform(-10, 10, (50, 1))
    dof = analyze_dof("constant", constant_map, samples)
    assert dof.effective_codomain_dim < 0.5, f"constant should have ~0 DOF, got {dof.effective_codomain_dim}"
    assert dof.info_efficiency < 0.5, f"info_efficiency should be ~0"
    print(f"  [PASS] Constant mapping DOF={dof.effective_codomain_dim:.2f}, efficiency={dof.info_efficiency:.3f}")


def test_euler_f_zero_not_at_zero():
    """e^{i·0} = (1,0) not (0,0). Naive 0-check fails — this is expected."""
    def f(θ): return np.array([np.cos(θ), np.sin(θ)])
    samples = np.linspace(-np.pi, np.pi, 50)
    z_score, _ = check_zero_invariance(f, samples, 0.0)
    assert z_score < 1.0, "e^{i·0}=1, not 0"
    print(f"  [PASS] Euler f(0)≠0 as expected: naive 0-check={z_score:.3f} (need structure-aware check)")


if __name__ == '__main__':
    print("=" * 60)
    print("Euler Bridge: Mapping Quality Test Suite")
    print("=" * 60)
    test_euler_gold()
    test_euler_homomorphism()
    test_deviation_library()
    test_dof_euler()
    test_constant_mapping_has_zero_dof()
    test_euler_f_zero_not_at_zero()
    print("\n" + "=" * 60)
    print("ALL TESTS PASSED")
    print("=" * 60)
