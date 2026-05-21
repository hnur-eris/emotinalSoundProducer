"""
ADSR envelope generator.

The ADSR (Attack-Decay-Sustain-Release) envelope shapes the amplitude
of a sound over time, giving it a natural dynamic contour:

    Amplitude
    1.0 ─────┐
             │╲  Decay
    Attack  ╱│  ╲___________
           ╱ │   Sustain    ╲  Release
    0.0 ──╱──┼──────────────╲──────
          A   D      S        R

    Attack  : Time to rise from 0 to peak (seconds)
    Decay   : Time to fall from peak to sustain level (seconds)
    Sustain : Amplitude level held during the sustain phase (0.0–1.0)
    Release : Time to fade from sustain level to 0 (seconds)
"""

import numpy as np

from emotional_sound_producer.config import SAMPLE_RATE


def adsr_envelope(
    signal: np.ndarray,
    attack: float,
    decay: float,
    sustain_level: float,
    release: float,
) -> np.ndarray:
    """
    Apply an ADSR amplitude envelope to a signal.

    Parameters
    ----------
    signal : np.ndarray
        Input audio signal.
    attack : float
        Attack time in seconds.
    decay : float
        Decay time in seconds.
    sustain_level : float
        Sustain amplitude level (0.0–1.0).
    release : float
        Release time in seconds.

    Returns
    -------
    np.ndarray
        The signal multiplied by the ADSR envelope.
    """
    n = len(signal)
    a = int(attack * SAMPLE_RATE)
    d = int(decay * SAMPLE_RATE)
    r = int(release * SAMPLE_RATE)
    s = max(n - a - d - r, 0)

    env = np.concatenate([
        np.linspace(0.0, 1.0, a),
        np.linspace(1.0, sustain_level, d),
        np.full(s, sustain_level),
        np.linspace(sustain_level, 0.0, r),
    ])

    return signal * env[:n]
