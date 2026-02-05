import logging
import os
from core.llm_manager import LLMManager
from core.memory_manager import MemoryManager
from core.stt_service import STTService
from core.tts_service import TTSService

logger = logging.getLogger(__name__)

from plugins import PluginManager

logger = logging.getLogger(__name__)

class Assistant:
    def __init__(self):
        self.llm = LLMManager()
        self.memory = MemoryManager()
        self.stt = STTService()
        self.tts = TTSService()
        self.plugin_manager = PluginManager()
        self.plugin_manager.load_plugins()
        self.plugin_manager.notify_startup(self) 

    def handle_text(self, user_text: str, user_id: int = None) -> str:
        """Handles a text message from a user."""
        logger.info(f"Handling text from {user_id}: {user_text}")

        # 0. Check Plugins
        plugin_response = self.plugin_manager.process_command(user_text)
        if plugin_response:
            return plugin_response

        # 1. Retrieve context
        context_docs = self.memory.query_memory(user_text)
        context = "\n\n".join(context_docs) if context_docs else ""
        
        # 2. Generate Reply
        reply = self.llm.generate_response(user_text, context=context)
        
        # 3. Store interaction in memory
        # We store both the user query and the assistant response
        interaction_text = f"User: {user_text}\nAssistant: {reply}"
        self.memory.add_memory(interaction_text, metadata={"user_id": user_id})

        return reply

    def handle_voice(self, audio_path: str, user_id: int = None):
        """Handles a voice message."""
        logger.info(f"Handling voice from {user_id}")

        # 1. Transcribe
        text = self.stt.transcribe(audio_path)
        if not text:
            return "I couldn't hear you.", None

        # 2. Get Text Reply
        reply_text = self.handle_text(text, user_id)

        # 3. Synthesize Speech
        audio_file = self.tts.generate_speech(reply_text)

        return reply_text, audio_file
