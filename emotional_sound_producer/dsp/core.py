"""
Core DSP primitives — time-base generation, FM synthesis, and normalization.

These are the fundamental building blocks used by all other DSP modules.

Key formulas:
    FM Synthesis:
        y(t) = A · sin(2π · f_c · t + I · sin(2π · f_m · t + φ))

        where:
            f_c = carrier frequency (Hz)
            f_m = modulator frequency (Hz)
            I   = modulation index (depth of frequency deviation)
            A   = amplitude
            φ   = initial phase offset

    Normalization:
        y_norm = signal / max(|signal|) × peak
"""

import numpy as np

from emotional_sound_producer.config import SAMPLE_RATE


def make_time(duration: float) -> np.ndarray:
    """
    Generate a time-base array for a given duration.

    Parameters
    ----------
    duration : float
        Length of the time array in seconds.

    Returns
    -------
    np.ndarray
        Evenly spaced time values from 0 to `duration`.
    """
    return np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False)


def fm_wave(
    t: np.ndarray,
    carrier_freq: float,
    mod_freq: float,
    mod_index: float,
    amplitude: float = 0.5,
    phase: float = 0.0,
) -> np.ndarray:
    """
    Generate an FM (Frequency Modulation) synthesized waveform.

    FM synthesis creates complex timbres by modulating the frequency of a
    carrier oscillator with a modulator oscillator:

        y(t) = A · sin(2π · f_c · t + I · sin(2π · f_m · t + φ))

    Parameters
    ----------
    t : np.ndarray
        Time array (seconds).
    carrier_freq : float
        Carrier oscillator frequency in Hz.
    mod_freq : float
        Modulator oscillator frequency in Hz.
    mod_index : float
        Modulation index — controls the depth of frequency deviation.
        Higher values produce more sidebands (richer timbre).
    amplitude : float
        Output amplitude (0.0–1.0).
    phase : float
        Initial phase offset of the modulator (radians).

    Returns
    -------
    np.ndarray
        The FM-synthesized audio signal.
    """
    mod = mod_index * np.sin(2 * np.pi * mod_freq * t + phase)
    return amplitude * np.sin(2 * np.pi * carrier_freq * t + mod)


def normalize(signal: np.ndarray, peak: float = 0.85) -> np.ndarray:
    """
    Peak-normalize a signal to a target amplitude.

    Scales the entire signal so that its maximum absolute value equals `peak`.
    A small epsilon (1e-9) prevents division by zero for silent signals.

    Parameters
    ----------
    signal : np.ndarray
        Input audio signal.
    peak : float
        Target peak amplitude (default 0.85 to leave headroom).

    Returns
    -------
    np.ndarray
        Normalized signal.
    """
    mx = np.max(np.abs(signal))
    return signal / (mx + 1e-9) * peak
