from scipy.io.wavfile import write
import numpy as np


def normalize_audio(signal):
    """
    Ses sinyalini -1 ile +1 aralığına normalize eder.
    """

    max_value = np.max(np.abs(signal))

    if max_value == 0:
        return signal

    return signal / max_value


def save_wav(file_path, signal, sample_rate):
    """
    Normalize edilmiş ses sinyalini WAV formatında kaydeder.
    """

    normalized_signal = normalize_audio(signal)

    int_signal = np.int16(normalized_signal * 32767)

    write(file_path, sample_rate, int_signal)