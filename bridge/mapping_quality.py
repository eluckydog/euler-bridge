#!/usr/bin/env python3
"""
mapping_quality.py — Cross-domain mapping quality evaluator.

Core insight:
    Euler's formula e^{iθ}=cosθ+isinθ is the gold standard for mapping quality.
    It perfectly preserves the two fundamental invariants:
    
    0-invariance (identity preservation):
        The identity element of domain → identity element of codomain.
        For Euler: θ=0 (group identity) → (1,0) (U(1) identity). ✓
    
    1-invariance (structure preservation):
        The operation in domain → the operation in codomain.
        For Euler: e^{i(θ+φ)} = e^{iθ}·e^{iφ}. ✓

Quadrant output:
    (0_score, 1_score) ∈ [0,1] × [0,1]
    Top-right = strong isomorphism (Euler scores 1.0, 1.0)
    Bottom-left = weak/no mapping
"""
from dataclasses import dataclass
from typing import Callable, Optional
import numpy as np


@dataclass
class MappingQualityReport:
    """Report for a single cross-domain mapping evaluation."""
    name: str
    zero_score: float        # Identity preservation [0, 1]
    one_score: float          # Operation/structure preservation [0, 1]
    dof_info_efficiency: float  # DOF preservation [0, 1]
    pre_image_recovery: float   # Invertibility [0, 1]
    n_samples: int
    notes: list[str]

    @property
    def quadrant(self) -> str:
        if self.zero_score >= 0.7 and self.one_score >= 0.7:
            return "Q1: Strong isomorphism"
        elif self.zero_score >= 0.7:
            return "Q2: Identity-preserving, structure-breaking"
        elif self.one_score >= 0.7:
            return "Q3: Structure-preserving, identity-breaking"
        else:
            return "Q4: Weak mapping"

    @property
    def overall(self) -> float:
        return (self.zero_score * self.one_score *
                self.dof_info_efficiency * self.pre_image_recovery) ** 0.25

    def summary(self) -> str:
        return (
            f"[{self.name}]\n"
            f"  Quadrant:           {self.quadrant}\n"
            f"  0-score (identity): {self.zero_score:.4f}\n"
            f"  1-score (structure): {self.one_score:.4f}\n"
            f"  DOF efficiency:     {self.dof_info_efficiency:.4f}\n"
            f"  Pre-image recovery: {self.pre_image_recovery:.4f}\n"
            f"  Overall:            {self.overall:.4f}\n"
            f"  Notes:              {'; '.join(self.notes)}"
        )


