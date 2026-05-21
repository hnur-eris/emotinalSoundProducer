"""
🌿 Sakinlik (Calmness) — Romantic Violin in D Major.

This module generates a warm, peaceful soundscape using three
layered violin simulations:

1. **Melody** — A slow, ascending D-major melody with deep vibrato
   and legato transitions. D major was chosen because it is
   historically considered the most "romantic" tonality, resonating
   beautifully on the violin's open D and A strings (Brahms,
   Tchaikovsky, Massenet all used D major for romantic expression).

2. **Drone** — A sustained D-major chord (D3 + A3 + F#3) with very
   slow tremolo, creating a meditative, warm foundation.

3. **Harmony** — Soft, low-register notes one octave below the melody,
   providing depth like a distant echo.

Signal chain:
    [3 layers mixed] → ADSR envelope → Concert hall reverb → Normalize
"""

import numpy as np

from emotional_sound_producer.config import SAMPLE_RATE
from emotional_sound_producer.dsp import (
    make_time,
    adsr_envelope,
    normalize,
    reverb,
    tremolo,
    violin_tone,
)


# D Major note frequencies (Hz)
_D_MAJOR_NOTES = {
    "D3": 146.83, "E3": 164.81, "F#3": 185.00, "G3": 196.00,
    "A3": 220.00, "B3": 246.94, "C#4": 277.18, "D4": 293.66,
    "E4": 329.63, "F#4": 369.99, "G4": 392.00, "A4": 440.00,
}


def _violin_melody(duration: float, amplitude: float = 0.58) -> np.ndarray:
    """
    Romantik keman melodisi — D majör, yükselen ve alçalan.

    Melodi karakteri:
    • Yavaş yükselen başlangıç → umut, açılım
    • Uzun tutulan notalar → duygunun içinde kalmak
    • Hafif iniş → huzurla kapanış
    • Notalar arası legato bağlantı → akışkan, kesintisiz
    """
    n = int(SAMPLE_RATE * duration)
    signal = np.zeros(n)

    # Romantik melodi: yavaş yükselen, geniş nefes alan
    # (nota, süre_sn, legato_overlap_sn)
    melody = [
        ("D4",  1.8, 0.12),   # Açılış — sakin, sıcak
        ("F#4", 1.5, 0.10),   # Yükseliş — romantik gerilim
        ("A4",  2.2, 0.15),   # Zirve — açık, parlak
        ("G4",  1.6, 0.12),   # Hafif iniş
        ("F#4", 1.4, 0.10),
        ("E4",  1.8, 0.12),   # Duraksamak
        ("D4",  1.5, 0.10),
        ("C#4", 1.6, 0.12),   # Minör dokunuş → derinlik
        ("D4",  1.4, 0.10),
        ("B3",  1.8, 0.12),
        ("A3",  2.5, 0.15),   # Uzun, sıcak
        ("D4",  2.8, 0.00),   # Kapanış — en uzun, sönüyor
    ]

    total = sum(d for _, d, _ in melody)
    scale = (duration * 0.88) / total
    pos = int(0.5 * SAMPLE_RATE)  # giriş sessizliği

    for note_name, note_dur, overlap in melody:
        freq = _D_MAJOR_NOTES[note_name]
        dur_s = note_dur * scale
        note_sig = violin_tone(
            freq, dur_s + 0.4,
            vibrato_rate=5.6,
            vibrato_depth=0.022,   # derin vibrato → romantik
            bow_pressure=0.55,
            amplitude=0.5,
        )
        note_len = min(len(note_sig), n - pos)
        if note_len <= 0:
            break
        signal[pos:pos + note_len] += note_sig[:note_len]
        # Legato: bir sonraki nota biraz önce başlar → akışkan geçiş
        pos += int((dur_s - overlap * scale) * SAMPLE_RATE)

    return signal * amplitude


