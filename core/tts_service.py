import logging
import os
import socket
import json
import uuid
import wave
from core.config import Config

logger = logging.getLogger(__name__)

class TTSService:
    def __init__(self):
        self.host = os.getenv("PIPER_HOST", "piper")
        self.port = int(os.getenv("PIPER_PORT", 10200))

    def wait_for_service(self, timeout=30):
        """Waits for the TTS service to become available."""
        import time
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                with socket.create_connection((self.host, self.port), timeout=1):
                    logger.info("TTS Service is ready.")
                    return True
            except (socket.error, socket.timeout):
                time.sleep(1)
        logger.warning("TTS Service not ready after timeout.")
        return False

    def generate_speech(self, text: str) -> str:
        """
        Generates audio from text using Wyoming Piper service.
        Returns the path to the generated WAV file.
        """
        logger.info(f"Generating speech via Piper at {self.host}:{self.port} for: {text}")
        
        output_file = f"response_{uuid.uuid4().hex}.wav"
        
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(5.0)
                sock.connect((self.host, self.port))
                
                # Create Wyoming 'synthesize' event
                # Protocol: Line with JSON \n Payload (optional)
                event = {
                    "type": "synthesize",
                    "data": {
                        "text": text
                    }
                }
                sock.sendall((json.dumps(event) + "\n").encode('utf-8'))
                
                # Receive response
                audio_data = bytearray()
                
                decoder = json.JSONDecoder()
                buffer = bytearray()
                
                while True:
                    try:
                        # Attempt to parse JSON from the start of the buffer
                        buffer_str = buffer.decode('latin-1')
                        buffer_str_stripped = buffer_str.lstrip()
                        offset = len(buffer_str) - len(buffer_str_stripped)
                        
                        if not buffer_str_stripped:
                            # Buffer is empty or whitespace only, read more
                            logger.debug("Buffer empty, reading more...")
                            try:
                                enrich = sock.recv(4096)
                                if not enrich:
                                    logger.info("Socket closed by server.")
                                    break # EOF
                                buffer.extend(enrich)
                                continue
                            except socket.timeout:
                                logger.warning("Socket timed out waiting for data.")
                                if audio_data:
                                    logger.info("Timeout but have audio data, returning what we have.")
                                    return self._write_wav(output_file, audio_data)
                                break
                            
                        # Try parsing
                        msg, json_end_idx = decoder.raw_decode(buffer_str_stripped)
                        
                        # JSON parsed successfully.
                        total_consumed = offset + json_end_idx
                        buffer = buffer[total_consumed:]
                        
                        msg_type = msg.get("type")
                        if msg_type:
                            logger.info(f"Parsed message type: {msg_type}")
                            
                        payload_len = msg.get("payload_length", 0)
                        
                        if buffer and buffer[0] == 10: # \n
                            buffer = buffer[1:]
                            
                        if payload_len > 0:
                            while len(buffer) < payload_len:
                                needed = payload_len - len(buffer)
                                try:
                                    enrich = sock.recv(max(4096, needed))
                                    if not enrich:
                                        raise Exception("Connection closed while reading payload")
                                    buffer.extend(enrich)
                                except socket.timeout:
                                    raise Exception("Timeout reading payload")
                            
                            # Extract payload
                            payload = buffer[:payload_len]
                            buffer = buffer[payload_len:]
                            
                            if msg_type == "audio-chunk":
                                audio_data.extend(payload)
                                
                        elif msg_type == "audio-stop":
                            logger.info(f"Audio stop received. Bytes: {len(audio_data)}")
                            return self._write_wav(output_file, audio_data)

                    except json.JSONDecodeError:
                        logger.debug("Incomplete JSON, waiting for more data...")
                        try:
                            enrich = sock.recv(4096)
                            if not enrich:
                                break
                            buffer.extend(enrich)
                        except socket.timeout:
                             logger.warning("Timeout waiting for JSON completion.")
                             if audio_data: return self._write_wav(output_file, audio_data)
                             break
                    except Exception as e:
                        logger.error(f"Error parsing stream: {e}")
                        break



        except Exception as e:
            logger.error(f"Error producing TTS: {e}")
            return None

    def _write_wav(self, output_file, audio_data):
        if not audio_data:
             logger.error("No audio data received.")
             return None
        with wave.open(output_file, 'wb') as params:
            params.setnchannels(1)
            params.setsampwidth(2)
            params.setframerate(22050)
            params.writeframes(audio_data)
        return os.path.abspath(output_file)
