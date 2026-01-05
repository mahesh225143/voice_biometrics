import io
import librosa
import numpy as np
import torch
import soundfile as sf
import logging

logger = logging.getLogger(__name__)

TARGET_SAMPLE_RATE = 16000
MAX_AUDIO_DURATION_SEC = 10
MIN_AUDIO_DURATION_SEC = 1

def load_audio_from_bytes(audio_bytes: bytes) -> np.ndarray:
    """
    Load audio from bytes (e.g., from an uploaded file or base64 decode).
    Returns the audio time series as a numpy array.
    """
    try:
        # Load audio using soundfile (faster than librosa for IO)
        # librosa.load can accept a file-like object
        with io.BytesIO(audio_bytes) as buffer:
            # We use librosa here to handle resampling and mono conversion automatically if needed
            # But specific requirements asked for explicit control, so let's stick to librosa load
            # capable of resampling on the fly.
            y, sr = librosa.load(buffer, sr=TARGET_SAMPLE_RATE, mono=True)
            return y
    except Exception as e:
        logger.error(f"Error loading audio: {e}")
        raise ValueError("Invalid audio format or corrupted data")

def trim_silence(audio: np.ndarray, top_db: int = 20) -> np.ndarray:
    """
    Trim leading and trailing silence from an audio signal.
    """
    y_trimmed, _ = librosa.effects.trim(audio, top_db=top_db)
    return y_trimmed

def normalize_audio(audio: np.ndarray) -> np.ndarray:
    """
    Normalize audio volume to a standard peak amplitude.
    """
    if np.max(np.abs(audio)) == 0:
        return audio
    return audio / np.max(np.abs(audio))

def preprocess_audio(audio_bytes: bytes) -> torch.Tensor:
    """
    Full pipeline: Load -> Resample -> Trim -> Normalize -> Tensor
    """
    # 1. Load and Resample to 16kHz Mono
    audio = load_audio_from_bytes(audio_bytes)
    
    # 2. Check length (basic check before processing)
    duration = librosa.get_duration(y=audio, sr=TARGET_SAMPLE_RATE)
    if duration < MIN_AUDIO_DURATION_SEC:
        raise ValueError(f"Audio too short: {duration:.2f}s (Min: {MIN_AUDIO_DURATION_SEC}s)")
    if duration > MAX_AUDIO_DURATION_SEC:
        # Optional: Cut to max duration instead of erroring?
        # Requirement said "Accept 5-10 seconds", let's slice it to be safe.
        audio = audio[:TARGET_SAMPLE_RATE * MAX_AUDIO_DURATION_SEC]

    # 3. Trim Silence
    audio = trim_silence(audio)
    
    # Re-check length after trimming
    if len(audio) == 0:
         raise ValueError("Audio is empty after trimming silence")

    # 4. Normalize
    audio = normalize_audio(audio)

    # Convert to Tensor
    return torch.from_numpy(audio).float()
