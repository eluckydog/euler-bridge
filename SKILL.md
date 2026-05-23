---
name: euler-bridge
description: "Mapping quality evaluator using Euler's formula as gold standard. Quantifies cross-domain map quality via 0-invariance, 1-invariance, DOF efficiency, and pre-image recovery. Case studies: Euler gold standard, U(1)→solar, U(1)→ISS. Bridges e-growth-constant, i-as-rotation, pi-as-u1-period."
license: MIT
version: 1.0.0
---

# euler-bridge — Mapping Quality Framework

## Core Insight

Euler's formula e^{iπ}+1=0 provides the gold standard for mapping quality:
- **0** checks translation/identity invariance
- **1** checks scale/structure invariance
- e, π, i provide the structural skeleton
- The Euler bridge is the unified quality evaluator

## How to Use

### Evaluate a mapping
```python
from bridge.mapping_quality import evaluate_mapping
import numpy as np

theta = np.linspace(-np.pi, np.pi, 200)
report = evaluate_mapping(
    "my mapping", my_map_function, theta,
    identity_domain=0.0,
    identity_codomain=np.array([1.0, 0.0]),
    operation_domain=lambda a, b: a + b,
    operation_codomain=my_codomain_multiply,
)
print(report.summary())  # Four-quadrant classification
```

### Quick verification
```python
from bridge.invariants import check_zero_invariance, check_one_invariance
from bridge.degree_of_freedom import analyze_dof
from bridge.deviation_signals import build_library
```

### Run test suite
```powershell
python tests/test_quality.py
```

### Run case studies
```powershell
python case_studies/01_euler_gold.py
python case_studies/02_u1_solar.py
python case_studies/03_iss_decay.py
```

## Structure

- `bridge/mapping_quality.py` — Core evaluator
- `bridge/invariants.py` — 0 and 1 diagnostic tools
- `bridge/degree_of_freedom.py` — DOF analysis
- `bridge/deviation_signals.py` — 14 signals from 3 domains
- `case_studies/` — Three validated examples
- `tests/test_quality.py` — 6 pytest cases

## Dependencies

- Python 3.10+, NumPy
- Companion: e-growth-constant, i-as-rotation, pi-as-u1-period

## Limitations & Boundaries

### What this framework CAN evaluate
- Algebraic structure preservation between two domains (group/ring/field homomorphisms)
- Identity element preservation (0-check) and operation preservation (1-check)
- Information efficiency via degrees-of-freedom analysis

### What this framework CANNOT evaluate
- **Causal prediction chains** (e.g., U(1) phase → F10.7 → density → satellite drag)
- **Classification/feature-label mappings** (discrete codomain, no algebra)
- **Control/optimization mappings** (objective-driven, not structure-constrained)
- **Time series forecasting** (asymmetric input/output)

For those mapping types, a different framework is needed (causal consistency, calibration quality, prediction error, etc.).

### Known technical limitations within scope
- Structure scoring requires the codomain to have a binary operation
- Real-world codomains (flare rates, timestamps) rarely form groups → structure ungraded (defaults 0.5)
- DOF analysis estimates effective dimension; may slightly overcount for curved manifolds in high embedding dimensions
- Pre-image recovery requires explicit inverse function
- Not a substitute for domain-specific validation (R², p-values, etc.)

### Quick checklist
Before using: do domain and codomain both have an algebraic structure?
If no → this is the wrong tool for your problem.
