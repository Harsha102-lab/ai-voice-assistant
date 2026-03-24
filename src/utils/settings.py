import os
import json


SETTINGS_PATH = os.path.join(
    os.path.dirname(__file__), "..", "..", "settings.json"
)

DEFAULTS = {
    "voice_rate": 180,
    "voice_volume": 1.0,
    "voice_index": 0,
    "wake_words": ["hey assistant", "hey assistent", "ok assistant"],
    "listen_duration": 5.0,
}


class Settings:
    def __init__(self):
        self._data = dict(DEFAULTS)
        self.load()

    def load(self):
        if os.path.exists(SETTINGS_PATH):
            try:
                with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                self._data.update(saved)
            except Exception:
                pass

    def save(self):
        with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2)

    def get(self, key):
        return self._data.get(key, DEFAULTS.get(key))

    def set(self, key, value):
        self._data[key] = value