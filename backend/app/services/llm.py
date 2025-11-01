from typing import Any, Dict, List, Optional
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential
from ..config import settings


class LLMClient:
    def __init__(self):
        self.client = OpenAI(
            base_url=settings.nvidia_base_url,
            api_key=settings.nvidia_api_key,
        )
        self.model = settings.llm_model

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.2, max_tokens: int = 2048) -> str:
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            top_p=1,
            max_tokens=max_tokens,
            stream=False,
        )
        reasoning = getattr(completion.choices[0].message, "reasoning_content", None)
        if reasoning:
            # Returned for debugging, not persisted here
            pass
        return completion.choices[0].message.content


llm = LLMClient()

