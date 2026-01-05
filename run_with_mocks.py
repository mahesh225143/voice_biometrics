import sys
import os

# Add parent directory to path to allow 'import voice_biometrics'
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

print(f"Added {parent_dir} to sys.path")

try:
    # 1. Force Mock Injection
    import voice_biometrics.mocks
    print("Mocks imported successfully.")
    
    # 2. Run Verification
    from voice_biometrics import verify_setup
    import asyncio
    
    if __name__ == "__main__":
        asyncio.run(verify_setup.main())

except ImportError as e:
    print(f"Import failed during launcher execution: {e}")
except Exception as e:
    print(f"Execution failed: {e}")
