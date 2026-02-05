import os
import logging
from llama_cpp import Llama
from core.config import Config

logger = logging.getLogger(__name__)

class LLMManager:
    def __init__(self):
        self.model_path = Config.MODEL_PATH
        self.llm = None
        self._load_model()

    def _load_model(self):
        """Loads the Llama model."""
        if not os.path.exists(self.model_path):
            logger.error(f"Model not found at {self.model_path}. Please download it.")
            return

        try:
            logger.info(f"Loading model from {self.model_path}...")
            self.llm = Llama(
                model_path=self.model_path,
                n_ctx=Config.CONTEXT_SIZE,
                n_gpu_layers=Config.N_GPU_LAYERS,
                n_threads=Config.N_THREADS,
                verbose=False
            )
            logger.info("Model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")

    def generate_response(self, prompt: str, context: str = "", system_prompt: str = None) -> str:
        """
        Generates a response from the LLM.
        Supports Llama-2/Mistral chat formatting.
        """
        if not self.llm:
            return "Error: Model is not loaded."

        # Default system prompt
        if not system_prompt:
            system_prompt = (
                "You are Eve, a helpful AI assistant. Answer the user's question clearly and concisely. "
                "If context is provided, use it to inform your answer."
            )

        # Construct payload
        if context:
            user_payload = f"Here are some relevant facts from memory:\n{context}\n\nUser Question:\n{prompt}"
        else:
            user_payload = prompt

        # Formatting: [INST] <<SYS>>\n{system}\n<</SYS>>\n\n{user} [/INST]
        # This works reasonably well for both Llama-2-chat and Mistral-Instruct
        formatted_prompt = f"[INST] <<SYS>>\n{system_prompt}\n<</SYS>>\n\n{user_payload} [/INST]"

        try:
            output = self.llm(
                formatted_prompt,
                max_tokens=512,
                stop=["</s>", "[/INST]"],
                echo=False,
                temperature=0.7
            )
            return output['choices'][0]['text'].strip()
        except Exception as e:
            logger.error(f"Error during generation: {e}")
            return "I'm sorry, I encountered an error generating a response."
