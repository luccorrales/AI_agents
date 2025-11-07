"""
Ollama Model Wrapper
===================

Implements ModelInterface for real Ollama LLMs.
This version performs actual model inference using your local Ollama runtime.
"""

import asyncio
import logging
from typing import Any, Dict, List
import ollama

from .model_interface import ModelInterface

logger = logging.getLogger(__name__)


class OllamaModel(ModelInterface):
    """
    Async wrapper for local Ollama LLMs.
    """

    def __init__(self, model_name: str):
        """
        Initialize Ollama model.

        Args:
            model_name: Name or version of the Ollama model to use (e.g., "llama3.1:8b")
        """
        self.name = model_name
        self.version = "1.0"
        logger.info(f"OllamaModel initialized: {self.name}")

    async def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        """
        Generate a response from the Ollama model asynchronously.

        Args:
            prompt: The user prompt to send to the LLM.
            system_prompt: Optional system message (e.g., “You are a research assistant.”)

        Returns:
            The model's generated text.
        """
        try:
            # Run Ollama in a background thread to avoid blocking asyncio
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None, self._sync_query, prompt, system_prompt
            )
            return response

        except Exception as e:
            logger.error(f"❌ Error generating response: {e}")
            return f"[Error from OllamaModel {self.name}: {e}]"

    def _sync_query(self, prompt: str, system_prompt: str | None = None) -> str:
        """
        Blocking Ollama call executed in thread-safe manner.
        """
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            result = ollama.chat(model=self.name, messages=messages)
            return result["message"]["content"].strip()
        except Exception as e:
            return f"[Local Ollama error: {e}]"

    async def generate_with_verification(self, prompt: str) -> str:
        """
        Optional: Ask the model, then verify the response with a fact-checking step.
        """
        try:
            system_prompt = "You are a careful fact-checker. Review for factual and logical errors."
            initial = await self.generate(prompt)
            verification = await self.generate(
                f"Verify this response for accuracy:\n\n{initial}",
                system_prompt=system_prompt,
            )

            if "VERIFIED" in verification.upper():
                return initial
            return f"✅ Verified & refined answer:\n{verification}"

        except Exception as e:
            return f"[Verification error: {e}]"
