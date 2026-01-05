from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
import uuid
import base64
import logging

from voice_biometrics.audio.preprocessing import preprocess_audio
from voice_biometrics.models.speaker_model import speaker_encoder
from voice_biometrics.storage.faiss_index import voice_index
from voice_biometrics.storage.repository import metadata_repo
from voice_biometrics.security.liveness import verify_liveness

router = APIRouter()
logger = logging.getLogger(__name__)

class EnrollMetadata(BaseModel):
    app_id: Optional[str] = None
    external_user_ref: Optional[str] = None

class EnrollRequest(BaseModel):
    audio_base64: str
    metadata: EnrollMetadata

@router.post("/enroll")
async def enroll_user(request: EnrollRequest):
    try:
        # 1. Decode Audio
        try:
            audio_bytes = base64.b64decode(request.audio_base64)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid base64 audio string")

        # 2. Preprocess
        try:
            audio_tensor = preprocess_audio(audio_bytes)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        # 3. Liveness Check (Optional for enroll, but good practice)
        is_live, score = verify_liveness(audio_tensor)
        if not is_live:
            raise HTTPException(status_code=400, detail=f"Spoof detected during enrollment. Score: {score}")

        # 4. Generate Embedding
        embedding = speaker_encoder.embed_audio(audio_tensor)
        
        # 5. Store
        voice_id = str(uuid.uuid4())
        voice_index.add_vector(voice_id, embedding.numpy())
        metadata_repo.save_user(voice_id, request.metadata.external_user_ref, request.metadata.app_id)
        
        return {
            "voice_id": voice_id,
            "status": "ENROLLED"
        }

    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Enrollment failed: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")
