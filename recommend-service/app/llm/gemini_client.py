import asyncio
import os
from typing import Any

from google import genai
from google.genai import types
from pydantic import BaseModel, Field

from app.llm.recommendation_prompt import SYSTEM_INSTRUCTION
from app.config.settings import settings


class LlmRecommendation(BaseModel):
    programId: int
    score: int = Field(ge=0, le=100)
    reason: str = Field(min_length=1)


class LlmRecommendationResult(BaseModel):
    recommendations: list[LlmRecommendation]


class LlmChatResult(BaseModel):
    reply: str
    recommendations: list[LlmRecommendation]


class GeminiClient:
    def __init__(self, api_key: str | None = None, model: str | None = None):
        resolved_key = api_key or settings.gemini_api_key or os.getenv("GEMINI_API_KEY")
        if not resolved_key:
            raise ValueError("GEMINI_API_KEY가 설정되지 않았습니다.")

        self._client = genai.Client(api_key=resolved_key)
        self._model = model or settings.gemini_model or os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

    async def generate_recommendations(self, prompt: str) -> LlmRecommendationResult:
        response = await asyncio.to_thread(
            self._client.models.generate_content,
            model=self._model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=LlmRecommendationResult,
                temperature=0.2,
            ),
        )

        if not response.text:
            raise RuntimeError("Gemini가 빈 응답을 반환했습니다.")
        return LlmRecommendationResult.model_validate_json(response.text)

    async def generate_chat_recommendations(self, prompt: str) -> LlmChatResult:
        response = await asyncio.to_thread(
            self._client.models.generate_content,
            model=self._model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=LlmChatResult,
                temperature=0.35,
            ),
        )
        if not response.text:
            raise RuntimeError("Gemini가 빈 응답을 반환했습니다.")
        return LlmChatResult.model_validate_json(response.text)
