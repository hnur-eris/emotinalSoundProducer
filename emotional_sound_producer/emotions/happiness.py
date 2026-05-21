"""
☀️ Mutluluk (Happiness) — Bright, energetic soundscape.

This module generates a cheerful, lively sound using four layers:

1. **Child Laugh** — Random frequency-sweep bursts that mimic
   the rising pitch contour of laughter (600→1800 Hz sweeps
   with FM modulation for vocal quality).

2. **Birds** — Stochastic FM chirps in the 1500–4000 Hz range,
   simulating birdsong with rapid exponential decay.

3. **Bicycle Bell** — Dual-sine bell strikes (2093 Hz + 2349 Hz,
   approximately C7 + D7) at semi-random intervals, evoking
   outdoor joy.

4. **FM Base** — Bright FM synthesis foundation using C5 (523 Hz)
   carrier with rhythmic pulse modulation for energy.

Signal chain:
    [4 layers mixed] → ADSR envelope → Light reverb → Normalize
"""

import numpy as np

from emotional_sound_producer.config import SAMPLE_RATE
from emotional_sound_producer.dsp import (
    make_time,
    fm_wave,
    adsr_envelope,
    normalize,
    reverb,
)


def _child_laugh(duration: float, amplitude: float = 0.22) -> np.ndarray:
    """Random frequency-sweep bursts simulating laughter."""
    n = int(SAMPLE_RATE * duration)
    signal = np.zeros(n)
    num_laughs = int(duration * 1.8)

    for _ in range(num_laughs):
        start = np.random.randint(0, max(1, n - int(0.4 * SAMPLE_RATE)))
        laugh_dur = np.random.uniform(0.08, 0.22)
        laugh_len = min(int(laugh_dur * SAMPLE_RATE), n - start)
        t_l = np.linspace(0, laugh_dur, laugh_len)

        freq_start = np.random.uniform(600, 900)
        freq_end = np.random.uniform(1200, 1800)
        freq_sweep = np.linspace(freq_start, freq_end, laugh_len)
        phase_acc = np.cumsum(2 * np.pi * freq_sweep / SAMPLE_RATE)

        laugh_wave = np.sin(phase_acc + 4.0 * np.sin(2 * np.pi * 8 * t_l))
        env_l = np.exp(-t_l * np.random.uniform(6, 12))
        signal[start:start + laugh_len] += (
            laugh_wave * env_l * np.random.uniform(0.5, 1.0)
        )

    return signal * amplitude


def _birds(duration: float, amplitude: float = 0.20) -> np.ndarray:
    """Stochastic FM chirps simulating birdsong."""
    n = int(SAMPLE_RATE * duration)
    signal = np.zeros(n)
    num_chirps = int(duration * 5)

    for _ in range(num_chirps):
        start = np.random.randint(0, max(1, n - int(0.3 * SAMPLE_RATE)))
        chirp_dur = np.random.uniform(0.03, 0.18)
        chirp_len = min(int(chirp_dur * SAMPLE_RATE), n - start)
        t_c = np.linspace(0, chirp_dur, chirp_len)

        freq_c = np.random.uniform(1500, 4000)
        mod_c = np.random.uniform(150, 800)
        mi_c = np.random.uniform(2.0, 5.0)

        chirp = np.sin(
            2 * np.pi * freq_c * t_c
            + mi_c * np.sin(2 * np.pi * mod_c * t_c)
        )
        env_c = np.exp(-t_c * np.random.uniform(15, 35))
        signal[start:start + chirp_len] += (
            chirp * env_c * np.random.uniform(0.4, 1.0)
        )

    return signal * amplitude


def _bicycle_bell(duration: float, amplitude: float = 0.18) -> np.ndarray:
    """Dual-sine bell strikes at semi-random intervals."""
    n = int(SAMPLE_RATE * duration)
    signal = np.zeros(n)
    bell_times = np.arange(0.5, duration - 0.3, np.random.uniform(1.2, 1.8))

    for bt in bell_times:
        start = int(bt * SAMPLE_RATE)
        bell_dur = 0.35
        bell_len = min(int(bell_dur * SAMPLE_RATE), n - start)
        t_b = np.linspace(0, bell_dur, bell_len)

        bell_wave = (
            0.6 * np.sin(2 * np.pi * 2093 * t_b)
            + 0.4 * np.sin(2 * np.pi * 2349 * t_b)
        )
        env_b = np.exp(-t_b * 8.0)
        signal[start:start + bell_len] += bell_wave * env_b

    return signal * amplitude


def _fm_base(duration: float, amplitude: float = 0.30) -> np.ndarray:
    """Bright FM synthesis foundation with rhythmic pulse."""
    t = make_time(duration)

    base = fm_wave(t, 523, 523, 4.5, 0.45)
    layer2 = fm_wave(t, 784, 392, 2.8, 0.28)
    layer3 = fm_wave(t, 659, 330, 3.0, 0.22)

    wave = base + layer2 + layer3
    pulse = 0.55 + 0.45 * np.abs(np.sin(np.pi * 5.5 * t))

    return wave * pulse * amplitude


def sound_happiness(duration: float = 5.0) -> np.ndarray:
    """
    ☀️ MUTLULUK — Cheerful, energetic soundscape.

    Combines child laughter, birdsong, bicycle bells, and bright
    FM synthesis into a joyful audio experience.
    """
    n = int(SAMPLE_RATE * duration)
    wave = np.zeros(n)

    for layer in [
        _child_laugh(duration, amplitude=0.22),
        _birds(duration, amplitude=0.20),
        _bicycle_bell(duration, amplitude=0.18),
        _fm_base(duration, amplitude=0.30),
    ]:
        wave[:min(len(layer), n)] += layer[:n]

    wave = adsr_envelope(wave, attack=0.05, decay=0.10,
                         sustain_level=0.90, release=0.40)
    wave = reverb(wave, decay=0.22, delay_ms=28, num_taps=3)

    return normalize(wave).astype(np.float32)
