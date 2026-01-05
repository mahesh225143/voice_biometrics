from voice_biometrics.models.antispoof_model import antispoof_detector
from voice_biometrics.audio.features import extract_mel_spectrogram
import torch

def verify_liveness(audio_tensor: torch.Tensor, threshold: float = 0.5) -> bool:
    """
    Check if the audio is from a live human (not a recording/replay).
    """
    # Extract features for anti-spoofing (might differ from speaker rec features in real life, 
    # but we reuse mel spec here for simplicity or recompute if model needs specific params)
    mel_spec = extract_mel_spectrogram(audio_tensor)
    
    score = antispoof_detector.predict_liveness(mel_spec)
    
    return score > threshold, score
