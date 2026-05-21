EMOTION_PROFILES = {
    "calm": {
        "duration": 8,
        "amplitude": 0.45,
        "fade_in": 2.0,
        "fade_out": 2.5,
        "layers": [
            {"carrier_freq": 110, "modulator_freq": 22, "mod_index": 0.8, "amplitude": 0.45},
            {"carrier_freq": 220, "modulator_freq": 55, "mod_index": 1.2, "amplitude": 0.25},
            {"carrier_freq": 330, "modulator_freq": 44, "mod_index": 0.6, "amplitude": 0.15},
        ]
    },

    "happy": {
        "duration": 7,
        "amplitude": 0.55,
        "fade_in": 0.8,
        "fade_out": 1.5,
        "layers": [
            {"carrier_freq": 330, "modulator_freq": 110, "mod_index": 1.5, "amplitude": 0.35},
            {"carrier_freq": 440, "modulator_freq": 220, "mod_index": 2.0, "amplitude": 0.30},
            {"carrier_freq": 660, "modulator_freq": 165, "mod_index": 1.2, "amplitude": 0.20},
        ]
    },

    "fear": {
        "duration": 8,
        "amplitude": 0.5,
        "fade_in": 1.0,
        "fade_out": 3.0,
        "layers": [
            {"carrier_freq": 90, "modulator_freq": 37, "mod_index": 2.5, "amplitude": 0.45},
            {"carrier_freq": 180, "modulator_freq": 271, "mod_index": 4.5, "amplitude": 0.25},
            {"carrier_freq": 260, "modulator_freq": 413, "mod_index": 3.8, "amplitude": 0.18},
        ]
    },

    "sad": {
        "duration": 9,
        "amplitude": 0.42,
        "fade_in": 1.8,
        "fade_out": 3.5,
        "layers": [
            {"carrier_freq": 98, "modulator_freq": 49, "mod_index": 1.0, "amplitude": 0.45},
            {"carrier_freq": 196, "modulator_freq": 65, "mod_index": 1.4, "amplitude": 0.25},
            {"carrier_freq": 294, "modulator_freq": 73, "mod_index": 0.9, "amplitude": 0.15},
        ]
    }
}