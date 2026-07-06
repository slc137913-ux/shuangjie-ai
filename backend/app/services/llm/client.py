"""Unified LLM API client.

Supports any OpenAI-compatible API (DeepSeek, OpenAI, Qwen, etc.).
Configurable via settings: API key, base URL, model name.
"""

from typing import Optional
from openai import AsyncOpenAI

from app.config import settings


class LLMClient:
    """Async LLM client for analysis and matching."""

    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.llm_api_key or "sk-placeholder",
            base_url=settings.llm_api_base,
        )
        self.model = settings.llm_model

    async def chat(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.1,
        max_tokens: int = 1024,
    ) -> str:
        """Send a chat completion request."""
        try:
            resp = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return resp.choices[0].message.content or ""
        except Exception as e:
            print(f"[LLM] API call failed: {e}")
            return ""

    async def chat_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.1,
    ) -> dict:
        """Send a chat completion and parse JSON response."""
        import json
        try:
            resp = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                response_format={"type": "json_object"},
                temperature=temperature,
            )
            content = resp.choices[0].message.content or "{}"
            return json.loads(content)
        except Exception as e:
            print(f"[LLM] JSON API call failed: {e}")
            return {}


# Global singleton
_llm_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    """Get or create the global LLM client instance."""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
