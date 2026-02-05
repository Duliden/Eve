import logging
import sys
import os


def print_flush(msg):
    print(msg)
    sys.stdout.flush()

# Configure logging to show everything
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)

# Add /app to path just in case
sys.path.append('/app')

from core.tts_service import TTSService

def test_tts():
    print("Initializing TTS Service...")
    tts = TTSService()
    
    print("Waiting for service...")
    if not tts.wait_for_service(timeout=5):
        print("Service not ready!")
        return

    print("Generating speech...")
    try:
        path = tts.generate_speech("Hello, this is a test of the emergency broadcast system.")
        print(f"Generation Result Path: {path}")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    test_tts()
