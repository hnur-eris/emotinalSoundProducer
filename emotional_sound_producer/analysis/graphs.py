"""
Audio analysis graph generation — frequency spectrum, amplitude envelope,
and spectrogram visualizations exported as PNG files.

This module provides three types of analysis plots for any generated
audio signal:

1. **Frequency Spectrum** — FFT magnitude (dB) vs. frequency (Hz).
   Shows which frequencies are present and their relative strengths.

2. **Amplitude Envelope** — Signal amplitude and RMS energy over time.
   Reveals the ADSR shape and dynamic contour of the sound.

3. **Spectrogram** — Time-frequency heatmap showing how the frequency
   content evolves over the duration of the sound.

All plots are saved as high-resolution PNG files (150 DPI) in the
specified output directory.
"""

import os
import re

import numpy as np
import matplotlib

matplotlib.use("Agg")  # Non-interactive backend — no GUI window
import matplotlib.pyplot as plt
from scipy.signal import spectrogram as scipy_spectrogram

from emotional_sound_producer.config import SAMPLE_RATE


# ── Plot styling ─────────────────────────────────────────────

_PLOT_STYLE = {
    "figure.facecolor": "#1e1e2e",
    "axes.facecolor": "#181825",
    "axes.edgecolor": "#6c7086",
    "axes.labelcolor": "#cdd6f4",
    "text.color": "#cdd6f4",
    "xtick.color": "#a6adc8",
    "ytick.color": "#a6adc8",
    "grid.color": "#313244",
    "grid.alpha": 0.5,
}


def _sanitize_filename(name: str) -> str:
    """Convert an emotion display name to a safe filename component."""
    # Remove emoji and special characters
    clean = re.sub(r"[^\w\s-]", "", name, flags=re.UNICODE)
    clean = clean.strip().lower().replace(" ", "_")
    return clean or "unknown"


# ── Individual plot functions ────────────────────────────────


def plot_frequency_spectrum(
    signal: np.ndarray,
    sample_rate: int,
    title: str,
    filepath: str,
) -> None:
    """
    Generate and save a frequency spectrum plot (FFT magnitude in dB).

    Computes the one-sided FFT of the signal, converts to dB scale,
    and plots magnitude vs. frequency. The x-axis is limited to
    0–8000 Hz to focus on the audible range where most musical
    content resides.

    Parameters
    ----------
    signal : np.ndarray
        Audio signal (1-D array).
    sample_rate : int
        Sampling rate in Hz.
    title : str
        Plot title.
    filepath : str
        Output path for the PNG file.
    """
    with plt.rc_context(_PLOT_STYLE):
        fig, ax = plt.subplots(figsize=(12, 5))

        # Compute one-sided FFT
        n = len(signal)
        fft_vals = np.fft.rfft(signal)
        fft_freqs = np.fft.rfftfreq(n, d=1.0 / sample_rate)
        magnitude = np.abs(fft_vals)

        # Convert to dB (avoid log(0))
        magnitude_db = 20 * np.log10(magnitude + 1e-12)

        ax.plot(fft_freqs, magnitude_db, color="#89b4fa", linewidth=0.5, alpha=0.9)
        ax.fill_between(fft_freqs, magnitude_db, alpha=0.15, color="#89b4fa")

        ax.set_xlim(0, 8000)
        ax.set_xlabel("Frekans (Hz)", fontsize=11)
        ax.set_ylabel("Büyüklük (dB)", fontsize=11)
        ax.set_title(f"Frekans Spektrumu — {title}", fontsize=13, fontweight="bold")
        ax.grid(True, linewidth=0.4)

        fig.tight_layout()
        fig.savefig(filepath, dpi=150, bbox_inches="tight")
        plt.close(fig)


