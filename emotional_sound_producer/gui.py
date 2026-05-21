"""
GUI module — Tkinter-based graphical interface for the Emotional Sound Producer.

Provides:
- Emotion selection buttons (equal size, aligned in a uniform grid)
- Real-time status updates during sound generation and playback
- Stop button to interrupt playback
- "Generate Graphs" button that renders frequency spectrum, amplitude
  envelope, and spectrogram inline in a tabbed panel on the right
"""

import threading
import tkinter as tk
from tkinter import ttk

import sounddevice as sd
from PIL import Image, ImageTk

from emotional_sound_producer.config import SAMPLE_RATE
from emotional_sound_producer.emotions import EMOTION_MAP
from emotional_sound_producer.analysis.graphs import export_all_graphs


# ── State ────────────────────────────────────────────────────

_last_emotion: str | None = None
_last_wave = None

# Keep PhotoImage references alive (prevents garbage-collection blanking)
_photo_cache: list = []


# ── Playback ─────────────────────────────────────────────────


def _play_emotion(name: str, status_label: tk.Label) -> None:
    """Build the emotion's sound and play it in a background thread."""
    global _last_emotion, _last_wave

    builder, _, _ = EMOTION_MAP[name]
    status_label.config(text=f"⏳  {name} oluşturuluyor...")

    def _play():
        global _last_emotion, _last_wave
        wave = builder()
        _last_emotion = name
        _last_wave = wave
        status_label.config(text=f"▶️   {name} çalıyor...")
        sd.stop()
        sd.play(wave, samplerate=SAMPLE_RATE)
        sd.wait()
        status_label.config(text="✅  Hazır — bir duygu seçin")

    threading.Thread(target=_play, daemon=True).start()


def _show_graphs(notebook: ttk.Notebook, paths: list[str]) -> None:
    """Load PNGs and display them inside the notebook tabs (main-thread only)."""
    global _photo_cache
    _photo_cache.clear()

    for tab_id, path in zip(notebook.tabs(), paths):
        tab = notebook.nametowidget(tab_id)
        for child in tab.winfo_children():
            child.destroy()

        # Scale image to the current tab width (fall back to 800 px)
        tab.update_idletasks()
        display_w = max(tab.winfo_width(), 800)

        img = Image.open(path)
        scale = display_w / img.width
        img = img.resize((display_w, int(img.height * scale)), Image.LANCZOS)

        photo = ImageTk.PhotoImage(img)
        _photo_cache.append(photo)

        tk.Label(tab, image=photo, bg="#181825", anchor="center").pack(
            fill="both", expand=True
        )


def _export_graphs(status_label: tk.Label, notebook: ttk.Notebook) -> None:
    """Generate graphs, save PNGs, then display them in the notebook."""
    if _last_emotion is None or _last_wave is None:
        status_label.config(text="⚠️  Önce bir duygu çalın!")
        return

    emotion_name = _last_emotion
    wave = _last_wave
    status_label.config(text=f"📊  {emotion_name} grafikleri oluşturuluyor...")

    def _run():
        try:
            paths = export_all_graphs(emotion_name, wave)
            notebook.after(0, lambda: _show_graphs(notebook, paths))
            status_label.config(text=f"✅  {emotion_name} — grafikler gösteriliyor")
        except Exception as exc:
            status_label.config(text=f"❌  Grafik hatası: {exc}")

    threading.Thread(target=_run, daemon=True).start()


# ── GUI Construction ─────────────────────────────────────────


