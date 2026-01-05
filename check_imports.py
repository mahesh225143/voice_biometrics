try:
    import fastapi
    import uvicorn
    import torch
    import torchaudio
    import numpy
    import faiss
    import multipart
    import librosa
    import speechbrain
    print("Imports successful")
except ImportError as e:
    print(f"Import failed: {e}")
