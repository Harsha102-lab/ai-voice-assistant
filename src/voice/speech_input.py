import io
import wave
import sounddevice as sd
import speech_recognition as sr


class SpeechInput:
    def __init__(self, samplerate: int = 16000, channels: int = 1):
        self.samplerate = samplerate
        self.channels = channels
        self.recognizer = sr.Recognizer()

    def _record_audio(self, duration: float = 5.0) -> bytes:
        print("Listening...")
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

    def listen(self, duration: float = 5.0) -> str:
        try:
            pcm_data = self._record_audio(duration=duration)
            wav_buffer = self._pcm_to_wav(pcm_data)
            with sr.AudioFile(wav_buffer) as source:
                audio = self.recognizer.record(source)
            text = self.recognizer.recognize_google(audio)
            print(f"Heard: {text}")
            return text
        except sr.UnknownValueError:
            print("Could not understand audio.")
            return ""
        except sr.RequestError as e:
            print(f"API error: {e}")
            return ""
        except Exception as e:
            print(f"Error: {e}")
            return ""