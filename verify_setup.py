import sys
import os
import base64
import numpy as np

# Add project root and local libs to path
sys.path.append(os.getcwd())
sys.path.append(os.path.join(os.getcwd(), "venv_libs"))

# INJECT MOCKS FOR VERIFICATION
import voice_biometrics.mocks

from voice_biometrics.api.enroll import enroll_user, EnrollRequest, EnrollMetadata
from voice_biometrics.api.login import login_user, LoginRequest
import asyncio

# Create dummy audio (1 second of silence/noise)
# 16kHz * 1 sec * 4 bytes (float32) is big, but let's just make a small valid wav or raw bytes
# Actually, preprocessing expects minimal length. Let's make 2 seconds of random noise.
sr = 16000
duration = 2
audio_data = np.random.uniform(-0.1, 0.1, int(sr * duration)).astype(np.float32)

# We need to save this as bytes compatible with librosa.load's buffer
# Using soundfile to write to memory buffer
import soundfile as sf
import io

buffer = io.BytesIO()
sf.write(buffer, audio_data, sr, format='WAV')
audio_bytes = buffer.getvalue()
audio_b64 = base64.b64encode(audio_bytes).decode('utf-8')

async def main():
    print("Running Verification...")
    
    # 1. Test Enroll
    print("1. Testing Enrollment...")
    req_enroll = EnrollRequest(
        audio_base64=audio_b64,
        metadata=EnrollMetadata(app_id="test_app", external_user_ref="user_123")
    )
    
    try:
        resp_enroll = await enroll_user(req_enroll)
        print("Enrollment Success:", resp_enroll)
        voice_id = resp_enroll["voice_id"]
    except Exception as e:
        print("Enrollment Failed:", e)
        return

    # 2. Test Login
    print("\n2. Testing Login...")
    req_login = LoginRequest(audio_base64=audio_b64) # Use same audio, should match
    
    try:
        resp_login = await login_user(req_login)
        print("Login Result:", resp_login)
        
        if resp_login["authenticated"] == True and resp_login["voice_id"] == voice_id:
             print("VERIFICATION PASSED: Authenticated successfully against enrolled ID.")
        else:
             print("VERIFICATION FAILED: Mismatch or denied.")
             
    except Exception as e:
        print("Login Failed:", e)

if __name__ == "__main__":
    asyncio.run(main())
