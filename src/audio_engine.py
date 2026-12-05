
from pathlib import Path
from threading import Lock


class AudioEngine:

    SUPPORTED_FORMATS = {
        ".wav", ".mp3", ".m4a",
        ".ogg", ".flac", ".webm"
    }

    def __init__(self, model_size="base"):

        self.model_size = model_size
        self.model = None
        self.lock = Lock()

    def load_model(self):

        if self.model is None:

            from faster_whisper import WhisperModel

            print("Loading AI speech recognition model...")

            self.model = WhisperModel(
                self.model_size,
                device="cpu",
                compute_type="int8"
            )

            print("AI model loaded successfully.")

    def transcribe(self, audio_path):

        path = Path(audio_path)

        if not path.is_file():
            raise FileNotFoundError(
                "Audio file not found."
            )

        if path.suffix.lower() not in self.SUPPORTED_FORMATS:
            raise ValueError(
                "Unsupported audio format."
            )

        if path.stat().st_size == 0:
            raise ValueError(
                "Audio file is empty."
            )

        with self.lock:

            self.load_model()

            segments, info = self.model.transcribe(
                str(path),
                beam_size=5,
                vad_filter=True
            )

            transcript = []
            full_text = []

            for segment in segments:

                text = segment.text.strip()

                if not text:
                    continue

                transcript.append({
                    "start": round(segment.start, 2),
                    "end": round(segment.end, 2),
                    "text": text
                })

                full_text.append(text)

            return {
                "language": info.language,
                "language_probability": round(
                    info.language_probability, 4
                ),
                "duration": round(info.duration, 2),
                "text": " ".join(full_text),
                "segments": transcript
            }
