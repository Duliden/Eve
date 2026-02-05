import logging
import os
from faster_whisper import WhisperModel
from core.config import Config

logger = logging.getLogger(__name__)

class STTService:
    def __init__(self):
        self.model_size = Config.WHISPER_MODEL_SIZE
        try:
            logger.info(f"Loading Whisper model: {self.model_size}...")
            # Run on CPU with INT8 by default for compatibility
            self.model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
            logger.info("Whisper model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            self.model = None

    def transcribe(self, audio_path: str) -> str:
        """Transcribes audio file to text."""
        if not self.model:
            return "Error: STT model not loaded."

        try:
            logger.info(f"Transcribing {audio_path}...")
            segments, info = self.model.transcribe(audio_path, beam_size=5)
            
            text = " ".join([segment.text for segment in segments])
            logger.info(f"Transcription result: {text}")
            return text.strip()
        except Exception as e:
            logger.error(f"Error during transcription: {e}")
            return ""
