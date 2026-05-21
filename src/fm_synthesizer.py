import numpy as np


SAMPLE_RATE = 44100


def generate_fm_layer(carrier_freq, modulator_freq, mod_index, duration, amplitude):
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False)

    modulator = mod_index * np.sin(2 * np.pi * modulator_freq * t)

    signal = amplitude * np.sin(
        2 * np.pi * carrier_freq * t + modulator
    )

    return signal


def generate_layered_fm_sound(profile):
    duration = profile["duration"]
    layers = profile["layers"]

    final_signal = np.zeros(int(SAMPLE_RATE * duration))

    for layer in layers:
        layer_signal = generate_fm_layer(
            carrier_freq=layer["carrier_freq"],
            modulator_freq=layer["modulator_freq"],
            mod_index=layer["mod_index"],
            duration=duration,
            amplitude=layer["amplitude"]
        )

        final_signal += layer_signal

    final_signal = final_signal / len(layers)

    final_signal = final_signal * profile["amplitude"]

    return final_signal, SAMPLE_RATE