def _violin_drone(duration: float, amplitude: float = 0.30) -> np.ndarray:
    """
    Keman drone zemini — sürekli, sıcak alt katman.
    Sanki ikinci bir keman uzaktan eşlik ediyor.

    D majör akor: D3 + A3 + F#3
    Çok yavaş vibrato → meditasyon, huzur hissi.
    """
    n = int(SAMPLE_RATE * duration)
    signal = np.zeros(n)

    # D majör akor bileşenleri
    d3 = violin_tone(146.83, duration, vibrato_rate=4.8,
                     vibrato_depth=0.012, bow_pressure=0.4, amplitude=0.42)
    a3 = violin_tone(220.00, duration, vibrato_rate=5.0,
                     vibrato_depth=0.014, bow_pressure=0.35, amplitude=0.32)
    fs3 = violin_tone(185.00, duration, vibrato_rate=4.5,
                      vibrato_depth=0.010, bow_pressure=0.30, amplitude=0.24)

    for layer in [d3, a3, fs3]:
        length = min(len(layer), n)
        signal[:length] += layer[:length]

    # Çok yavaş nefes gibi tremolo → huzur
    signal = tremolo(signal, rate_hz=0.12, depth=0.14)

    # Uzun zarf → sessizce başlar, sessizce biter
    signal = adsr_envelope(signal, attack=2.5, decay=0.8,
                           sustain_level=0.72, release=3.0)
    return signal * amplitude


def _violin_harmony(duration: float, amplitude: float = 0.22) -> np.ndarray:
    """
    Keman harmonik katmanı — melodinin bir oktav altında,
    çok hafif, arka planda.
    Sanki yankı değil, ruhun sesi gibi.
    """
    n = int(SAMPLE_RATE * duration)
    signal = np.zeros(n)

    harmony_notes = [
        ("A3",  220.00, 3.5),
        ("D4",  293.66, 3.0),
        ("F#3", 185.00, 3.5),
        ("E3",  164.81, 3.0),
        ("A3",  220.00, 4.0),
        ("D3",  146.83, 4.5),
    ]

    total = sum(d for _, _, d in harmony_notes)
    scale = (duration * 0.85) / total
    pos = int(1.0 * SAMPLE_RATE)

    for _name, freq, note_dur in harmony_notes:
        dur_s = note_dur * scale
        note_sig = violin_tone(
            freq, dur_s + 0.6,
            vibrato_rate=5.2,
            vibrato_depth=0.016,
            bow_pressure=0.40,
            amplitude=0.4,
        )
        note_len = min(len(note_sig), n - pos)
        if note_len <= 0:
            break
        signal[pos:pos + note_len] += note_sig[:note_len]
        pos += int(dur_s * SAMPLE_RATE)

    signal = adsr_envelope(signal, attack=1.5, decay=0.6,
                           sustain_level=0.65, release=2.5)
    return signal * amplitude


def sound_calmness(duration: float = 9.0) -> np.ndarray:
    """
    🌿 SAKİNLİK — Romantik Keman, 3 Boyut:

    1. Ana melodi  → D majör, yavaş yükselen romantik melodi
    2. Drone zemin → D majör akor, sürekli sıcak titreşim
    3. Harmonik    → alçak, arka planda eşlik

    D majör + derin vibrato + legato + konser salonu reverb
    = romantik, huzurlu, sıcak
    """
    n = int(SAMPLE_RATE * duration)
    wave = np.zeros(n)

    layers = [
        _violin_melody(duration, amplitude=0.58),
        _violin_drone(duration, amplitude=0.30),
        _violin_harmony(duration, amplitude=0.22),
    ]

    for layer in layers:
        length = min(len(layer), n)
        wave[:length] += layer[:length]

    # Çok yumuşak giriş ve uzun çıkış
    wave = adsr_envelope(wave, attack=1.5, decay=0.8,
                         sustain_level=0.88, release=3.0)

    # Konser salonu reverb → sıcak, geniş, romantik
    wave = reverb(wave, decay=0.58, delay_ms=75, num_taps=9)

    return normalize(wave).astype(np.float32)
