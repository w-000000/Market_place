import asyncio

from dotenv import load_dotenv

from app.llm.recommendation_engine import RecommendationEngine


COMPANY = {
    "companyId": 1,
    "employeeCount": 350,
    "averageAge": 34,
    "industry": "IT",
    "location": "서울",
    "budgetPerEmployee": 500000,
    "currentBenefits": ["ONLINE_EDUCATION", "MEAL"],
    "preferredCategories": ["HEALTH", "COUNSELING"],
    "hrRequest": "직원 건강과 스트레스 관리에 도움이 되는 복지를 원함",
}

CANDIDATE_PROGRAMS = [
    {
        "programId": 101,
        "name": "임직원 종합 건강검진",
        "category": "HEALTH",
        "providerName": "헬스케어 A",
        "pricePerEmployee": 300000,
        "minEmployees": 100,
        "maxEmployees": 1000,
        "regions": ["서울", "경기"],
        "description": "종합검진과 결과 상담 제공",
    },
    {
        "programId": 102,
        "name": "비대면 심리 상담",
        "category": "COUNSELING",
        "providerName": "마음케어 B",
        "pricePerEmployee": 180000,
        "minEmployees": 10,
        "maxEmployees": 2000,
        "regions": ["전국"],
        "description": "임직원 대상 익명 비대면 심리 상담",
    },
    {
        "programId": 103,
        "name": "직무 온라인 교육",
        "category": "ONLINE_EDUCATION",
        "providerName": "러닝 C",
        "pricePerEmployee": 120000,
        "minEmployees": 20,
        "maxEmployees": 5000,
        "regions": ["전국"],
        "description": "직무별 온라인 교육 콘텐츠 제공",
    },
]


async def main() -> None:
    load_dotenv()
    recommendations = await RecommendationEngine().recommend(COMPANY, CANDIDATE_PROGRAMS)
    for recommendation in recommendations:
        print(recommendation)


if __name__ == "__main__":
    asyncio.run(main())