def launch_gui() -> None:
    """Build and launch the main Tkinter window (fully responsive)."""
    root = tk.Tk()
    root.title("🎵 Psikolojik FM Sentezleyici")
    root.geometry("960x580")
    root.minsize(600, 480)
    root.configure(bg="#1e1e2e")
    root.resizable(True, True)

    # col 0 = controls (fixed width), col 1 = graph panel (expands)
    root.columnconfigure(0, weight=0, minsize=340)
    root.columnconfigure(1, weight=1)
    root.rowconfigure(0, weight=1)

    # ════════════════════════════════════════════════════
    # LEFT PANEL — controls
    # ════════════════════════════════════════════════════
    left = tk.Frame(root, bg="#1e1e2e")
    left.grid(row=0, column=0, sticky="nsew")
    left.columnconfigure(0, weight=1)
    left.rowconfigure(0, weight=0)   # title
    left.rowconfigure(1, weight=0)   # subtitle
    left.rowconfigure(2, weight=0)   # status
    left.rowconfigure(3, weight=1)   # buttons (grows)
    left.rowconfigure(4, weight=0)   # separator
    left.rowconfigure(5, weight=0)   # action buttons
    left.rowconfigure(6, weight=0)   # footer

    tk.Label(
        left,
        text="🎵 Psikolojik FM Sentezleyici",
        font=("Helvetica", 14, "bold"),
        bg="#1e1e2e", fg="#cdd6f4",
        anchor="w",
    ).grid(row=0, column=0, sticky="ew", pady=(20, 4), padx=18)

    tk.Label(
        left,
        text="Gerçek dünya seslerine dayalı duygu tasarımı",
        font=("Helvetica", 9),
        bg="#1e1e2e", fg="#6c7086",
        anchor="w",
    ).grid(row=1, column=0, sticky="ew", padx=18)

    status = tk.Label(
        left,
        text="✅  Hazır — bir duygu seçin",
        font=("Helvetica", 9, "italic"),
        bg="#1e1e2e", fg="#a6adc8",
        anchor="w",
    )
    status.grid(row=2, column=0, sticky="ew", pady=(8, 8), padx=18)

    # ── Emotion buttons ───────────────────────────────
    # All buttons live in the same grid container so column 0 is shared —
    # the widest label drives the column width and every button matches it.
    btn_container = tk.Frame(left, bg="#1e1e2e")
    btn_container.grid(row=3, column=0, sticky="nsew", padx=18)
    btn_container.columnconfigure(0, weight=1, uniform="emobtn")  # button column
    btn_container.columnconfigure(1, weight=1)                    # desc column
    for r in range(len(EMOTION_MAP)):
        btn_container.rowconfigure(r, weight=1, uniform="emorow")

    for row_idx, (emotion, (_, color, desc)) in enumerate(EMOTION_MAP.items()):
        tk.Button(
            btn_container,
            text=emotion,
            font=("Helvetica", 12, "bold"),
            bg=color, fg="#1e1e2e",
            activebackground="#313244",
            relief="flat",
            cursor="hand2",
            anchor="center",
            command=lambda e=emotion: _play_emotion(e, status),
        ).grid(row=row_idx, column=0, sticky="ew", padx=(0, 10), pady=5, ipady=8)

        tk.Label(
            btn_container,
            text=desc,
            font=("Helvetica", 9),
            bg="#1e1e2e", fg="#a6adc8",
            anchor="w",
            justify="left",
            wraplength=155,
        ).grid(row=row_idx, column=1, sticky="ew", pady=5)

    # Separator
    tk.Frame(left, bg="#313244", height=1).grid(
        row=4, column=0, sticky="ew", padx=14, pady=10
    )

    # ── Action buttons ────────────────────────────────
    act = tk.Frame(left, bg="#1e1e2e")
    act.grid(row=5, column=0, sticky="ew", padx=18, pady=(0, 6))
    act.columnconfigure(0, weight=1)
    act.columnconfigure(1, weight=1)

    # Defined before notebook; command is patched below after notebook exists
    graph_btn = tk.Button(
        act,
        text="📊 Grafik Oluştur",
        font=("Helvetica", 10),
        bg="#a6e3a1", fg="#1e1e2e",
        relief="flat", cursor="hand2",
    )
    graph_btn.grid(row=0, column=0, sticky="ew", padx=(0, 5), ipady=5)

    tk.Button(
        act,
        text="⏹  Durdur",
        font=("Helvetica", 10),
        bg="#45475a", fg="#cdd6f4",
        relief="flat", cursor="hand2",
        command=lambda: [sd.stop(), status.config(text="⏹  Durduruldu")],
    ).grid(row=0, column=1, sticky="ew", padx=(5, 0), ipady=5)

    tk.Label(
        left,
        text="🎧  Kulaklıkla dinlemek etkiyi artırır",
        font=("Helvetica", 8),
        bg="#1e1e2e", fg="#45475a",
        anchor="w",
    ).grid(row=6, column=0, sticky="ew", pady=(6, 14), padx=18)

    # ════════════════════════════════════════════════════
    # RIGHT PANEL — inline graph notebook
    # ════════════════════════════════════════════════════
    right = tk.Frame(root, bg="#181825")
    right.grid(row=0, column=1, sticky="nsew")
    right.columnconfigure(0, weight=1)
    right.rowconfigure(0, weight=1)

    style = ttk.Style()
    style.theme_use("default")
    style.configure("Graph.TNotebook",       background="#181825", borderwidth=0)
    style.configure("Graph.TNotebook.Tab",   background="#313244", foreground="#cdd6f4",
                    padding=[10, 5], font=("Helvetica", 9))
    style.map("Graph.TNotebook.Tab",
              background=[("selected", "#1e1e2e")],
              foreground=[("selected", "#cdd6f4")])

    notebook = ttk.Notebook(right, style="Graph.TNotebook")
    notebook.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)

    for tab_name in ["📈 Frekans Spektrumu", "〰️ Genlik Zarfı", "🌈 Spektrogram"]:
        tab_frame = tk.Frame(notebook, bg="#181825")
        tab_frame.columnconfigure(0, weight=1)
        tab_frame.rowconfigure(0, weight=1)
        tk.Label(
            tab_frame,
            text=(
                "Grafikleri görmek için bir duygu çalın,\n"
                "ardından  📊 Grafik Oluştur  butonuna tıklayın."
            ),
            font=("Helvetica", 11),
            bg="#181825", fg="#45475a",
            justify="center",
        ).grid(row=0, column=0)
        notebook.add(tab_frame, text=tab_name)

    # Wire up the graph button now that notebook exists
    graph_btn.config(command=lambda: _export_graphs(status, notebook))

    root.mainloop()
