"""
Virtual instrument tone generators — Violin and Piano.

These functions simulate acoustic instrument timbres using additive synthesis,
where the output is the sum of harmonically related sine waves, each with
independent amplitude and decay characteristics.

Violin Model:
    Uses additive synthesis with vibrato and bow noise:

        y(t) = Σ_{k=1}^{8} a_k · sin(φ_k(t)) · env_k(t)  +  noise(t)

    Vibrato modulates the instantaneous frequency:
        f(t) = f₀ · (1 + d · sin(2π · r · t) · onset(t))

    where:
        f₀    = fundamental frequency (Hz)
        d     = vibrato depth (fractional frequency deviation)
        r     = vibrato rate (Hz, typically 5–6 Hz for romantic style)
        a_k   = amplitude of the k-th harmonic
        env_k = per-harmonic decay envelope
        onset = gradual vibrato onset to simulate bow attack

Piano Model:
    Uses additive synthesis with inharmonicity:

        f_k = k · f₀ · √(1 + B · k²)

    where:
        B = inharmonicity coefficient (≈0.00015 for a well-tuned piano)
        This causes higher harmonics to be slightly sharp, producing
        the characteristic piano "brightness" and beating effects.

    Each harmonic has an independent exponential decay:
        env_k(t) = e^{-d_k · t}

    A brief attack transient (8 ms) and subtle hammer noise complete
    the simulation.
"""

import numpy as np

from emotional_sound_producer.config import SAMPLE_RATE


def violin_tone(
    freq: float,
    duration: float,
    vibrato_rate: float = 5.5,
    vibrato_depth: float = 0.018,
    bow_pressure: float = 0.6,
    amplitude: float = 0.5,
) -> np.ndarray:
    """
    Synthesize a single violin note using additive synthesis.

    Simulates a romantic violin timbre with:
    - 8 harmonics with per-harmonic amplitude and decay
    - Delayed vibrato onset (starts after 0.15s, full at 0.40s)
    - Bow friction noise (Gaussian, envelope-shaped)
    - Smooth attack and release envelope

    Parameters
    ----------
    freq : float
        Fundamental frequency in Hz.
    duration : float
        Note duration in seconds.
    vibrato_rate : float
        Vibrato oscillation speed in Hz (5–6 Hz for romantic).
    vibrato_depth : float
        Fractional frequency deviation (0.02–0.03 for deep vibrato).
    bow_pressure : float
        Bow pressure factor — higher values add richer harmonics
        and more bow noise (0.0–1.0).
    amplitude : float
        Output amplitude scaling.

    Returns
    -------
    np.ndarray
        Synthesized violin note signal.
    """
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # ── Vibrato ──
    # Romantik kemanda vibrato biraz gecikmeli başlar (0.15s sonra)
    vibrato_onset = np.clip((t - 0.15) / 0.25, 0.0, 1.0)
    vibrato_env = vibrato_onset  # yavaşça devreye girer
    vibrato = vibrato_depth * np.sin(2 * np.pi * vibrato_rate * t)
    freq_mod = freq * (1 + vibrato * vibrato_env)

    # ── Harmonikler (additive synthesis) ──
    # Keman: tek sayı harmonikler daha güçlü (rezonans kutusu etkisi)
    harmonic_amps = [1.00, 0.55, 0.70, 0.30, 0.45, 0.18, 0.25, 0.12]
    harmonic_decays = [0.08, 0.15, 0.12, 0.25, 0.20, 0.40, 0.35, 0.55]

    signal = np.zeros(n)
    for k, (amp_k, dec_k) in enumerate(zip(harmonic_amps, harmonic_decays), 1):
        harmonic_phase = np.cumsum(2 * np.pi * freq_mod * k / SAMPLE_RATE)
        harmonic_wave = amp_k * np.sin(harmonic_phase)
        # Harmonik zarf: başta tam, zamanla hafifçe söner
        harmonic_env = 1.0 - dec_k * (1 - np.exp(-3.0 * t / duration))
        signal += harmonic_wave * harmonic_env

    # ── Yay sürtünme gürültüsü ──
    bow_noise = bow_pressure * 0.018 * np.random.randn(n)
    bow_env = np.exp(-1.5 * t / duration)
    signal += bow_noise * bow_env

    # ── Nota zarfı ──
    attack_len = min(int(0.18 * SAMPLE_RATE), n)
    release_len = min(int(0.30 * SAMPLE_RATE), n)
    env = np.ones(n)
    env[:attack_len] = np.linspace(0.0, 1.0, attack_len)
    env[-release_len:] = np.linspace(1.0, 0.0, release_len)
    signal *= env

    return signal * amplitude


def piano_note(
    freq: float,
    duration: float,
    amplitude: float = 0.5,
) -> np.ndarray:
    """
    Synthesize a single piano note using additive synthesis with inharmonicity.

    Models a struck piano string with:
    - 8 harmonics following the inharmonicity formula:
          f_k = k · f₀ · √(1 + B · k²)
      where B ≈ 0.00015
    - Per-harmonic exponential decay
    - Brief attack transient (8 ms)
    - Subtle hammer impact noise

    Parameters
    ----------
    freq : float
        Fundamental frequency in Hz.
    duration : float
        Note duration in seconds.
    amplitude : float
        Output amplitude scaling.

    Returns
    -------
    np.ndarray
        Synthesized piano note signal.
    """
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # Inharmonicity coefficient (piano string stiffness)
    B = 0.00015

    harmonic_amps = [1.00, 0.55, 0.70, 0.30, 0.45, 0.18, 0.25, 0.12]
    harmonic_decays = [0.08, 0.15, 0.12, 0.25, 0.20, 0.40, 0.35, 0.55]

    signal = np.zeros(n)
    for k, (amp_k, dec_k) in enumerate(zip(harmonic_amps, harmonic_decays), 1):
        f_k = freq * k * np.sqrt(1 + B * k * k)
        wave_k = amp_k * np.sin(2 * np.pi * f_k * t)
        env_k = np.exp(-dec_k * t)
        signal += wave_k * env_k

    # Attack transient
    attack_len = min(int(0.008 * SAMPLE_RATE), n)
    signal[:attack_len] *= np.linspace(0, 1, attack_len)

    # Hammer impact noise
    signal += 0.008 * np.random.randn(n) * np.exp(-0.8 * t)

    return signal * amplitude
