"""
🌧️ Üzüntü (Sadness) — Melancholic Piano in A Minor.

This module generates a sorrowful, contemplative soundscape using
three layered piano simulations:

1. **Melody** — A slow, descending A-minor melody. The descending
   contour universally conveys loss and resignation. Long note
   durations with pauses between them create a sense of hesitation.

2. **Bass** — Low chord progression providing harmonic foundation.
   Subtle tremolo (0.18 Hz) adds a "breathing" or "sighing" quality.

3. **Echo** — A delayed copy of the melody (280 ms offset) with
   heavy reverb, creating a ghostly, memory-like quality —
   as if the music is being remembered rather than played.

Signal chain:
    [3 layers mixed] → Downward pitch glide → ADSR → Reverb → Normalize

The pitch glide (ratio 1.0 → 0.978) causes everything to drift
slightly flat over time, reinforcing the emotional weight.
"""

import numpy as np

from emotional_sound_producer.config import SAMPLE_RATE
from emotional_sound_producer.dsp import (
    adsr_envelope,
    normalize,
    reverb,
    tremolo,
    pitch_glide,
    piano_note,
)


def _piano_melody(duration: float, amplitude: float = 0.62) -> np.ndarray:
    """Slow descending A-minor piano melody."""
    n = int(SAMPLE_RATE * duration)
    signal = np.zeros(n)

    notes = {
        "A3": 220.00, "B3": 246.94, "C4": 261.63, "D4": 293.66,
        "E4": 329.63, "F4": 349.23, "G4": 392.00, "A4": 440.00,
        "E3": 164.81, "G3": 196.00, "F3": 174.61, "C3": 130.81,
    }

    melody = [
        ("A4", 1.6, 0.10), ("G4", 1.2, 0.08), ("F4", 1.4, 0.12),
        ("E4", 1.8, 0.15), ("D4", 1.2, 0.10), ("C4", 1.4, 0.12),
        ("B3", 1.0, 0.08), ("A3", 2.2, 0.20), ("E3", 1.6, 0.15),
        ("A3", 2.8, 0.00),
    ]

    total = sum(d for _, d, _ in melody)
    scale = (duration * 0.85) / total
    pos = int(0.4 * SAMPLE_RATE)

    for note_name, note_dur, silence_after in melody:
        freq = notes[note_name]
        note_signal = piano_note(freq, note_dur * scale + 0.5, amplitude=0.5)
        note_len = min(len(note_signal), n - pos)
        if note_len <= 0:
            break
        signal[pos:pos + note_len] += note_signal[:note_len]
        pos += int((note_dur * scale + silence_after) * SAMPLE_RATE)

    return signal * amplitude


def _piano_bass(duration: float, amplitude: float = 0.38) -> np.ndarray:
    """Low chord progression with subtle breathing tremolo."""
    n = int(SAMPLE_RATE * duration)
    signal = np.zeros(n)

    chords = [
        ([110.00, 164.81], 3.2), ([87.31, 130.81], 2.8),
        ([130.81, 196.00], 2.6), ([82.41, 123.47], 3.0),
        ([110.00, 164.81], 3.5), ([110.00, 146.83], 4.0),
    ]

    pos = int(0.2 * SAMPLE_RATE)
    for freqs, chord_dur in chords:
        for freq in freqs:
            note_signal = piano_note(freq, chord_dur + 0.8, amplitude=0.45)
            note_len = min(len(note_signal), n - pos)
            if note_len <= 0:
                break
            signal[pos:pos + note_len] += note_signal[:note_len]
        pos += int(chord_dur * SAMPLE_RATE)
        if pos >= n:
            break

    signal = tremolo(signal, rate_hz=0.18, depth=0.12)

    return signal * amplitude


def _piano_echo(duration: float, amplitude: float = 0.22) -> np.ndarray:
    """Delayed, reverb-heavy echo of the melody — ghostly memory."""
    melody_raw = _piano_melody(duration, amplitude=0.5)
    delay_samples = int(0.28 * SAMPLE_RATE)
    n = len(melody_raw)

    echo_signal = np.zeros(n)
    if delay_samples < n:
        echo_signal[delay_samples:] = melody_raw[:-delay_samples]

    return reverb(echo_signal, decay=0.78, delay_ms=95, num_taps=11) * amplitude


def sound_sadness(duration: float = 9.0) -> np.ndarray:
    """
    🌧️ ÜZÜNTÜ — Melancholic piano with descending melody.

    Three piano layers (melody, bass, echo) processed through
    a downward pitch glide, ADSR envelope, and warm reverb.
    """
    n = int(SAMPLE_RATE * duration)
    wave = np.zeros(n)

    for layer in [
        _piano_melody(duration, amplitude=0.62),
        _piano_bass(duration, amplitude=0.38),
        _piano_echo(duration, amplitude=0.22),
    ]:
        length = min(len(layer), n)
        wave[:length] += layer[:length]

    wave = pitch_glide(wave, start_ratio=1.0, end_ratio=0.978)
    wave = adsr_envelope(wave, attack=0.5, decay=1.0,
                         sustain_level=0.65, release=4.0)
    wave = reverb(wave, decay=0.65, delay_ms=85, num_taps=9)

    return normalize(wave).astype(np.float32)
