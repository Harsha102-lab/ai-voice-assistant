import tkinter as tk
from tkinter import ttk
from src.utils.settings import Settings


class SettingsWindow:
    def __init__(self, parent, settings: Settings, speech_output, on_save=None):
        self.settings = settings
        self.speech_output = speech_output
        self.on_save = on_save

        self.win = tk.Toplevel(parent)
        self.win.title("Settings")
        self.win.geometry("420x400")
        self.win.configure(bg="#1e1e2e")
        self.win.resizable(False, False)
        self.win.grab_set()

        tk.Label(
            self.win,
            text="Settings",
            font=("Helvetica", 16, "bold"),
            bg="#1e1e2e",
            fg="#cdd6f4",
        ).pack(pady=(15, 10))

        form = tk.Frame(self.win, bg="#1e1e2e")
        form.pack(padx=20, fill=tk.X)

        # Voice speed
        tk.Label(form, text="Voice Speed (words/min):", bg="#1e1e2e", fg="#cdd6f4",
                 font=("Helvetica", 11)).grid(row=0, column=0, sticky="w", pady=8)
        self.rate_var = tk.IntVar(value=self.settings.get("voice_rate"))
        rate_slider = tk.Scale(
            form, from_=100, to=300, orient=tk.HORIZONTAL,
            variable=self.rate_var, bg="#1e1e2e", fg="#cdd6f4",
            highlightthickness=0, troughcolor="#313244", length=180,
        )
        rate_slider.grid(row=0, column=1, pady=8)

        # Volume
        tk.Label(form, text="Volume (%):", bg="#1e1e2e", fg="#cdd6f4",
                 font=("Helvetica", 11)).grid(row=1, column=0, sticky="w", pady=8)
        self.volume_var = tk.IntVar(value=int(self.settings.get("voice_volume") * 100))
        volume_slider = tk.Scale(
            form, from_=0, to=100, orient=tk.HORIZONTAL,
            variable=self.volume_var, bg="#1e1e2e", fg="#cdd6f4",
            highlightthickness=0, troughcolor="#313244", length=180,
        )
        volume_slider.grid(row=1, column=1, pady=8)

        # Voice selection
        tk.Label(form, text="Voice:", bg="#1e1e2e", fg="#cdd6f4",
                 font=("Helvetica", 11)).grid(row=2, column=0, sticky="w", pady=8)
        voices = self.speech_output.get_voices()
        self.voice_var = tk.StringVar()
        voice_combo = ttk.Combobox(
            form, textvariable=self.voice_var,
            values=voices, state="readonly", width=25,
        )
        current_idx = self.settings.get("voice_index")
        if voices:
            voice_combo.current(current_idx if current_idx < len(voices) else 0)
        voice_combo.grid(row=2, column=1, pady=8)

        # Listen duration
        tk.Label(form, text="Listen Duration (sec):", bg="#1e1e2e", fg="#cdd6f4",
                 font=("Helvetica", 11)).grid(row=3, column=0, sticky="w", pady=8)
        self.duration_var = tk.IntVar(value=int(self.settings.get("listen_duration")))
        duration_slider = tk.Scale(
            form, from_=3, to=10, orient=tk.HORIZONTAL,
            variable=self.duration_var, bg="#1e1e2e", fg="#cdd6f4",
            highlightthickness=0, troughcolor="#313244", length=180,
        )
        duration_slider.grid(row=3, column=1, pady=8)

        # Wake word
        tk.Label(form, text="Wake Word:", bg="#1e1e2e", fg="#cdd6f4",
                 font=("Helvetica", 11)).grid(row=4, column=0, sticky="w", pady=8)
        current_wake = self.settings.get("wake_words")[0]
        self.wake_var = tk.StringVar(value=current_wake)
        tk.Entry(
            form, textvariable=self.wake_var,
            font=("Helvetica", 11), bg="#313244", fg="#cdd6f4",
            insertbackground="#cdd6f4", borderwidth=0, width=26,
        ).grid(row=4, column=1, pady=8, ipady=4)

        # Save button
        tk.Button(
            self.win,
            text="Save Settings",
            font=("Helvetica", 12, "bold"),
            bg="#a6e3a1",
            fg="#1e1e2e",
            borderwidth=0,
            padx=20,
            pady=6,
            command=self.save,
        ).pack(pady=15)

    def save(self):
        voices = self.speech_output.get_voices()
        selected_voice = self.voice_var.get()
        voice_index = voices.index(selected_voice) if selected_voice in voices else 0

        self.settings.set("voice_rate", self.rate_var.get())
        self.settings.set("voice_volume", self.volume_var.get() / 100.0)
        self.settings.set("voice_index", voice_index)
        self.settings.set("listen_duration", float(self.duration_var.get()))
        self.settings.set("wake_words", [self.wake_var.get().strip().lower()])
        self.settings.save()

        self.speech_output.reload_settings()

        if self.on_save:
            self.on_save()

        self.win.destroy()