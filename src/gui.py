from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QComboBox
)

from PyQt5.QtCore import Qt

from src.emotion_profiles import EMOTION_PROFILES
from src.fm_synthesizer import generate_layered_fm_sound
from src.envelope import apply_fade_envelope
from src.audio_exporter import save_wav
from src.visualizer import plot_waveform, plot_fft, plot_spectrogram
from src.player import play_audio

from src.effects import (
    apply_lowpass_filter,
    add_noise_texture,
    apply_tremolo,
    apply_simple_reverb
)


class EmotionSynthGUI(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Emotion Based FM Synthesizer")
        self.setGeometry(300, 300, 500, 300)

        layout = QVBoxLayout()

        title = QLabel("Emotion Based Ambient Sound Generator")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold;")

        self.emotion_box = QComboBox()
        self.emotion_box.addItems(list(EMOTION_PROFILES.keys()))

        self.generate_button = QPushButton("Generate Sound")
        self.generate_button.clicked.connect(self.generate_sound)

        self.status_label = QLabel("Ready")
        self.status_label.setAlignment(Qt.AlignCenter)

        layout.addWidget(title)
        layout.addWidget(QLabel("Select Emotion:"))
        layout.addWidget(self.emotion_box)
        layout.addWidget(self.generate_button)
        layout.addWidget(self.status_label)

        self.setLayout(layout)

    def generate_sound(self):

        emotion = self.emotion_box.currentText()

        profile = EMOTION_PROFILES[emotion]

        self.status_label.setText(f"Generating {emotion} sound...")

        signal, sample_rate = generate_layered_fm_sound(profile)

        signal = apply_fade_envelope(
            signal,
            sample_rate,
            fade_in=profile["fade_in"],
            fade_out=profile["fade_out"]
        )

        signal = apply_lowpass_filter(
            signal,
            cutoff_freq=2500,
            sample_rate=sample_rate
        )

        signal = add_noise_texture(
            signal,
            noise_level=0.003
        )

        signal = apply_tremolo(
            signal,
            sample_rate,
            rate=3,
            depth=0.15
        )

        signal = apply_simple_reverb(
            signal,
            decay=0.25,
            delay=0.04,
            sample_rate=sample_rate
        )

        wav_path = f"data/output/{emotion}.wav"

        save_wav(wav_path, signal, sample_rate)

        plot_waveform(
            signal,
            sample_rate,
            f"data/output/{emotion}_waveform.png"
        )

        plot_fft(
            signal,
            sample_rate,
            f"data/output/{emotion}_fft.png"
        )

        plot_spectrogram(
            signal,
            sample_rate,
            f"data/output/{emotion}_spectrogram.png"
        )

        play_audio(signal, sample_rate)

        self.status_label.setText(
            f"{emotion} sound generated successfully."
        )