import sounddevice as sd


def play_audio(signal, sample_rate):
    """
    Üretilen sesi hoparlörden çalar.
    """

    sd.play(signal, sample_rate)

    sd.wait()