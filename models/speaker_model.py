import torch
import logging
import os
try:
    from speechbrain.inference.speakers import EncoderClassifier
except ImportError:
    EncoderClassifier = None

logger = logging.getLogger(__name__)

class SpeakerEncoder:
    def __init__(self, source="speechbrain/spkrec-ecapa-voxceleb", savedir="pretrained_models/spkrec-ecapa-voxceleb"):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.output_dim = 192 # ECAPA-TDNN default
        self.model = None
        
        if EncoderClassifier is None:
            logger.warning("SpeechBrain not installed. Using mock encoder.")
            return

        try:
            logger.info(f"Loading Speaker Model from {source}...")
            self.model = EncoderClassifier.from_hparams(source=source, savedir=savedir, run_opts={"device": str(self.device)})
            self.model.eval()
            logger.info("Speaker Model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load Speaker Model: {e}. using mock mode.")
            self.model = None

    def embed_audio(self, audio_tensor: torch.Tensor) -> torch.Tensor:
        """
        Input: audio_tensor of shape (samples,) or (1, samples)
        Output: embedding vector of shape (192,)
        """
        # Ensure input is (batch, samples)
        if audio_tensor.dim() == 1:
            audio_tensor = audio_tensor.unsqueeze(0)
            
        audio_tensor = audio_tensor.to(self.device)

        if self.model:
            with torch.no_grad():
                # SpeechBrain expects normalized audio. preprocessing.py handles it.
                embeddings = self.model.encode_batch(audio_tensor)
                # output shape is (batch, 1, 192), squeeze to (192,)
                return embeddings.squeeze().cpu()
        else:
            # Mock behavior for testing without weights
            logger.warning("Using MOCK embedding (random noise).")
            return torch.randn(self.output_dim)

# Singleton instance
speaker_encoder = SpeakerEncoder()
