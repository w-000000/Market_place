import logging
from typing import Optional
from fastapi import APIRouter, Depends, Query
from app.config.security import verify_token
from app.model.schemas import CourseCategory, RecommendRequest, RecommendResponse
from app.service.recommend_service import recommend_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/recommend", tags=["recommend"])


@router.get("/{user_id}", response_model=RecommendResponse)
async def get_recommendations(
    user_id: int,
    industry: Optional[str] = None,
    employee_count: Optional[int] = Query(None, alias="employeeCount", ge=1),
    average_age: Optional[float] = Query(None, alias="averageAge", ge=15, le=100),
    interest_category: Optional[CourseCategory] = Query(None, alias="interestCategory"),
    requirements: Optional[str] = None,
    token_payload: dict = Depends(verify_token),
):
    """
    GET /api/recommend/{userId} - 기업 맞춤형 복지 프로그램 AI 추천
    - 기 도입된 복지 프로그램(ACTIVE) 자동 제외
    - 기업 프로필(업종, 규모, 연령, 관심사, 요구사항)과 DB 복지 프로그램 간 코사인 유사도 매칭
    - LLM 기반 맞춤 추천 사유 제공
    """
    logger.info(f"[Router] GET 추천 요청 - userId: {user_id}")
    return await recommend_service.get_recommendations(
        user_id,
        industry=industry,
        employee_count=employee_count,
        average_age=average_age,
        interest_category=interest_category,
        requirements=requirements,
    )


@router.post("/{user_id}", response_model=RecommendResponse)
async def post_recommendations(
    user_id: int,
    request: RecommendRequest,
    token_payload: dict = Depends(verify_token),
):
    """
    POST /api/recommend/{userId} - 기업 맞춤형 복지 프로그램 AI 추천 (JSON Body)
    """
    logger.info(f"[Router] POST 추천 요청 - userId: {user_id}, payload: {request}")
    return await recommend_service.get_recommendations(
        user_id,
        industry=request.industry,
        employee_count=request.employeeCount,
        average_age=request.averageAge,
        interest_category=request.interestCategory,
        requirements=request.requirements,
    )


@router.get("/health", include_in_schema=False)
async def health_check():
    return {"status": "UP", "service": "recommend-service"}
