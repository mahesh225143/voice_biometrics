import sys
import os
import uvicorn

# Add parent directory to path to allow 'import voice_biometrics'
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

# Force Mock Injection
import voice_biometrics.mocks

if __name__ == "__main__":
    from voice_biometrics.app import app
    print("Starting Voice Biometrics API (Mocked Setup)...")
    uvicorn.run(app, host="127.0.0.1", port=8000)