def plot_amplitude_envelope(
    signal: np.ndarray,
    sample_rate: int,
    title: str,
    filepath: str,
) -> None:
    """
    Generate and save an amplitude envelope plot.

    Plots the raw waveform amplitude and overlays a smoothed
    RMS envelope (20 ms window) to clearly show the ADSR shape
    and dynamic evolution of the sound.

    Parameters
    ----------
    signal : np.ndarray
        Audio signal (1-D array).
    sample_rate : int
        Sampling rate in Hz.
    title : str
        Plot title.
    filepath : str
        Output path for the PNG file.
    """
    with plt.rc_context(_PLOT_STYLE):
        fig, ax = plt.subplots(figsize=(12, 5))

        t = np.linspace(0, len(signal) / sample_rate, len(signal))

        # Raw waveform (semi-transparent)
        ax.plot(t, signal, color="#a6adc8", linewidth=0.3, alpha=0.35, label="Dalga Formu")

        # RMS envelope (20 ms window)
        window_size = int(0.02 * sample_rate)
        if window_size > 0 and len(signal) > window_size:
            rms = np.sqrt(
                np.convolve(signal ** 2, np.ones(window_size) / window_size, mode="same")
            )
            ax.plot(t, rms, color="#f38ba8", linewidth=1.5, alpha=0.9, label="RMS Zarfı")
            ax.plot(t, -rms, color="#f38ba8", linewidth=1.5, alpha=0.9)

        ax.set_xlabel("Zaman (s)", fontsize=11)
        ax.set_ylabel("Genlik", fontsize=11)
        ax.set_title(f"Genlik Zarfı — {title}", fontsize=13, fontweight="bold")
        ax.legend(loc="upper right", fontsize=9, framealpha=0.3)
        ax.grid(True, linewidth=0.4)

        fig.tight_layout()
        fig.savefig(filepath, dpi=150, bbox_inches="tight")
        plt.close(fig)


def plot_spectrogram(
    signal: np.ndarray,
    sample_rate: int,
    title: str,
    filepath: str,
) -> None:
    """
    Generate and save a spectrogram (time-frequency heatmap).

    Uses scipy.signal.spectrogram with a Hann window:
    - nperseg = 2048 samples (~46 ms at 44100 Hz)
    - noverlap = 1536 samples (75% overlap for smooth time resolution)

    The magnitude is displayed in dB scale with a colormap ranging
    from the noise floor to the peak value.

    Parameters
    ----------
    signal : np.ndarray
        Audio signal (1-D array).
    sample_rate : int
        Sampling rate in Hz.
    title : str
        Plot title.
    filepath : str
        Output path for the PNG file.
    """
    with plt.rc_context(_PLOT_STYLE):
        fig, ax = plt.subplots(figsize=(12, 6))

        freqs, times, Sxx = scipy_spectrogram(
            signal,
            fs=sample_rate,
            window="hann",
            nperseg=2048,
            noverlap=1536,
        )

        # Convert to dB
        Sxx_db = 10 * np.log10(Sxx + 1e-12)

        im = ax.pcolormesh(
            times, freqs, Sxx_db,
            shading="gouraud",
            cmap="magma",
            vmin=Sxx_db.max() - 80,  # 80 dB dynamic range
            vmax=Sxx_db.max(),
        )

        ax.set_ylim(0, 6000)
        ax.set_xlabel("Zaman (s)", fontsize=11)
        ax.set_ylabel("Frekans (Hz)", fontsize=11)
        ax.set_title(f"Spektrogram — {title}", fontsize=13, fontweight="bold")

        cbar = fig.colorbar(im, ax=ax, pad=0.02)
        cbar.set_label("Güç (dB)", fontsize=10)

        fig.tight_layout()
        fig.savefig(filepath, dpi=150, bbox_inches="tight")
        plt.close(fig)


# ── Orchestrator ─────────────────────────────────────────────


def export_all_graphs(
    emotion_name: str,
    signal: np.ndarray,
    sample_rate: int = SAMPLE_RATE,
    output_dir: str = "exports",
) -> list[str]:
    """
    Generate all three analysis graphs for an emotion's audio signal.

    Creates the output directory if it doesn't exist, then saves:
    - <name>_frequency_spectrum.png
    - <name>_amplitude_envelope.png
    - <name>_spectrogram.png

    Parameters
    ----------
    emotion_name : str
        Display name of the emotion (e.g., "🌿 Sakinlik").
    signal : np.ndarray
        The generated audio signal.
    sample_rate : int
        Sampling rate in Hz (default: SAMPLE_RATE from config).
    output_dir : str
        Directory to save the PNG files (default: "exports").

    Returns
    -------
    list[str]
        List of file paths for the generated PNG files.
    """
    os.makedirs(output_dir, exist_ok=True)

    safe_name = _sanitize_filename(emotion_name)
    paths = []

    plotters = [
        ("frequency_spectrum", plot_frequency_spectrum),
        ("amplitude_envelope", plot_amplitude_envelope),
        ("spectrogram", plot_spectrogram),
    ]

    for suffix, plot_fn in plotters:
        filepath = os.path.join(output_dir, f"{safe_name}_{suffix}.png")
        plot_fn(signal, sample_rate, emotion_name, filepath)
        paths.append(filepath)

    return paths
