"""
Audio effects — reverb, tremolo, and pitch glide.

Reverb:
    Simulates room acoustics using a multi-tap delay line.
    Each tap adds a delayed, attenuated copy of the original signal:

        y(t) = x(t) + Σ_{k=1}^{N} d^k · x(t - k·Δ)

    where:
        d = decay factor per tap (0.0–1.0)
        Δ = delay in samples
        N = number of taps

Tremolo:
    Amplitude modulation using a low-frequency oscillator (LFO):

        y(t) = x(t) · [1 - depth · (0.5 + 0.5 · sin(2π · rate · t))]

    where:
        rate  = LFO frequency in Hz (typically 0.1–8.0 Hz)
        depth = modulation depth (0.0–1.0)

Pitch Glide:
    Time-varying pitch shift via cumulative phase resampling.
    Interpolates the signal along a non-linear time axis defined
    by a linearly varying playback rate ratio.
"""

import numpy as np

from emotional_sound_producer.config import SAMPLE_RATE
from emotional_sound_producer.dsp.core import make_time, normalize


def reverb(
    signal: np.ndarray,
    decay: float = 0.45,
    delay_ms: float = 50,
    num_taps: int = 6,
) -> np.ndarray:
    """
    Apply multi-tap delay reverb to a signal.

    Parameters
    ----------
    signal : np.ndarray
        Input audio signal.
    decay : float
        Decay factor per tap — controls how quickly reflections fade.
    delay_ms : float
        Base delay time in milliseconds between taps.
    num_taps : int
        Number of delay taps (reflections).

    Returns
    -------
    np.ndarray
        Reverb-processed and normalized signal.
    """
    output = signal.copy().astype(np.float64)
    delay_samples = int(delay_ms * SAMPLE_RATE / 1000)

    for tap in range(1, num_taps + 1):
        d = delay_samples * tap
        gain = decay ** tap
        if d < len(output):
            output[d:] += gain * signal[:-d]

    return normalize(output)


def tremolo(
    signal: np.ndarray,
    rate_hz: float,
    depth: float = 0.35,
) -> np.ndarray:
    """
    Apply tremolo (LFO amplitude modulation) to a signal.

    Parameters
    ----------
    signal : np.ndarray
        Input audio signal.
    rate_hz : float
        LFO frequency in Hz.
    depth : float
        Modulation depth (0.0 = no effect, 1.0 = full tremolo).

    Returns
    -------
    np.ndarray
        Tremolo-modulated signal.
    """
    t = make_time(len(signal) / SAMPLE_RATE)
    lfo = 1.0 - depth * (0.5 + 0.5 * np.sin(2 * np.pi * rate_hz * t))
    return signal * lfo


def pitch_glide(
    signal: np.ndarray,
    start_ratio: float = 1.0,
    end_ratio: float = 0.96,
) -> np.ndarray:
    """
    Apply a gradual pitch shift across the signal's duration.

    Uses cumulative resampling: the playback rate varies linearly from
    `start_ratio` to `end_ratio`, causing a smooth pitch bend.

    Parameters
    ----------
    signal : np.ndarray
        Input audio signal.
    start_ratio : float
        Initial playback speed ratio (1.0 = original pitch).
    end_ratio : float
        Final playback speed ratio (< 1.0 = lower pitch).

    Returns
    -------
    np.ndarray
        Pitch-shifted signal (same length as input).
    """
    n = len(signal)
    ratios = np.linspace(start_ratio, end_ratio, n)
    cumulative = np.cumsum(ratios)
    cumulative = cumulative / cumulative[-1] * (n - 1)
    return np.interp(cumulative, np.arange(n), signal)
