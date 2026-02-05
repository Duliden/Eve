import os
import threading
import time
import logging
import signal
import sys
from core.assistant_logic import Assistant
from adapters.telegram_bot import TelegramBot
from adapters.gui_api import GuiApi
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Global flag for shutdown
shutdown_event = threading.Event()

def start_telegram_bot(bot):
    # This blocks, so we run it in a thread. 
    # To stop it cleanly, we might need to rely on process termination if library doesn't expose easy stop from thread.
    # But since it's a daemon thread, it will die with main.
    bot.run()

def signal_handler(sig, frame):
    logger.info("Shutdown signal received. Stopping services...")
    shutdown_event.set()
    sys.exit(0)

def main():
    print("Starting LocalAI Assistant...")
    
    # Handle Signals
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Initialize Core
    try:
        assistant = Assistant()
        
        # Check Dependencies
        logger.info("Waiting for TTS Service...")
        assistant.tts.wait_for_service()
        
        # Initialize Adapters
        telegram_bot = TelegramBot(assistant)
        gui_api = GuiApi(assistant)
        
        # Start Telegram Bot in separate thread
        t_bot = threading.Thread(target=start_telegram_bot, args=(telegram_bot,), daemon=True)
        t_bot.start()
        
        # Start GUI API (Blocking on main thread? No, we should run this too and keep main alive)
        # Using main thread for GUI for now as per previous logic, but to catch signals effectively,
        # it's better if main thread just waits, or if GUI handles signals.
        # Flask run() catches signals.
        
        gui_api.run(host='0.0.0.0', port=8000)

    except Exception as e:
        logger.critical(f"Startup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
