# Eve - Local AI Assistant

Eve is a personal assistant prototype designed to run core AI processing on your hardware. It integrates a Large Language Model (LLM), Vector Memory (RAG), Speech-to-Text (STT), and Text-to-Speech (TTS) into a cohesive system accessible via a **Web Interface** and **Telegram Bot**.

**Key Features:**
- **Local AI processing**: Uses `llama.cpp`, `faster-whisper`, and Piper. Optional Telegram and email integrations communicate with those external services.
- **Persistent Memory**: Remembers facts and context using ChromaDB (RAG).
- **Voice Interaction**: Talk to Eve via the Web UI or Telegram voice notes.
- **Multimodal UI**: Clean web interface for chatting and voice recording.
- **Plugin System**: Extendable architecture (includes example Email plugin).
- **Dockerized**: Easy deployment with Docker Compose.

---

## 🛠️ Prerequisites

- **Docker & Docker Compose** (Recommended for easiest setup)
- **Python 3.11+** (If running locally without Docker)
- **Hardware**: 
  - Minimum: 8GB RAM (for 7B quantized models)
  - Recommended: 16GB+ RAM, Apple Silicon (M1/M2/M3) or NVIDIA GPU for faster inference.

---

## 🚀 Setup Steps

### 1. clone the Repository
```bash
git clone https://github.com/Duliden/Eve.git
cd Eve
```

### 2. Configure Environment
Copy the example environment file and edit it:
```bash
cp .env.example .env
```
Open `.env` and configure:
- `TELEGRAM_BOT_TOKEN`: Get one from @BotFather (leave blank to disable Telegram).
- `ALLOWED_USER_IDS`: Your Telegram User ID (get it from @userinfobot) to restrict access.
- `EMAIL_USER/PASS`: (Optional) For the email plugin.

### 3. Download Models
Create a `models/` directory and download a GGUF format LLM (e.g., Llama 2 7B Chat or Mistral 7B Instruct v0.2).
- Recommended: [TheBloke/Llama-2-7B-Chat-GGUF](https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGUF) (download `llama-2-7b-chat.Q4_K_M.gguf`)
- Place the file in `models/` and ensure `MODEL_PATH` in `.env` matches the filename.

*Note: TTS and STT models are handled automatically or via Docker images.*

---

## 🐳 Running with Docker (Recommended)

1. **Build and Start:**
   ```bash
   docker-compose up --build
   ```
   *This starts the Backend, Piper TTS service, and Web UI.*

2. **Access:**
   - **Web UI**: Open [http://localhost:8000](http://localhost:8000)
   - **Telegram**: Send `/start` to your bot.

3. **Stop:**
   ```bash
   docker-compose down
   ```

---

## 🐍 Running Locally (Python)

If you prefer running directly on your host (e.g., for development):

1. **Install System Dependencies:**
   - **ffmpeg** (Required for audio processing):
     ```bash
     brew install ffmpeg  # macOS
     sudo apt install ffmpeg  # Linux
     ```

2. **Install Python Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start Auxiliary Services:**
   You still needed the Piper TTS container for high-quality voice (unless you modify config to use a local binary).
   ```bash
   docker-compose up -d piper
   ```

4. **Run Eve:**
   ```bash
   python main.py
   ```

---

## 💡 Usage

### Web Interface
- **Chat**: Type messages and press Enter.
- **Voice**: Click the 🎙️ **Microphone** button to record. Click again to stop and send. Eve will respond with text and audio.

### Telegram Bot
- **Text**: Send messages normally.
- **Voice**: Send voice notes. Eve will transcribe them, think, and reply with a voice message.

### Plugins & Commands
- **Email**: Say "Check my emails" (requires config in `.env`).
- **Memory**: Eve automatically remembers facts. Try telling her "My favorite color is blue", then later ask "What is my favorite color?".

---

## 📂 Project Structure

- `core/`: Core logic (LLM, Memory, STT, TTS).
- `adapters/`: Interfaces (Telegram Bot, GUI API).
- `plugins/`: Extensions (Email, etc.).
- `frontend/`: HTML/JS/CSS for the Web UI.
- `models/`: Storage for LLM GGUF files.
- `data/`: Storage for Vector DB and TTS voices.

## 🔧 Troubleshooting

- **Telegram Bot Not responding**: Check `TELEGRAM_BOT_TOKEN` and ensure `ALLOWED_USER_IDS` includes your ID. Check logs for "Unauthorized access".
- **LLM Loading Fails**: Ensure the `.gguf` model path in `.env` is correct and the file exists.
- **Audio Issues**: Ensure `ffmpeg` is installed (if local) and the `piper` container is running.
- **Slow Performance**: Increase `N_THREADS` in `.env` or use a smaller quantized model (e.g., Q4_0). On Mac, ensure `n_gpu_layers` is set to 1 in config to try enabling Metal.
