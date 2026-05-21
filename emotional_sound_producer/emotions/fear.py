"""
😨 Korku (Fear) — Dark, unsettling soundscape.

This module generates an ominous, fear-inducing sound using two layers:

1. **Deep Rumble** — Sub-bass FM synthesis in the 18–48 Hz range,
   below comfortable hearing thresholds but felt physically.
   Multiple FM oscillators with very low modulator frequencies
   create an unstable, threatening drone. A slow LFO (0.06 Hz)
   adds a "breathing" quality.

2. **Corridor Echo** — Random metallic impact sounds (150–500 Hz)
   with heavy reverb (14 taps, 130 ms delay, 0.88 decay) to
   create the sense of sounds echoing in a long, dark corridor.

Signal chain:
    [2 layers mixed] → Slow tremolo (0.4 Hz) → ADSR → Heavy reverb → Normalize
"""

import numpy as np

from emotional_sound_producer.config import SAMPLE_RATE
from emotional_sound_producer.dsp import (
    make_time,
    fm_wave,
    adsr_envelope,
    normalize,
    reverb,
    tremolo,
)


def _deep_rumble(duration: float, amplitude: float = 0.60) -> np.ndarray:
    """Sub-bass FM rumble — physically felt more than heard."""
    t = make_time(duration)

    infra = fm_wave(t, 18, 0.06, 0.4, 0.40)
    rumble1 = fm_wave(t, 32, 0.12, 4.0, 0.42)
    rumble2 = fm_wave(t, 48, 0.20, 3.2, 0.32)
    rumble3 = fm_wave(t, 28, 0.08, 4.5, 0.28)

    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.06 * t)

    return (infra + rumble1 + rumble2 + rumble3) * lfo * amplitude


def _corridor_echo(duration: float, amplitude: float = 0.52) -> np.ndarray:
    """Random metallic impacts with heavy corridor reverb."""
    n = int(SAMPLE_RATE * duration)
    signal = np.zeros(n)

    for _ in range(np.random.randint(4, 8)):
        start = np.random.randint(
            int(0.5 * SAMPLE_RATE),
            max(int(0.5 * SAMPLE_RATE) + 1, n - int(1.0 * SAMPLE_RATE)),
        )
        snd_dur = np.random.uniform(0.06, 0.20)
        snd_len = min(int(snd_dur * SAMPLE_RATE), n - start)
        t_s = np.linspace(0, snd_dur, snd_len)

        freq_s = np.random.uniform(150, 500)
        snd = np.sin(
            2 * np.pi * freq_s * t_s
            + np.random.uniform(3, 8)
            * np.sin(2 * np.pi * np.random.uniform(50, 150) * t_s)
        )
        env_s = np.exp(-t_s * np.random.uniform(8, 20))
        signal[start:start + snd_len] += snd * env_s

    signal = reverb(signal, decay=0.88, delay_ms=130, num_taps=14)

    return signal * amplitude


def sound_fear(duration: float = 6.0) -> np.ndarray:
    """
    😨 KORKU — Dark, unsettling soundscape.

    Combines sub-bass rumble and corridor echoes with slow
    tremolo and heavy reverb to create dread and unease.
    """
    n = int(SAMPLE_RATE * duration)
    wave = np.zeros(n)

    rumble = _deep_rumble(duration, amplitude=0.60)
    echo = _corridor_echo(duration, amplitude=0.52)

    wave[:min(len(rumble), n)] += rumble[:n]
    wave[:min(len(echo), n)] += echo[:n]

    wave = tremolo(wave, rate_hz=0.4, depth=0.30)
    wave = adsr_envelope(wave, attack=0.5, decay=0.8,
                         sustain_level=0.85, release=1.5)
    wave = reverb(wave, decay=0.75, delay_ms=55, num_taps=11)

    return normalize(wave).astype(np.float32)
