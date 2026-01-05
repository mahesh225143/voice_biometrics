from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import base64
import logging

from voice_biometrics.audio.preprocessing import preprocess_audio
from voice_biometrics.models.speaker_model import speaker_encoder
from voice_biometrics.storage.faiss_index import voice_index
from voice_biometrics.storage.repository import metadata_repo
from voice_biometrics.security.liveness import verify_liveness

router = APIRouter()
logger = logging.getLogger(__name__)

class LoginRequest(BaseModel):
    audio_base64: str

@router.post("/login")
async def login_user(request: LoginRequest):
    try:
        # 1. Decode
        try:
            audio_bytes = base64.b64decode(request.audio_base64)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid base64 audio string")

        # 2. Preprocess
        try:
            audio_tensor = preprocess_audio(audio_bytes)
        except ValueError as e:
             raise HTTPException(status_code=400, detail=str(e))

        # 3. Liveness Check (CRITICAL)
        is_live, score = verify_liveness(audio_tensor)
        if not is_live:
            return {
                "authenticated": False,
                "confidence": score,
                "decision": "DENIED",
                "reason": "Spoof detected"
            }

        # 4. Generate Embedding
        embedding = speaker_encoder.embed_audio(audio_tensor)

        # 5. Search (1-to-N)
        # Threshold can be tuned. 0.70 is a conservative start for Cosine Similarity.
        matched_voice_id, confidence = voice_index.search(embedding.numpy(), threshold=0.75)

        if matched_voice_id:
            user_data = metadata_repo.get_user(matched_voice_id)
            return {
                "authenticated": True,
                "confidence": confidence,
                "voice_id": matched_voice_id,
                "external_user_ref": user_data.get("external_user_ref") if user_data else None,
                "decision": "ALLOW"
            }
        else:
            return {
                "authenticated": False,
                "confidence": confidence,
                "decision": "DENIED",
                "reason": "No match found"
            }

    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Login failed: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")
