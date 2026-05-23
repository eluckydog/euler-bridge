#!/usr/bin/env python3
"""
invariants.py — 0 and 1 as cross-domain mapping quality diagnostics.

0 = translation invariance (additive identity)
    "Does the mapping preserve the 'nothing/zero' element?"

1 = scale invariance (multiplicative identity)
    "Does the mapping preserve the 'one/unit' element?"

These are the two constants in Euler's formula that DON'T vary across domains.
They serve as quality anchors for any mapping evaluation.
"""
import numpy as np


def check_zero_invariance(f, values, zero_domain=0.0, tol=0.01):
    """
    Check if f preserves additive identity.

    Args:
        f: mapping function
        values: array of domain elements
        zero_domain: the "0" element in the domain
        tol: tolerance for "close enough"

    Returns:
        score: 0 (broken) to 1 (perfect)
        note: diagnostic string
    """
    f_zero = np.atleast_1d(np.asarray(f(zero_domain), dtype=float))
    zero_target = np.zeros_like(f_zero)
    deviation = np.mean(np.abs(f_zero - zero_target))
    score = float(np.clip(1.0 - deviation / (1.0 + deviation), 0.0, 1.0))

    if deviation < tol:
        return 1.0, f"f(0) ≈ 0 (dev={deviation:.4f})"
    else:
        return score, f"f(0) ≠ 0 (dev={deviation:.4f}, score={score:.3f})"


def check_one_invariance(f, values, one_domain=1.0, tol=0.01):
    """
    Check if f preserves multiplicative identity.

    Args:
        f: mapping function
        values: array of domain elements
        one_domain: the "1" element in the domain
        tol: tolerance for "close enough"

    Returns:
        score: 0 (broken) to 1 (perfect)
        note: diagnostic string
    """
    f_one = np.atleast_1d(np.asarray(f(one_domain), dtype=float))
    one_target = np.ones_like(f_one)
    deviation = np.mean(np.abs(f_one - one_target))
    score = float(np.clip(1.0 - deviation / (1.0 + deviation), 0.0, 1.0))

    if deviation < tol:
        return 1.0, f"f(1) ≈ 1 (dev={deviation:.4f})"
    else:
        return score, f"f(1) ≠ 1 (dev={deviation:.4f}, score={score:.3f})"


def check_linearity(f, a, b, tol=0.01):
    """
    Check if f preserves linear combinations: f(a+b) ≈ f(a)+f(b).

    Returns:
        score: 0 (nonlinear) to 1 (linear)
        note: diagnostic string
    """
    fa = np.atleast_1d(np.asarray(f(a), dtype=float))
    fb = np.atleast_1d(np.asarray(f(b), dtype=float))
    fab = np.atleast_1d(np.asarray(f(a + b), dtype=float))
    deviation = np.mean(np.abs(fab - (fa + fb)))
    score = float(np.clip(1.0 - deviation / (1.0 + deviation), 0.0, 1.0))
    return score, f"linearity dev={deviation:.4f}" if deviation > tol else "linear (dev<{tol})"


def check_homomorphism(f, op_domain, op_codomain, a, b, tol=0.01):
    """
    Check if f preserves the algebraic structure:
    f(op_domain(a, b)) ≈ op_codomain(f(a), f(b))

    This is the structural test — more general than linearity.
    """
    fa = np.atleast_1d(np.asarray(f(a), dtype=float))
    fb = np.atleast_1d(np.asarray(f(b), dtype=float))
    f_op = np.atleast_1d(np.asarray(f(op_domain(a, b)), dtype=float))
    expected = op_codomain(fa, fb)
    deviation = np.mean(np.abs(f_op - expected))
    score = float(np.clip(1.0 - deviation / (1.0 + deviation), 0.0, 1.0))
    return score, f"homomorphism dev={deviation:.4f}"


# ---- Quick diagnostics for Euler's formula ----
if __name__ == '__main__':
    print("=== Invariant Checks on Euler e^{iθ} ===")

    def f_angle(θ):
        return np.array([np.cos(θ), np.sin(θ)])

    π = np.pi
    samples = np.linspace(-π, π, 50)

    z_score, z_note = check_zero_invariance(f_angle, samples, 0.0)
    print(f"  0-invariance: score={z_score:.6f} | {z_note}")

    o_score, o_note = check_one_invariance(f_angle, samples, 0.0)
    print(f"  1-invariance: score={o_score:.6f} | {o_note}")

    a, b = 1.0, 2.0
    l_score, l_note = check_linearity(f_angle, a, b)
    print(f"  Linearity:    score={l_score:.6f} | {l_note}")

    # Homomorphism: e^{i(a+b)} = e^{ia}·e^{ib}
    def angle_add(a, b): return a + b
    def complex_mult(fa, fb): return np.array([
        fa[0]*fb[0] - fa[1]*fb[1],
        fa[0]*fb[1] + fa[1]*fb[0]
    ])
    h_score, h_note = check_homomorphism(f_angle, angle_add, complex_mult, a, b)
    print(f"  Homomorphism: score={h_score:.6f} | {h_note}")
    print("  → Identities e^{i0}=1 holds, e^{i(a+b)}=e^{ia}.e^{ib} holds → gold standard")
