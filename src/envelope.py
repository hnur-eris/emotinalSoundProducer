import numpy as np


def apply_fade_envelope(signal, sample_rate, fade_in=1.0, fade_out=1.5):
    """
    Sese fade-in ve fade-out envelope uygular.
    Böylece ses aniden başlamaz ve aniden bitmez.
    """

    total_samples = len(signal)

    fade_in_samples = int(fade_in * sample_rate)
    fade_out_samples = int(fade_out * sample_rate)

    envelope = np.ones(total_samples)

    envelope[:fade_in_samples] = np.linspace(0, 1, fade_in_samples)
    envelope[-fade_out_samples:] = np.linspace(1, 0, fade_out_samples)

    return signal * envelope