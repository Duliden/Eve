import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    # Telegram
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    ALLOWED_USER_IDS = [
        int(user_id.strip()) 
        for user_id in os.getenv("ALLOWED_USER_IDS", "").split(",") 
        if user_id.strip()
    ]

    # LLM
    MODEL_PATH = os.getenv("MODEL_PATH", "models/llama-2-7b-chat.Q4_K_M.gguf")
    CONTEXT_SIZE = int(os.getenv("Model_CONTEXT_SIZE", "2048"))
    N_GPU_LAYERS = int(os.getenv("N_GPU_LAYERS", "1")) # Default to 1 to enable Metal if available
    N_THREADS = int(os.getenv("N_THREADS", "4")) # Default to 4 threads

    # Vector DB
    CHROMA_PERSIST_DIRECTORY = os.getenv("CHROMA_PERSIST_DIRECTORY", "data/chroma")

    # Services
    WHISPER_URL = os.getenv("WHISPER_URL", "http://whisper:10300")
    PIPER_URL = os.getenv("PIPER_URL", "http://piper:10200")
    
    # Internal STT/TTS (if running in-process)
    WHISPER_MODEL_SIZE = os.getenv("WHISPER_MODEL_SIZE", "base.en")
    
    # Embeddings
    EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2")
    MEMORY_THRESHOLD = float(os.getenv("MEMORY_THRESHOLD", "1.5")) # L2 distance threshold (lower is closer)

    # Email Plugin
    EMAIL_USER = os.getenv("EMAIL_USER")
    EMAIL_PASS = os.getenv("EMAIL_PASS")
    EMAIL_IMAP_SERVER = os.getenv("EMAIL_IMAP_SERVER", "imap.gmail.com")
