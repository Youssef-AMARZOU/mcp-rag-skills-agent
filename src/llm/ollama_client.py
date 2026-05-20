import json
import time
from typing import Generator, Optional

import ollama
import yaml


class OllamaClient:
    def __init__(self, config_path: str = "config/settings.yaml"):
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)
        llm_config = config["llm"]
        self.model = llm_config["model"]
        self.temperature = llm_config["temperature"]
        self.max_tokens = llm_config["max_tokens"]
        self.num_ctx = llm_config["num_ctx"]
        self.system_prompt = llm_config.get(
            "system_prompt",
            "You are a helpful AI assistant. Use the provided context and tools to answer accurately.",
        )

    def chat(self, message: str, context: Optional[str] = None) -> str:
        messages = [{"role": "system", "content": self.system_prompt}]
        if context:
            messages.append(
                {"role": "system", "content": f"Context information:\n{context}"}
            )
        messages.append({"role": "user", "content": message})

        response = ollama.chat(
            model=self.model,
            messages=messages,
            options={
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
                "num_ctx": self.num_ctx,
            },
        )
        return response["message"]["content"]

    def chat_stream(
        self, message: str, context: Optional[str] = None
    ) -> Generator[str, None, None]:
        messages = [{"role": "system", "content": self.system_prompt}]
        if context:
            messages.append(
                {"role": "system", "content": f"Context information:\n{context}"}
            )
        messages.append({"role": "user", "content": message})

        stream = ollama.chat(
            model=self.model,
            messages=messages,
            stream=True,
            options={
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
                "num_ctx": self.num_ctx,
            },
        )
        for chunk in stream:
            yield chunk["message"]["content"]

    def list_models(self) -> list:
        return ollama.list()

    def set_model(self, model: str):
        self.model = model
