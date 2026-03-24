import threading
import pyttsx3
from src.utils.settings import Settings


class SpeechOutput:
    def __init__(self, settings: Settings = None):
        self.settings = settings or Settings()
        self._lock = threading.Lock()
        self._engine = None
        self._init_engine()

    def _init_engine(self):
        self._engine = pyttsx3.init()
        self._apply_settings()

    def _apply_settings(self):
        self._engine.setProperty("rate", self.settings.get("voice_rate"))
        self._engine.setProperty("volume", self.settings.get("voice_volume"))
        voices = self._engine.getProperty("voices")
        idx = self.settings.get("voice_index")
        if voices and idx < len(voices):
            self._engine.setProperty("voice", voices[idx].id)

    def reload_settings(self):
        with self._lock:
            self._apply_settings()

    def get_voices(self):
        try:
            voices = self._engine.getProperty("voices")
            return [v.name for v in voices] if voices else []
        except Exception:
            return []

    def speak(self, text: str) -> None:
        if not text:
            return
        def _speak():
            with self._lock:
                try:
                    engine = pyttsx3.init()
                    engine.setProperty("rate", self.settings.get("voice_rate"))
                    engine.setProperty("volume", self.settings.get("voice_volume"))
                    voices = engine.getProperty("voices")
                    idx = self.settings.get("voice_index")
                    if voices and idx < len(voices):
                        engine.setProperty("voice", voices[idx].id)
                    engine.say(text)
                    engine.runAndWait()
                    engine.stop()
                except Exception as e:
                    print(f"[TTS Error]: {e}")
        threading.Thread(target=_speak, daemon=True).start()