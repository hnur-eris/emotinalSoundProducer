import numpy as np
from scipy.signal import butter, lfilter


def apply_lowpass_filter(signal, cutoff_freq, sample_rate, order=4):
    """
    Sert frekansları azaltır.
    Daha yumuşak ambient karakter oluşturur.
    """

    nyquist = 0.5 * sample_rate

    normalized_cutoff = cutoff_freq / nyquist

    b, a = butter(order, normalized_cutoff, btype='low')

    filtered_signal = lfilter(b, a, signal)

    return filtered_signal


def add_noise_texture(signal, noise_level=0.01):
    """
    Hafif ambient noise ekler.
    """

    noise = np.random.normal(0, noise_level, len(signal))

    return signal + noise


def apply_tremolo(signal, sample_rate, rate=4, depth=0.3):
    """
    Hafif ses dalgalanması oluşturur.
    """

    t = np.linspace(0, len(signal) / sample_rate, len(signal))

    modulation = 1 + depth * np.sin(2 * np.pi * rate * t)

    return signal * modulation


def apply_simple_reverb(signal, decay=0.3, delay=0.03, sample_rate=44100):
    """
    Basit echo/reverb efekti.
    """

    delay_samples = int(delay * sample_rate)

    reverb_signal = np.copy(signal)

    for i in range(delay_samples, len(signal)):
        reverb_signal[i] += decay * signal[i - delay_samples]

    return reverb_signal