def evaluate_mapping(
    name: str,
    f: Callable,
    samples: np.ndarray,
    # --- For 0-check (identity) ---
    identity_domain: float = 0.0,
    identity_codomain=None,
    # --- For 1-check (structure) ---
    operation_domain: Optional[Callable] = None,
    operation_codomain: Optional[Callable] = None,
    # --- For pre-image recovery ---
    f_inv: Optional[Callable] = None,
    # --- For DOF analysis ---
    domain_dim: int = 1,
) -> MappingQualityReport:
    """
    Evaluate the quality of a mapping f: domain → codomain.
    
    Parameters
    ----------
    name : str
    f : callable
        The mapping function.
    samples : np.ndarray
        Sample points from the domain. Can be 1D or 2D.
    identity_domain : float or array
        The identity element in the domain.
    identity_codomain : array or None
        The expected identity element in the codomain.
        If None, defaults to zeros_like(f(identity_domain)).
    operation_domain : callable or None
        Binary operation in domain: op(a, b).
    operation_codomain : callable or None
        Binary operation in codomain: op(fa, fb).
    f_inv : callable or None
        Inverse mapping from codomain → domain.
    domain_dim : int
        Degrees of freedom in domain.
    """
    notes = []
    _samples = np.atleast_1d(np.asarray(samples, dtype=float))
    n = len(_samples)

    # ---- 0-score: Identity preservation ----
    f_id = np.atleast_1d(np.asarray(f(identity_domain), dtype=float))
    if identity_codomain is None:
        identity_codomain = np.zeros_like(f_id)
    else:
        identity_codomain = np.atleast_1d(np.asarray(identity_codomain, dtype=float))
    
    id_deviation = float(np.mean(np.abs(f_id - identity_codomain)))
    zero_score = float(np.clip(1.0 - id_deviation / (1.0 + id_deviation), 0.0, 1.0))
    if zero_score < 0.999:
        notes.append(f"Identity deviation={id_deviation:.4f} (score={zero_score:.3f})")

    # ---- 1-score: Structure preservation (operation) ----
    one_score = 0.5  # Default if no operation provided
    if operation_domain is not None and operation_codomain is not None:
        rng = np.random.default_rng(42)
        n_pairs = min(200, n * 2)
        a_vals = _samples[rng.integers(0, n, size=n_pairs)]
        b_vals = _samples[rng.integers(0, n, size=n_pairs)]
        
        deviations = []
        for a, b in zip(a_vals, b_vals):
            fa = np.atleast_1d(np.asarray(f(a), dtype=float))
            fb = np.atleast_1d(np.asarray(f(b), dtype=float))
            f_op_domain = np.atleast_1d(np.asarray(f(operation_domain(a, b)), dtype=float))
            expected = operation_codomain(fa, fb)
            dev = float(np.mean(np.abs(f_op_domain - expected)))
            deviations.append(dev)
        
        avg_dev = float(np.mean(deviations)) if deviations else 0.0
        one_score = float(np.clip(1.0 - avg_dev / (1.0 + avg_dev), 0.0, 1.0))
        if one_score < 0.999:
            notes.append(f"Structure deviation={avg_dev:.4f} (score={one_score:.3f})")

    # ---- DOF analysis ----
    codomain_samples = []
    for x in _samples:
        fx = np.atleast_1d(np.asarray(f(x), dtype=float))
        codomain_samples.append(fx)
    codomain_arr = np.array(codomain_samples)
    codomain_dim = codomain_arr.shape[1]
    
    # Effective dimension via SVD
    centered = codomain_arr - codomain_arr.mean(axis=0)
    U, S, Vt = np.linalg.svd(centered, full_matrices=False)
    total_var = np.sum(S**2) + 1e-30
    cum_var = np.cumsum(S**2) / total_var
    effective_dim = int(np.sum(cum_var < 0.95)) + 1
    dof_efficiency = float(np.clip(min(effective_dim, domain_dim) / max(domain_dim, 1), 0.0, 1.0))
    if dof_efficiency < 0.999:
        notes.append(f"DOF: domain={domain_dim}, effective_codomain={effective_dim}")

    # ---- Pre-image recovery ----
    pre_img_score = 0.0
    if f_inv is not None:
        errors = []
        for x in _samples[:min(100, n)]:
            x_arr = np.atleast_1d(np.asarray(x, dtype=float))
            fx = np.atleast_1d(np.asarray(f(x), dtype=float))
            x_rec = np.atleast_1d(np.asarray(f_inv(fx), dtype=float))
            if x_arr.shape == x_rec.shape:
                err = float(np.mean(np.abs(x_rec - x_arr)))
                errors.append(err)
        if errors:
            avg_err = float(np.mean(errors))
            pre_img_score = float(np.clip(1.0 - avg_err / (1.0 + avg_err), 0.0, 1.0))
            notes.append(f"Recovery error={avg_err:.4f}" if avg_err > 0.01 else "Recovery OK")
    else:
        pre_img_score = 0.0
        notes.append("No inverse provided")

    return MappingQualityReport(
        name=name,
        zero_score=zero_score,
        one_score=one_score,
        dof_info_efficiency=dof_efficiency,
        pre_image_recovery=pre_img_score,
        n_samples=n,
        notes=notes,
    )


# ============================================================
# Gold standard: Euler's formula e^{iθ} = cosθ + i sinθ
# ============================================================

def euler_map(theta):
    """e^{iθ} → (cosθ, sinθ)"""
    theta = np.asarray(theta, dtype=float)
    if theta.ndim == 0:
        return np.array([np.cos(theta), np.sin(theta)])
    return np.column_stack([np.cos(theta), np.sin(theta)])


def euler_inv(z):
    """(cosθ, sinθ) → θ via atan2"""
    z = np.asarray(z, dtype=float)
    if z.ndim == 1:
        return np.arctan2(z[1], z[0])
    return np.arctan2(z[:, 1], z[:, 0])


def angle_add(a, b): return a + b


def u1_multiply(fa, fb):
    """Multiply two U(1) elements: (c1,s1)·(c2,s2) = (c1c2-s1s2, c1s2+c2s1)"""
    fa = np.asarray(fa, dtype=float)
    fb = np.asarray(fb, dtype=float)
    if fa.ndim == 1:
        return np.array([fa[0]*fb[0] - fa[1]*fb[1], fa[0]*fb[1] + fa[1]*fb[0]])
    return np.column_stack([
        fa[:, 0]*fb[:, 0] - fa[:, 1]*fb[:, 1],
        fa[:, 0]*fb[:, 1] + fa[:, 1]*fb[:, 0]
    ])


if __name__ == '__main__':
    # Euler: the gold standard
    rng = np.random.default_rng(42)
    theta = np.linspace(-np.pi, np.pi, 200)
    
    report = evaluate_mapping(
        "Euler e^{iθ}=cos+isin",
        euler_map, theta,
        identity_domain=0.0,
        identity_codomain=np.array([1.0, 0.0]),  # e^{i·0}=1, not 0!
        operation_domain=angle_add,
        operation_codomain=u1_multiply,
        f_inv=euler_inv,
        domain_dim=1,
    )
    print(report.summary())
    print("  → Gold standard: all scores should be ≈ 1.0")
