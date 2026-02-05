import os
import uuid
from flask import Flask, request, jsonify, send_from_directory, send_file
from core.assistant_logic import Assistant
import logging

logger = logging.getLogger(__name__)

class GuiApi:
    def __init__(self, assistant: Assistant):
        # Determine absolute path to frontend directory
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        frontend_dir = os.path.join(base_dir, 'frontend')
        
        self.app = Flask(__name__, static_folder=frontend_dir, static_url_path='')
        self.assistant = assistant
        self.register_routes()

    def register_routes(self):
        @self.app.route('/', methods=['GET'])
        def index():
            return self.app.send_static_file('index.html')

        @self.app.route('/api/chat', methods=['POST'])
        def chat():
            data = request.json
            user_text = data.get('message')
            if not user_text:
                return jsonify({"error": "No message provided"}), 400
            
            response = self.assistant.handle_text(user_text, user_id=0) # ID 0 for GUI
            
            # Generate audio for the text response
            audio_url = None
            try:
                audio_path = self.assistant.tts.generate_speech(response)
                if audio_path and os.path.exists(audio_path):
                    filename = os.path.basename(audio_path)
                    audio_url = f"/api/audio/{filename}"
            except Exception as e:
                logger.error(f"Error generating TTS for chat: {e}")

            return jsonify({"reply": response, "audio_url": audio_url})

        @self.app.route('/api/voice', methods=['POST'])
        def voice():
            if 'audio' not in request.files:
                return jsonify({"error": "No audio file provided"}), 400
            
            audio_file = request.files['audio']
            if audio_file.filename == '':
                return jsonify({"error": "No selected file"}), 400

            # Check size roughly via content-length if available, or buffer
            blob = audio_file.read()
            if len(blob) > 20 * 1024 * 1024: # 20MB
                return jsonify({"error": "File too large"}), 400
            audio_file.seek(0) # Reset pointer

            # Save uploaded file
            os.makedirs("temp", exist_ok=True)
            input_path = os.path.join("temp", f"gui_{uuid.uuid4().hex}.ogg") # Assuming OGG/WebM from browser
            audio_file.save(input_path)

            try:
                # Process voice
                reply_text, reply_audio_path = self.assistant.handle_voice(input_path, user_id=0)
                
                # Copy reply audio to static folder to serve it? or stream?
                # For simplicity, if we have a frontend folder, we can serve from there or a temp public one.
                # Adapting to serve temp files or return byte stream.
                # Let's return JSON with text, and a URL to fetch audio.
                
                audio_url = None
                if reply_audio_path and os.path.exists(reply_audio_path):
                    # We need to expose a route to serve this file
                    filename = os.path.basename(reply_audio_path)
                    audio_url = f"/api/audio/{filename}"
                
                return jsonify({
                    "reply": reply_text,
                    "audio_url": audio_url
                })
            except Exception as e:
                logger.error(f"Error processing voice: {e}")
                return jsonify({"error": "Processing failed"}), 500

        @self.app.route('/api/audio/<filename>', methods=['GET'])
        def get_audio(filename):
            # Security: only allow wav files with expected naming pattern
            if not filename.startswith('response_') or not filename.endswith('.wav'):
                return "Invalid filename", 400
            
            # TTS service saves files in the working directory (/app in container)
            # Try multiple possible locations
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            possible_paths = [
                os.path.join(base_dir, filename),  # /app/filename
                os.path.abspath(filename),          # ./filename
                os.path.join(base_dir, 'temp', filename)  # /app/temp/filename
            ]
            
            logger.debug(f"Searching for audio file: {filename}")
            for path in possible_paths:
                logger.debug(f"Checking path: {path}")
                if os.path.exists(path) and os.path.isfile(path):
                    logger.info(f"Serving audio file from: {path}")
                    return send_file(path, mimetype='audio/wav')
            
            logger.error(f"Audio file not found: {filename}")
            return "File not found", 404

    def run(self, host='0.0.0.0', port=8000):
        logger.info(f"Starting GUI API on {host}:{port}")
        self.app.run(host=host, port=port)
