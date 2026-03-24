import threading
import tkinter as tk
from tkinter import scrolledtext

from src.core.assistant import Assistant
from src.voice.speech_input import SpeechInput
from src.voice.speech_output import SpeechOutput
from src.voice.wake_word import WakeWordDetector
from src.nlp.ai_intent_recognizer import AIIntentRecognizer
from src.commands.command_handler import CommandHandler
from src.utils.history import ConversationHistory
from src.utils.settings import Settings
from src.gui.settings_window import SettingsWindow


def create_assistant(settings: Settings) -> Assistant:
    return Assistant(
        SpeechInput(),
        SpeechOutput(settings),
        AIIntentRecognizer(),
        CommandHandler(),
    )


class AssistantApp:
    def __init__(self, root: tk.Tk, assistant: Assistant, settings: Settings):
        self.root = root
        self.assistant = assistant
        self.settings = settings
        self.wake_detector = WakeWordDetector()
        self.history = ConversationHistory()
        self.is_listening = False
        self.wake_word_active = False

        self.root.title("AI Voice Assistant")
        self.root.geometry("600x600")
        self.root.configure(bg="#1e1e2e")
        self.root.resizable(False, False)

        # Title bar
        title_frame = tk.Frame(root, bg="#1e1e2e")
        title_frame.pack(fill=tk.X, padx=15, pady=(15, 5))

        tk.Label(
            title_frame,
            text="AI Voice Assistant",
            font=("Helvetica", 18, "bold"),
            bg="#1e1e2e",
            fg="#cdd6f4",
        ).pack(side=tk.LEFT)

        tk.Button(
            title_frame,
            text="⚙ Settings",
            font=("Helvetica", 10),
            bg="#45475a",
            fg="#cdd6f4",
            activebackground="#585b70",
            borderwidth=0,
            padx=10,
            pady=4,
            command=self.open_settings,
        ).pack(side=tk.RIGHT)

        # Chat display
        self.chat_box = scrolledtext.ScrolledText(
            root,
            wrap=tk.WORD,
            width=68,
            height=17,
            font=("Helvetica", 11),
            bg="#313244",
            fg="#cdd6f4",
            state=tk.DISABLED,
            borderwidth=0,
        )
        self.chat_box.pack(padx=15, pady=10)

        # Status label
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(
            root,
            textvariable=self.status_var,
            font=("Helvetica", 10, "italic"),
            bg="#1e1e2e",
            fg="#a6e3a1",
        ).pack()

        # Text input
        input_frame = tk.Frame(root, bg="#1e1e2e")
        input_frame.pack(pady=8, padx=15, fill=tk.X)

        self.text_input = tk.Entry(
            input_frame,
            font=("Helvetica", 12),
            bg="#313244",
            fg="#cdd6f4",
            insertbackground="#cdd6f4",
            borderwidth=0,
            width=45,
        )
        self.text_input.pack(side=tk.LEFT, padx=(0, 8), ipady=6)
        self.text_input.bind("<Return>", self.on_text_submit)

        tk.Button(
            input_frame,
            text="Send",
            font=("Helvetica", 11),
            bg="#89b4fa",
            fg="#1e1e2e",
            activebackground="#74c7ec",
            borderwidth=0,
            padx=12,
            command=self.on_text_submit,
        ).pack(side=tk.LEFT)

        # Buttons
        btn_frame = tk.Frame(root, bg="#1e1e2e")
        btn_frame.pack(pady=8)

        self.voice_btn = tk.Button(
            btn_frame,
            text="🎤 Speak",
            font=("Helvetica", 12, "bold"),
            bg="#a6e3a1",
            fg="#1e1e2e",
            activebackground="#94e2d5",
            borderwidth=0,
            padx=16,
            pady=6,
            command=self.on_voice_click,
        )
        self.voice_btn.pack(side=tk.LEFT, padx=8)

        self.wake_btn = tk.Button(
            btn_frame,
            text="💤 Wake Word: OFF",
            font=("Helvetica", 12, "bold"),
            bg="#45475a",
            fg="#cdd6f4",
            activebackground="#585b70",
            borderwidth=0,
            padx=16,
            pady=6,
            command=self.toggle_wake_word,
        )
        self.wake_btn.pack(side=tk.LEFT, padx=8)

        # Log path
        tk.Label(
            root,
            text=f"Log: {self.history.get_log_path()}",
            font=("Helvetica", 8),
            bg="#1e1e2e",
            fg="#585b70",
        ).pack(pady=(4, 0))

    def append_chat(self, sender: str, message: str, log: bool = True):
        self.chat_box.configure(state=tk.NORMAL)
        self.chat_box.insert(tk.END, f"{sender}: {message}\n\n")
        self.chat_box.configure(state=tk.DISABLED)
        self.chat_box.see(tk.END)
        if log and sender in ("You", "Assistant"):
            self.history.log(sender, message)

    def set_status(self, text: str):
        self.status_var.set(text)

    def open_settings(self):
        def on_save():
            wake_words = self.settings.get("wake_words")
            self.wake_detector.update_wake_words(wake_words)
            self.append_chat("System", "Settings saved.", log=False)
        SettingsWindow(
            self.root,
            self.settings,
            self.assistant.speech_output,
            on_save=on_save,
        )

    def process_text(self, user_text: str):
        if not user_text.strip():
            return
        self.append_chat("You", user_text)
        if user_text.lower() in ("exit", "quit", "bye"):
            self.append_chat("Assistant", "Goodbye!")
            self.assistant.speech_output.speak("Goodbye!")
            self.root.after(1500, self.root.destroy)
            return
        self.set_status("Processing...")
        response = self.assistant.handle_text(user_text)
        self.append_chat("Assistant", response)
        self.set_status("Ready" if not self.wake_word_active else "Waiting for wake word...")

    def on_text_submit(self, event=None):
        user_text = self.text_input.get().strip()
        self.text_input.delete(0, tk.END)
        if user_text:
            threading.Thread(
                target=self.process_text, args=(user_text,), daemon=True
            ).start()

    def on_voice_click(self):
        if self.is_listening:
            return
        self.is_listening = True
        self.voice_btn.configure(text="🔴 Listening...", bg="#f38ba8")
        self.set_status("Listening...")
        threading.Thread(target=self._listen_thread, daemon=True).start()

    def _listen_thread(self):
        duration = self.settings.get("listen_duration")
        user_text = self.assistant.speech_input.listen(duration=duration)
        self.is_listening = False
        self.root.after(0, lambda: self.voice_btn.configure(
            text="🎤 Speak", bg="#a6e3a1"
        ))
        if user_text:
            self.root.after(0, lambda: self.process_text(user_text))
        else:
            self.root.after(0, lambda: self.set_status("Ready"))

    def toggle_wake_word(self):
        if self.wake_word_active:
            self.wake_word_active = False
            self.wake_btn.configure(
                text="💤 Wake Word: OFF", bg="#45475a", fg="#cdd6f4"
            )
            self.set_status("Ready")
            self.append_chat("System", "Wake word detection disabled.", log=False)
        else:
            self.wake_word_active = True
            self.wake_btn.configure(
                text="👂 Wake Word: ON", bg="#f9e2af", fg="#1e1e2e"
            )
            self.set_status("Waiting for wake word...")
            wake_words = self.settings.get("wake_words")
            self.wake_detector.update_wake_words(wake_words)
            self.append_chat(
                "System", f"Say '{wake_words[0]}' to activate.", log=False
            )
            threading.Thread(
                target=self._wake_word_loop, daemon=True
            ).start()

    def _wake_word_loop(self):
        while self.wake_word_active:
            detected = self.wake_detector.listen_for_wake_word()

            if not self.wake_word_active:
                break

            if detected:
                self.root.after(0, lambda: self.set_status(
                    "Wake word detected! Listening for command..."
                ))
                self.root.after(0, lambda: self.append_chat(
                    "System", "Wake word detected!", log=False
                ))
                self.assistant.speech_output.speak("Yes?")
                duration = self.settings.get("listen_duration")
                user_text = self.assistant.speech_input.listen(duration=duration)
                if user_text:
                    self.root.after(0, lambda t=user_text: self.process_text(t))
                self.root.after(0, lambda: self.set_status(
                    "Waiting for wake word..."
                ))


def run_gui():
    settings = Settings()
    assistant = create_assistant(settings)
    root = tk.Tk()
    app = AssistantApp(root, assistant, settings)
    app.append_chat(
        "Assistant",
        "Hello! Type a command, click Speak, or enable Wake Word and say 'Hey Assistant'.",
        log=False,
    )
    root.mainloop()


if __name__ == "__main__":
    run_gui()