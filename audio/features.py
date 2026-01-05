import torch
import torchaudio

def extract_mel_spectrogram(audio_tensor: torch.Tensor, sample_rate: int = 16000) -> torch.Tensor:
    """
    Compute Log-Mel Spectrogram for the given audio tensor.
    """
    # Define MelSpectrogram transform
    mel_spectrogram = torchaudio.transforms.MelSpectrogram(
        sample_rate=sample_rate,
        n_mels=80,             # Standard for many models like ECAPA-TDNN or anti-spoofing
        n_fft=400,
        win_length=400,
        hop_length=160
    )
    
    mels = mel_spectrogram(audio_tensor)
    
    # Log compression (stabilized)
    log_mels = torch.log(mels + 1e-6)
    
    return log_mels
