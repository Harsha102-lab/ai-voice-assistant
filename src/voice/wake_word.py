import io
import wave
import sounddevice as sd
import speech_recognition as sr


class WakeWordDetector:
    def __init__(self, samplerate: int = 16000, channels: int = 1):
        self.samplerate = samplerate
        self.channels = channels
        self.recognizer = sr.Recognizer()
        self.wake_words = ["hey jarvis", "hey assistant", "hey assistent",
                           "ok assistant", "assistant", "jarvis"]

    def update_wake_words(self, wake_words: list):
        self.wake_words = [w.lower().strip() for w in wake_words]
        extras = []
        for w in wake_words:
            parts = w.lower().strip().split()
            if len(parts) > 1:
                extras.append(parts[-1])
        self.wake_words = list(set(self.wake_words + extras))

    def _record_chunk(self, duration: float = 3.0) -> bytes:
        recording = sd.rec(
            int(duration * self.samplerate),
            samplerate=self.samplerate,
            channels=self.channels,
            dtype="int16",
        )
        sd.wait()
        return recording.tobytes()

    def _pcm_to_wav(self, pcm_data: bytes) -> io.BytesIO:
        wav_buffer = io.BytesIO()
        with wave.open(wav_buffer, "wb") as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(2)
            wf.setframerate(self.samplerate)
            wf.writeframes(pcm_data)
        wav_buffer.seek(0)
        return wav_buffer

    def _is_wake_word(self, text: str) -> bool:
        text = text.lower().strip()
        for wake in self.wake_words:
            if wake in text:
                return True
        return False

    def listen_for_wake_word(self) -> bool:
        try:
            pcm_data = self._record_chunk(duration=3.0)
            wav_buffer = self._pcm_to_wav(pcm_data)
            with sr.AudioFile(wav_buffer) as source:
                audio = self.recognizer.record(source)
            text = self.recognizer.recognize_google(audio).lower().strip()
            matched = self._is_wake_word(text)
            if matched:
                print(f"[Wake word MATCHED]: {text}")
            return matched
        except sr.UnknownValueError:
            return False
        except sr.RequestError:
            return False
        except Exception:
            return False