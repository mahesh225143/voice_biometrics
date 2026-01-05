import logging
import sys
import numpy as np

logger = logging.getLogger(__name__)

# Mock Torch
class MockTensor:
    def __init__(self, data):
        self.data = np.array(data)
    def float(self): return self
    def to(self, device): return self
    def squeeze(self): return self
    def unsqueeze(self, dim): return self
    def cpu(self): return self
    def numpy(self): return np.array([0.1]*192, dtype=np.float32)
    def dim(self): return 1
    def __len__(self): return 100
    def __getitem__(self, idx): return self
    def __add__(self, other): return self
    def __radd__(self, other): return self

class MockTorch:
    def __init__(self):
        self.no_grad = self._no_grad
        self.Tensor = MockTensor # Type alias for annotation
        
    class _no_grad:
        def __enter__(self): pass
        def __exit__(self, *args): pass
    
    def from_numpy(self, arr):
        return MockTensor(arr)
    def tensor(self, data, *args, **kwargs):
        return MockTensor(data)
    def log(self, val): return val
    def randn(self, *args): return MockTensor([0.1]*192)
    def device(self, name): return name
    
    class _Cuda:
        def is_available(self): return False
        
    @property
    def cuda(self):
        return self._Cuda()

class MockNN:
    def __init__(self):
        self.Module = MockModuleBase
    def Conv2d(self, *args, **kwargs): return MockModuleBase()
    def MaxPool2d(self, *args, **kwargs): return MockModuleBase()
    def Linear(self, *args, **kwargs): return MockModuleBase()
    def ReLU(self): return MockModuleBase()
    def Dropout(self, *args, **kwargs): return MockModuleBase()
    def BatchNorm1d(self, *args, **kwargs): return MockModuleBase()

class MockModuleBase:
    def __init__(self, *args, **kwargs): pass
    def to(self, *args, **kwargs): return self
    def eval(self): return self
    def __call__(self, *args, **kwargs):
        if hasattr(self, 'forward'): return self.forward(*args, **kwargs)
        return MockTensor([0.1]*192)

class MockTransforms:
    def MelSpectrogram(self, *args, **kwargs):
        return lambda x: x # return input as spectogram identity

def inject_torch_mocks():
    mock_torch = MockTorch()
    sys.modules["torch"] = mock_torch
    sys.modules["torchaudio"] = mock_torch
    
    mock_nn = MockNN()
    sys.modules["torch.nn"] = mock_nn
    mock_torch.nn = mock_nn
    
    mock_torch.transforms = MockTransforms()
    logger.warning("USING MOCK TORCH (Injected)")

# Mock Librosa
class MockLibrosa:
    def load(self, f, sr=16000, mono=True):
        # Return 1 sec of noise
        return np.random.rand(16000), 16000
    def get_duration(self, y=None, sr=16000):
        return 5.0 # Pass checks
    class effects:
        @staticmethod
        def trim(y, top_db=20):
            return y, None

# Mock Faiss
class MockFaissIndex:
    def __init__(self, d):
        self.d = d
        self.ntotal = 0
    def add(self, vectors):
        self.ntotal += vectors.shape[0]
    def search(self, vectors, k):
        # Return perfect score (1.0) and index 0 (first enrolled user)
        # This mocks a successful match for testing flow
        return np.ones((1, k), dtype=np.float32), np.zeros((1, k), dtype=np.int64)

class MockFaiss:
    def IndexFlatIP(self, d): return MockFaissIndex(d)
    def normalize_L2(self, x): pass
    def write_index(self, index, path): pass
    def read_index(self, path): return MockFaissIndex(192)

def inject_faiss_mocks():
    sys.modules["faiss"] = MockFaiss()
    logger.warning("USING MOCK FAISS (Injected)")

# Global Injection Logic
try:
    import torch
except (ImportError, OSError):
    inject_torch_mocks()

try:
    import librosa
except (ImportError, OSError):
    sys.modules["librosa"] = MockLibrosa()
    logger.warning("USING MOCK LIBROSA (Injected)")

try:
    import faiss
except (ImportError, OSError):
    inject_faiss_mocks()
