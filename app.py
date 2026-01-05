from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

try:
    import voice_biometrics.mocks
except ImportError:
    pass # Should be in path

from voice_biometrics.api import enroll, login

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Universal Voice Authenticator",
    description="Voice Biometric Authentication Platform with 1-to-N matching and Liveness Detection",
    version="1.0.0"
)

# CORS (Allow all for generic platform usage)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi.staticfiles import StaticFiles
import os

# Include Routers
app.include_router(enroll.router, prefix="/api/v1/voice", tags=["Enrollment"])
app.include_router(login.router, prefix="/api/v1/voice", tags=["Authentication"])

# Mount Static Files (Frontend)
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
else:
    logger.warning("Static directory not found. Frontend will not be served.")

@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "Voice Biometric Platform"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
