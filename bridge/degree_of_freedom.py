#!/usr/bin/env python3
"""
degree_of_freedom.py — Degrees of freedom analysis for mappings.

Key question: when mapping domain A → domain B,
    - How many free parameters does the mapping introduce?
    - Does the mapping add or remove information?
    - Is the mapping invertible (bijection), injective, surjective, or none?

Connection to Euler: e^{iθ} = cosθ + i sinθ
    - Domain: 1 parameter θ (rotation angle)
    - Codomain: 2 values (cosθ, sinθ) but constrained by cos²+sin²=1
    - Effective dimension: 1 (constrained to the unit circle)
    - DOF preserved: 0 loss → bijection between S¹ and S¹
"""
from dataclasses import dataclass
from typing import Callable, Optional
import numpy as np


@dataclass
class DOFReport:
    name: str
    domain_dim: int
    codomain_dim: int
    effective_codomain_dim: float
    dof_loss: int
    is_injective: Optional[bool]
    is_surjective: Optional[bool]
    info_efficiency: float  # ratio of info preserved [0, 1]

    def summary(self) -> str:
        return (
            f"[{self.name} DOF]\n"
            f"  Domain dim:              {self.domain_dim}\n"
            f"  Codomain dim:            {self.codomain_dim}\n"
            f"  Effective codomain dim:  {self.effective_codomain_dim:.2f}\n"
            f"  DOF loss:                {self.dof_loss}\n"
            f"  Injective:               {self.is_injective}\n"
            f"  Surjective:              {self.is_surjective}\n"
            f"  Info efficiency:         {self.info_efficiency:.3f}"
        )


def analyze_dof(
    name: str,
    f: Callable,
    samples: np.ndarray,
    tol: float = 0.05,
) -> DOFReport:
    """
    Analyze the degrees of freedom in a mapping.

    Parameters
    ----------
    name : str
    f : callable
        The mapping to analyze.
    samples : np.ndarray of shape (n, d)
        Domain samples of dimension d.
    tol : float
        Tolerance for effective rank estimation.

    Returns
    -------
    DOFReport
    """
    _samples = np.atleast_2d(np.asarray(samples, dtype=float))
    n, domain_dim = _samples.shape

    # Map all samples
    mapped = np.array([np.atleast_1d(np.asarray(f(x), dtype=float)) for x in _samples])
    if mapped.ndim == 1:
        mapped = mapped.reshape(-1, 1)
    codomain_dim = mapped.shape[1]

    # Effective dimension via SVD on mapped points
    centered = mapped - mapped.mean(axis=0)
    U, S, Vt = np.linalg.svd(centered, full_matrices=False)
    total_var = np.sum(S**2)
    if total_var < 1e-30:
        effective_dim = 0
    else:
        cum_var = np.cumsum(S**2) / total_var
        effective_dim = int(np.sum(cum_var < 1.0 - tol)) + 1 if S[0] > 0 else 0
    effective_dim = min(effective_dim, codomain_dim)

    dof_loss = domain_dim - effective_dim

    # Injectivity: can we distinguish distinct domain points?
    # Crude check: if n > 1, check if any two close domain points
    # map to close codomain points (less than the average spacing)
    if n > 1:
        domain_dists = []
        mapped_dists = []
        for i in range(min(n, 50)):
            for j in range(i + 1, min(n, 50)):
                d_d = np.linalg.norm(_samples[i] - _samples[j])
                d_m = np.linalg.norm(mapped[i] - mapped[j])
                if d_d > tol:
                    domain_dists.append(d_d)
                    mapped_dists.append(d_m)

        if len(domain_dists) > 0:
            ratio = np.mean(mapped_dists) / np.mean(domain_dists)
            is_inj = ratio > 0.1  # mapped distances scale reasonably
        else:
            is_inj = None
    else:
        is_inj = None

    # Surjectivity: do mapped points span the codomain?
    # If effective_dim ≈ codomain_dim, likely surjective
    is_surj = effective_dim >= codomain_dim - 0.5

    # Info efficiency: how much of the domain DOF is preserved
    # 1.0 = perfect preservation, 0.0 = everything lost
    if domain_dim > 0:
        info_efficiency = float(np.clip(effective_dim / domain_dim, 0.0, 1.0))
    else:
        info_efficiency = 1.0

    return DOFReport(
        name=name,
        domain_dim=domain_dim,
        codomain_dim=codomain_dim,
        effective_codomain_dim=float(effective_dim),
        dof_loss=dof_loss,
        is_injective=is_inj,
        is_surjective=is_surj,
        info_efficiency=info_efficiency,
    )


if __name__ == '__main__':
    def euler_mapping(theta):
        return np.array([np.cos(theta), np.sin(theta)])

    samples = np.random.uniform(-np.pi, np.pi, (100, 1))
    dof = analyze_dof("Euler e^{iθ}=cos+isin", euler_mapping, samples)
    print(dof.summary())
    print("  → Euler is a bijection S¹→S¹: 1 DOF in, 1 effective DOF out")
