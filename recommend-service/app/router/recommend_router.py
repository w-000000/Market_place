import logging
from fastapi import APIRouter, Depends, Query
from app.config.security import verify_token
from app.model.schemas import CourseCategory, RecommendChatRequest, RecommendChatResponse, RecommendResponse
from app.service.recommend_service import recommend_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/recommend", tags=["recommend"])


@router.post("/chat/{user_id}", response_model=RecommendChatResponse)
async def chat_recommendations(
    user_id: int,
    request: RecommendChatRequest,
    token_payload: dict = Depends(verify_token),
):
    reply, courses = await recommend_service.chat(
        user_id,
        request.message,
        [item.model_dump() for item in request.history],
    )
    return RecommendChatResponse(reply=reply, recommendedCourses=courses)


@router.get("/{user_id}", response_model=RecommendResponse)
async def get_recommendations(
    user_id: int,
    industry: str | None = None,
    employee_count: int | None = Query(None, alias="employeeCount", ge=1),
    average_age: float | None = Query(None, alias="averageAge", ge=15, le=100),
    location: str | None = None,
    budget_per_employee: float | None = Query(None, alias="budgetPerEmployee", ge=0),
    interest_category: CourseCategory | None = Query(None, alias="interestCategory"),
    token_payload: dict = Depends(verify_token)
):
    """
    GET /recommend/{userId} - 사용자 기반 강의 추천

    추천 규칙:
    - 수강 이력 있음: 최빈 카테고리 기반 미수강 강의 추천 (수강생 수 기준 정렬)
    - 수강 이력 없음: 전체 인기 강의 추천
    """
    logger.info(f"[Router] 추천 요청 - userId: {user_id}")
    return await recommend_service.get_recommendations(
        user_id,
        industry=industry,
        employee_count=employee_count,
        average_age=average_age,
        location=location,
        budget_per_employee=budget_per_employee,
        interest_category=interest_category,
    )


@router.get("/health", include_in_schema=False)
async def health_check():
    return {"status": "UP", "service": "recommend-service"}
