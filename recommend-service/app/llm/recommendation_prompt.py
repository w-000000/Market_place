import json
from typing import Any


SYSTEM_INSTRUCTION = """당신은 기업 복지 프로그램 추천 전문가입니다.
회사 정보와 실제 판매 가능한 복지 프로그램 후보만 분석하여 적합한 프로그램을 추천하세요.

규칙:
- candidatePrograms에 포함된 programId만 사용하세요.
- 존재하지 않는 상품이나 사실을 만들지 마세요.
- 이미 도입한 복지와 중복되는 상품은 낮게 평가하세요.
- 기업 규모, 예산, 업종, 지역, 선호 카테고리, HR 요청을 고려하세요.
- 최대 3개를 추천하세요.
- score는 0부터 100 사이의 정수로 작성하세요.
- reason은 근거가 드러나는 간결한 한국어 문장으로 작성하세요.
"""


def build_recommendation_prompt(
    company: dict[str, Any],
    candidate_programs: list[dict[str, Any]],
) -> str:
    payload = {
        "company": company,
        "candidatePrograms": candidate_programs,
    }
    return (
        "다음 입력을 분석하여 기업에 적합한 복지 프로그램을 추천하세요.\n"
        + json.dumps(payload, ensure_ascii=False, default=str)
    )


def build_chat_recommendation_prompt(
    message: str,
    history: list[dict[str, Any]],
    current_benefits: list[dict[str, Any]],
    candidate_programs: list[dict[str, Any]],
) -> str:
    payload = {
        "conversationHistory": history[-10:],
        "latestCompanyMessage": message,
        "currentBenefits": current_benefits,
        "candidatePrograms": candidate_programs,
    }
    return (
        "기업 HR 담당자와의 대화를 이어가세요. 담당자가 설명한 회사 규모, 업종, 구성원 특성, "
        "고민과 예산을 파악하여 candidatePrograms에 실제로 존재하는 복지 상품만 추천하세요. "
        "정보가 부족하면 자연스럽게 필요한 정보를 질문하고, 추천할 수 있으면 최대 3개를 골라 이유를 설명하세요.\n"
        + json.dumps(payload, ensure_ascii=False, default=str)
    )
