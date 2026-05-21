"""
Emotions subpackage — sound builders and the central emotion registry.

Each emotion module exposes a single public function `sound_<emotion>(duration)`
that returns a complete, normalized np.float32 audio signal.

EMOTION_MAP
-----------
Central registry mapping display names to their builder function,
GUI color, and short description.
"""

from emotional_sound_producer.emotions.calmness import sound_calmness
from emotional_sound_producer.emotions.happiness import sound_happiness
from emotional_sound_producer.emotions.fear import sound_fear
from emotional_sound_producer.emotions.sadness import sound_sadness

EMOTION_MAP = {
    "🌿 Sakinlik": (
        sound_calmness,
        "#89dceb",
        "Keman  ·  D Majör  ·  Vibrato",
    ),
    "☀️ Mutluluk": (
        sound_happiness,
        "#a6e3a1",
        "Kahkaha  ·  Kuşlar  ·  Bisiklet Zili",
    ),
    "😨 Korku": (
        sound_fear,
        "#f38ba8",
        "Derin Uğultu  ·  Koridor Yankısı",
    ),
    "🌧️ Üzüntü": (
        sound_sadness,
        "#89b4fa",
        "Piyano: Melodi  ·  Bas  ·  Yankı",
    ),
}

__all__ = [
    "EMOTION_MAP",
    "sound_calmness",
    "sound_happiness",
    "sound_fear",
    "sound_sadness",
]
