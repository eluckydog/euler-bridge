#!/usr/bin/env python3
"""
deviation_signals.py — Aggregated deviation signals from the three projects.

Each project (e, π, i) defines a set of deviation signals:
    "If the pure mathematical structure breaks, what physical signal appears?"

This file aggregates them and provides the look-up interface for mapping_quality.py.
"""
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class DeviationSignal:
    """One specific deviation: what to look for, what it means."""
    name: str
    domain: str            # Which project/constant this belongs to
    pure_condition: str    # What "no deviation" looks like
    deviation_signal: str  # What to observe when it breaks
    physical_cause: str    # What causes the break
    recommends: str        # What model correction it suggests


@dataclass
class DeviationLibrary:
    signals: list[DeviationSignal] = field(default_factory=list)

    def by_domain(self, domain: str) -> list[DeviationSignal]:
        return [s for s in self.signals if s.domain == domain]

    def find(self, keyword: str) -> list[DeviationSignal]:
        kw = keyword.lower()
        return [s for s in self.signals if kw in s.name.lower() or kw in s.deviation_signal.lower()]

    def summary(self) -> str:
        lines = ["=== Deviation Signal Library ==="]
        for s in self.signals:
            lines.append(f"  [{s.domain:>4}] {s.name}")
            lines.append(f"        pure: {s.pure_condition}")
            lines.append(f"        signal: {s.deviation_signal}")
            lines.append(f"        cause: {s.physical_cause}")
            lines.append(f"        → {s.recommends}")
        return "\n".join(lines)


# ---- Build the library from the three projects ----
def build_library() -> DeviationLibrary:
    signals = [
        # ---- e project: self-scaling ----
        DeviationSignal(
            "E01", "e",
            "dA/dt = kA (pure exponential)",
            "Deviation from exponential (saturation, logistic ceiling)",
            "Physical limit reached: carrying capacity, resource depletion, friction",
            "Switch to logistic model: A(t) = K/(1+(K/A₀-1)·e^{-kt})"
        ),
        DeviationSignal(
            "E02", "e",
            "Normal distribution (zero skew, kurtosis=3)",
            "Skew ≠ 0 or kurtosis ≠ 3 (fat tails, asymmetry)",
            "Nonlinear coupling, multiplicative noise, extreme events",
            "Use generalized extreme value (GEV) or α-stable distribution"
        ),
        DeviationSignal(
            "E03", "e",
            "Linear system: output = Σ cᵢ·e^{sᵢt}",
            "Non-exponential residual in system response",
            "Nonlinearity, hysteresis, or time-varying parameters",
            "Add nonlinear term (Duffing, Van der Pol) or use Volterra series"
        ),
        DeviationSignal(
            "E04", "e",
            "P(i) = e^{-Eᵢ/kT}/Z (Boltzmann distribution)",
            "P(i) ≠ e^{-E/T} (non-Boltzmann statistics, heavy tails)",
            "System out of equilibrium, long-range correlations",
            "Use Tsallis entropy or superstatistics"
        ),
        DeviationSignal(
            "E05", "e",
            "Fourier stationarity — spectrum constant over time",
            "Non-stationarity: time-varying spectrum, chirp signals",
            "System parameters drifting, nonlinear resonance",
            "Use time-frequency analysis (wavelet, STFT)"
        ),

        # ---- π project: U(1) periodicity ----
        DeviationSignal(
            "P01", "π",
            "U(1) phase perfectly predicts observable periodicity",
            "Phase shift φ ≠ model (fitted μ differs from expected)",
            "Latency: physical response lags behind driving phase",
            "Add phase lag parameter μ to model: F(φ) = A·exp(κ·cos(φ-μ))"
        ),
        DeviationSignal(
            "P02", "π",
            "Flare rate follows von Mises distribution on U(1)",
            "Second peak, asymmetric cycle, or time-varying amplitude",
            "Multi-cycle modulation, secular trend, or regime change",
            "Use multi-harmonic or time-dependent parameters"
        ),
        DeviationSignal(
            "P03", "π",
            "F10.7 solar flux phase-locked to U(1) cycle",
            "F10.7 deviates from predicted U(1) phase (residual noise)",
            "Non-solar drivers (geomagnetic, anthropogenic)",
            "Add stochastic component or secondary driver"
        ),
        DeviationSignal(
            "P04", "π",
            "Correlation with physical observable (e.g., ISS drag)",
            "r ≈ 0 (zero correlation with U(1) phase)",
            "Operational/behavioral factors dominate over U(1) signal",
            "Switch model: dominant driver is not U(1) but scheduling/operations"
        ),

        # ---- i project: rotation algebra ----
        DeviationSignal(
            "I01", "i",
            "i² = -1 (algebraic consistency)",
            "i² ≠ -1 (non-commutative algebra)",
            "System requires non-Abelian structure (quaternions, matrices)",
            "Upgrade from U(1) to SU(2) or SO(3) structure"
        ),
        DeviationSignal(
            "I02", "i",
            "Complex impedance: Z = R + iX is sufficient",
            "Harmonic distortion, non-sinusoidal response",
            "Nonlinear load, saturation, or switching effects",
            "Use harmonic balance analysis or Volterra series"
        ),
        DeviationSignal(
            "I03", "i",
            "Analytic signal: z(t) = x(t) + i·H[x(t)] yields physical IF",
            "Instantaneous frequency negative or unphysical",
            "Not a single-component signal (AM+FM mixing, noise)",
            "Use empirical mode decomposition (EMD) first"
        ),
        DeviationSignal(
            "I04", "i",
            "Unitary evolution: e^{iHt} preserves probability",
            "Non-unitary: probability not conserved, decoherence",
            "Open system: coupling to environment, dissipation",
            "Use Lindblad master equation (non-unitary dynamics)"
        ),
        DeviationSignal(
            "I05", "i",
            "Commutator [x, p] = iℏ (canonical quantization)",
            "[x, p] ≠ iℏ (deformation, non-canonical)",
            "Non-commutative geometry, minimal length, quantum gravity",
            "Use Moyal bracket or deformed commutator"
        ),
    ]
    return DeviationLibrary(signals)


# ---- Quick test ----
if __name__ == '__main__':
    lib = build_library()
    print(lib.summary())
