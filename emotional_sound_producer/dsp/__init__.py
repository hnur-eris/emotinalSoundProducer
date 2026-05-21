"""
DSP (Digital Signal Processing) subpackage.

Provides core audio primitives, envelope shaping, effects processing,
and virtual instrument tone generators.

Public API
----------
Core:
    make_time, fm_wave, normalize

Envelope:
    adsr_envelope

Effects:
    reverb, tremolo, pitch_glide

Instruments:
    violin_tone, piano_note
"""

from emotional_sound_producer.dsp.core import make_time, fm_wave, normalize
from emotional_sound_producer.dsp.envelope import adsr_envelope
from emotional_sound_producer.dsp.effects import reverb, tremolo, pitch_glide
from emotional_sound_producer.dsp.instruments import violin_tone, piano_note

__all__ = [
    "make_time",
    "fm_wave",
    "normalize",
    "adsr_envelope",
    "reverb",
    "tremolo",
    "pitch_glide",
    "violin_tone",
    "piano_note",
]
