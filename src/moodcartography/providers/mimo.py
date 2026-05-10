"""
MoodCartography — MiMo provider for Xiaomi MiMo multimodal API.

Uses OpenAI-compatible endpoint for chat, vision, and TTS capabilities.
"""
from __future__ import annotations

import base64
import logging
from pathlib import Path
from typing import Any, Literal

from openai import OpenAI

logger = logging.getLogger(__name__)


class MiMoProvider:
    """Wraps Xiaomi MiMo API via OpenAI-compatible client.

    Base URL: https://api.xiaomimimo.com/v1
    Supports:
      - Chat (miMo-V2.5-Flash / miMo-V2.5-Pro)
      - Vision (multimodal image understanding)
      - TTS (text-to-speech via miMo-TTS)
    """

    MODELS = {
        "chat": "miMo-V2.5-Flash",
        "chat_pro": "miMo-V2.5-Pro",
        "vision": "miMo-V2.5-Vision",
        "tts": "miMo-TTS-1.0",
    }

    def __init__(self, api_key: str, base_url: str = "https://api.xiaomimimo.com/v1"):
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def chat(
        self,
        messages: list[dict[str, Any]],
        model: str | None = None,
        temperature: float = 0.8,
        max_tokens: int = 2048,
        system: str | None = None,
    ) -> str:
        """Send a chat completion request to MiMo."""
        model = model or self.MODELS["chat"]
        built_messages: list[dict[str, Any]] = []
        if system:
            built_messages.append({"role": "system", "content": system})
        built_messages.extend(messages)

        logger.info(f"MiMo chat: model={model}, messages={len(built_messages)}")
        resp = self.client.chat.completions.create(
            model=model,
            messages=built_messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return resp.choices[0].message.content or ""

    def vision(
        self,
        image_path: str | Path,
        prompt: str,
        model: str | None = None,
        max_tokens: int = 1024,
    ) -> str:
        """Analyze an image with MiMo Vision."""
        model = model or self.MODELS["vision"]
        path = Path(image_path)
        suffix = path.suffix.lower()
        mime_map = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
        mime = mime_map.get(suffix, "image/jpeg")

        with open(path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")

        logger.info(f"MiMo vision: model={model}, image={path.name}")
        resp = self.client.chat.completions.create(
            model=model,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
                ],
            }],
            max_tokens=max_tokens,
        )
        return resp.choices[0].message.content or ""

    def tts(
        self,
        text: str,
        voice: str = "nova",
        speed: float = 1.0,
        output_path: str | Path | None = None,
    ) -> Path:
        """Generate speech audio from text using MiMo TTS."""
        output_path = Path(output_path or "/tmp/moodcartography_tts.mp3")
        logger.info(f"MiMo TTS: voice={voice}, chars={len(text)}")
        resp = self.client.audio.speech.create(
            model=self.MODELS["tts"],
            voice=voice,
            input=text,
            speed=speed,
        )
        resp.stream_to_file(str(output_path))
        return output_path

    def stream_chat(
        self,
        messages: list[dict[str, Any]],
        model: str | None = None,
        system: str | None = None,
    ):
        """Stream chat completions (generator)."""
        model = model or self.MODELS["chat_pro"]
        built_messages: list[dict[str, Any]] = []
        if system:
            built_messages.append({"role": "system", "content": system})
        built_messages.extend(messages)

        stream = self.client.chat.completions.create(
            model=model, messages=built_messages, stream=True
        )
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
