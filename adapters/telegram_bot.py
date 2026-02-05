import logging
import os
import asyncio
from concurrent.futures import ThreadPoolExecutor
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
from core.config import Config
from core.assistant_logic import Assistant
from pydub import AudioSegment

logger = logging.getLogger(__name__)

class TelegramBot:
    def __init__(self, assistant: Assistant):
        self.assistant = assistant
        self.token = Config.TELEGRAM_BOT_TOKEN
        self.allowed_users = Config.ALLOWED_USER_IDS
        self.executor = ThreadPoolExecutor(max_workers=4)

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await context.bot.send_message(chat_id=update.effective_chat.id, text="Hello! I am your Local AI Assistant.")

    def _is_allowed(self, user_id: int) -> bool:
        if not self.allowed_users:
            return True # Allow all if list is empty, but warn in logs
        return user_id in self.allowed_users

    def _split_message(self, text: str, chunk_size: int = 4000) -> list:
        return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            user_id = update.effective_user.id
            if not self._is_allowed(user_id):
                await update.message.reply_text("Unauthorized access.")
                return

            text = update.message.text
            # Run blocking assistant in separate thread
            loop = asyncio.get_running_loop()
            response_text = await loop.run_in_executor(
                self.executor, 
                self.assistant.handle_text, 
                text, 
                user_id
            )

            # Split message if too long
            chunks = self._split_message(response_text)
            for chunk in chunks:
                await update.message.reply_text(chunk)

        except Exception as e:
            logger.error(f"Error handling message: {e}")
            await update.message.reply_text("Sorry, I encountered an error processing your request.")

    async def handle_voice(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            user_id = update.effective_user.id
            if not self._is_allowed(user_id):
                return

            await update.message.reply_text("Processing voice note...")

            voice_file = await update.message.voice.get_file()
            
            # Check file size (limit 20MB)
            if voice_file.file_size and voice_file.file_size > 20 * 1024 * 1024:
                 await update.message.reply_text("Voice message too large (max 20MB).")
                 return

            os.makedirs("temp", exist_ok=True)
            input_path = os.path.join("temp", f"{voice_file.file_id}.ogg")
            await voice_file.download_to_drive(input_path)

            # Run blocking assistant
            loop = asyncio.get_running_loop()
            reply_text, reply_audio_path = await loop.run_in_executor(
                self.executor,
                self.assistant.handle_voice,
                input_path,
                user_id
            )

            # Send text reply
            if reply_text:
                chunks = self._split_message(reply_text)
                for chunk in chunks:
                    await update.message.reply_text(chunk)

            # Send voice reply (Convert if necessary, though Telegram handles OGG best)
            if reply_audio_path and os.path.exists(reply_audio_path):
                # Ensure it is OGG Opus for send_voice or just send as audio
                # If tts produced WAV, let's convert to OGG using pydub for better Telegram compatibility
                if reply_audio_path.endswith('.wav'):
                    ogg_path = reply_audio_path.replace('.wav', '.ogg')
                    try:
                        audio = AudioSegment.from_wav(reply_audio_path)
                        audio.export(ogg_path, format="ogg", codec="libopus")
                        reply_audio_path = ogg_path
                    except Exception as conv_err:
                        logger.warning(f"Audio conversion failed: {conv_err}. Sending original.")

                await update.message.reply_voice(voice=open(reply_audio_path, 'rb'))
        
        except Exception as e:
            logger.error(f"Error handling voice: {e}")
            await update.message.reply_text("Sorry, I couldn't process the audio.")

    def run(self):
        if not self.token:
            logger.warning("No Telegram token provided. Bot will not start.")
            return

        application = ApplicationBuilder().token(self.token).build()
        
        start_handler = CommandHandler('start', self.start)
        msg_handler = MessageHandler(filters.TEXT & (~filters.COMMAND), self.handle_message)
        voice_handler = MessageHandler(filters.VOICE, self.handle_voice)

        application.add_handler(start_handler)
        application.add_handler(msg_handler)
        application.add_handler(voice_handler)
        
        logger.info("Starting Telegram Bot...")
        application.run_polling(stop_signals=None)
