import logging
from typing import Any

from app.llm.gemini_client import GeminiClient
from app.llm.recommendation_prompt import build_recommendation_prompt


logger = logging.getLogger(__name__)


class RecommendationEngine:
    def __init__(self, client: GeminiClient | None = None):
        self._client = client

    async def recommend(
        self,
        company: dict[str, Any],
        candidate_programs: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        if not candidate_programs:
            return []

        candidate_ids = {
            int(program["programId"])
            for program in candidate_programs
            if program.get("programId") is not None
        }
        if not candidate_ids:
            return []

        try:
            client = self._client or GeminiClient()
            prompt = build_recommendation_prompt(company, candidate_programs)
            result = await client.generate_recommendations(prompt)

            validated: list[dict[str, Any]] = []
            seen_ids: set[int] = set()
            for item in result.recommendations:
                if item.programId not in candidate_ids or item.programId in seen_ids:
                    continue
                seen_ids.add(item.programId)
                validated.append(item.model_dump())

            return sorted(validated, key=lambda item: item["score"], reverse=True)[:3]
        except Exception:
            logger.exception("Gemini 추천에 실패하여 규칙 기반 fallback을 사용합니다.")
            return self._fallback(company, candidate_programs)

    @staticmethod
    def _fallback(
        company: dict[str, Any],
        candidate_programs: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        preferred = {str(value).upper() for value in company.get("preferredCategories", [])}
        current = {str(value).upper() for value in company.get("currentBenefits", [])}
        budget = company.get("budgetPerEmployee")

        ranked: list[dict[str, Any]] = []
        for program in candidate_programs:
            program_id = program.get("programId")
            if program_id is None:
                continue

            category = str(program.get("category", "")).upper()
            price = program.get("pricePerEmployee")
            score = 50
            reasons: list[str] = []

            if category in preferred:
                score += 30
                reasons.append("선호 카테고리에 해당합니다")
            if category in current:
                score -= 25
                reasons.append("기존 복지와 중복될 수 있습니다")
            if budget is not None and price is not None:
                if float(price) <= float(budget):
                    score += 15
                    reasons.append("예산 범위에 적합합니다")
                else:
                    score -= 20
                    reasons.append("예산을 초과합니다")

            ranked.append(
                {
                    "programId": int(program_id),
                    "score": max(0, min(100, score)),
                    "reason": ", ".join(reasons) or "기본 조건을 충족하는 후보입니다",
                }
            )

        return sorted(ranked, key=lambda item: item["score"], reverse=True)[:3]
