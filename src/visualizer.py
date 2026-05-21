import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import spectrogram


def plot_waveform(signal, sample_rate, output_path):
    time = np.linspace(0, len(signal) / sample_rate, num=len(signal))

    plt.figure(figsize=(10, 4))
    plt.plot(time, signal)
    plt.title("Waveform")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Amplitude")
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()


def plot_fft(signal, sample_rate, output_path):
    n = len(signal)
    fft_values = np.fft.fft(signal)
    fft_freqs = np.fft.fftfreq(n, 1 / sample_rate)

    positive_freqs = fft_freqs[:n // 2]
    positive_fft = np.abs(fft_values[:n // 2])

    plt.figure(figsize=(10, 4))
    plt.plot(positive_freqs, positive_fft)
    plt.title("FFT Spectrum")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Magnitude")
    plt.xlim(0, 5000)
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()


def plot_spectrogram(signal, sample_rate, output_path):
    frequencies, times, sxx = spectrogram(signal, sample_rate)

    plt.figure(figsize=(10, 4))
    plt.pcolormesh(times, frequencies, 10 * np.log10(sxx + 1e-10), shading="gouraud")
    plt.title("Spectrogram")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Frequency (Hz)")
    plt.ylim(0, 5000)
    plt.colorbar(label="Power/Frequency (dB/Hz)")
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()