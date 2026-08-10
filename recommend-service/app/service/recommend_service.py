import logging
import math
from collections import Counter
from typing import List, Optional

from app.client.course_client import course_client
from app.client.enrollment_client import enrollment_client
from app.model.schemas import (
    CourseCategory,
    CourseResponse,
    RecommendedCourse,
    RecommendResponse,
)
from app.llm.recommendation_engine import RecommendationEngine
from app.llm.gemini_client import GeminiClient
from app.llm.recommendation_prompt import build_chat_recommendation_prompt

logger = logging.getLogger(__name__)

WELFIT_CATEGORIES = [
    CourseCategory.HEALTH,
    CourseCategory.FITNESS,
    CourseCategory.MENTAL,
    CourseCategory.EDUCATION,
    CourseCategory.FAMILY,
    CourseCategory.CULTURE,
    CourseCategory.TRAVEL,
    CourseCategory.FOOD,
]

CATEGORY_KEYWORDS = {
    CourseCategory.HEALTH: ("건강", "검진", "의료", "병원"),
    CourseCategory.FITNESS: ("운동", "헬스", "피트니스", "요가"),
    CourseCategory.MENTAL: ("마음", "심리", "상담", "스트레스"),
    CourseCategory.EDUCATION: ("교육", "학습", "자기계발", "직무"),
    CourseCategory.FAMILY: ("가족", "자녀", "돌봄", "육아"),
    CourseCategory.CULTURE: ("문화", "공연", "영화", "전시"),
    CourseCategory.TRAVEL: ("여행", "휴양", "숙박", "리조트"),
    CourseCategory.FOOD: ("식사", "간식", "식음료", "푸드"),
}


def cosine_similarity(left: List[float], right: List[float]) -> float:
    dot = sum(a * b for a, b in zip(left, right))
    magnitude = math.sqrt(sum(v * v for v in left)) * math.sqrt(sum(v * v for v in right))
    return dot / magnitude if magnitude else 0.0


class RecommendService:
    MAX_RECOMMEND_COUNT = 3

    def __init__(self, recommendation_engine: RecommendationEngine | None = None):
        self._recommendation_engine = recommendation_engine or RecommendationEngine()

    async def chat(self, user_id: int, message: str, history: list[dict]) -> tuple[str, list[RecommendedCourse]]:
        enrollment_history = await enrollment_client.get_enrollment_history(user_id)
        active_ids = set(enrollment_history.activeCourseIds)
        all_courses = await course_client.get_all_courses()
        active_courses = [course for course in all_courses if course.id in active_ids]
        candidates = [course for course in all_courses if course.id not in active_ids and course.status == "ACTIVE"]

        current_benefits = [self._program_payload(course) for course in active_courses]
        candidate_programs = [self._program_payload(course) for course in candidates]
        if not candidate_programs:
            return "현재 등록된 복지 상품이 없어 추천할 수 없습니다. 공급업체 상품이 등록되면 다시 알려드릴게요.", []

        prompt = build_chat_recommendation_prompt(message, history, current_benefits, candidate_programs)
        course_map = {course.id: course for course in candidates}
        recommendations = []
        
        try:
            result = await GeminiClient().generate_chat_recommendations(prompt)
            seen = set()
            for item in result.recommendations:
                course = course_map.get(item.programId)
                if not course or course.id in seen:
                    continue
                seen.add(course.id)
                recommendations.append(RecommendedCourse(
                    **course.model_dump(),
                    score=round(item.score / 100, 2),
                    reason=item.reason,
                ))
            return result.reply, recommendations[:3]
        except Exception as e:
            logger.warning(f"[Chat] Gemini API 호출 실패로 규칙 기반 챗봇 응답으로 대체: {e}")
            fallback_items = self._recommendation_engine._fallback(
                {"preferredCategories": [], "currentBenefits": [c.category.value for c in active_courses]},
                candidate_programs
            )
            for item in fallback_items:
                course = course_map.get(int(item["programId"]))
                if course:
                    recommendations.append(RecommendedCourse(
                        **course.model_dump(),
                        score=round(float(item["score"]) / 100, 2),
                        reason=item.get("reason"),
                    ))
            top_names = ", ".join([f"'{c.title}'" for c in recommendations[:2]])
            reply = (
                f"담당자님께서 문의하신 내용('{message}')을 바탕으로 현재 조직에 가장 적합한 복지 프로그램을 분석했습니다. "
                f"현재 등록된 복지 중 {top_names} 프로그램이 도입 효과가 높을 것으로 추천드립니다. "
                f"구체적인 임직원 규모나 예산 범위를 말씀해 주시면 더 정밀하게 안내해 드리겠습니다!"
            )
            return reply, recommendations[:3]

    @staticmethod
    def _program_payload(course: CourseResponse) -> dict:
        return {
            "programId": course.id,
            "name": course.title,
            "description": course.description,
            "category": course.category.value,
            "pricePerEmployee": float(course.price),
            "providerId": course.instructorId,
            "adoptionCount": course.enrollmentCount,
        }

    async def get_recommendations(
        self,
        user_id: int,
        industry: Optional[str] = None,
        employee_count: Optional[int] = None,
        average_age: Optional[float] = None,
        location: Optional[str] = None,
        budget_per_employee: Optional[float] = None,
        interest_category: Optional[CourseCategory] = None,
    ) -> RecommendResponse:
        history = await enrollment_client.get_enrollment_history(user_id)
        active_ids = set(history.activeCourseIds)
        all_courses = await course_client.get_all_courses()
        active_courses = [course for course in all_courses if course.id in active_ids]
        candidates = [course for course in all_courses if course.id not in active_ids]

        company = {
            "companyId": user_id,
            "industry": industry,
            "employeeCount": employee_count,
            "averageAge": average_age,
            "location": location,
            "budgetPerEmployee": budget_per_employee,
            "preferredCategories": [interest_category.value] if interest_category else [],
            "currentBenefits": [course.category.value for course in active_courses],
        }
        candidate_programs = [
            {
                "programId": course.id,
                "name": course.title,
                "description": course.description,
                "category": course.category.value,
                "pricePerEmployee": float(course.price),
                "providerId": course.instructorId,
                "adoptionCount": course.enrollmentCount,
            }
            for course in candidates
        ]

        ai_results = await self._recommendation_engine.recommend(company, candidate_programs)
        course_map = {course.id: course for course in candidates}
        recommendations = []
        for item in ai_results:
            course = course_map.get(int(item["programId"]))
            if not course:
                continue
            recommendations.append(
                RecommendedCourse(
                    **course.model_dump(),
                    score=round(float(item["score"]) / 100, 2),
                    reason=item.get("reason"),
                )
            )

        dominant = interest_category or self._dominant_category(active_courses)
        return RecommendResponse(
            userId=user_id,
            recommendedCourses=recommendations,
            basedOnCategory=dominant,
            message="Gemini가 기업 특성과 현재 도입 현황을 분석한 추천입니다",
        )

    def _profile_vector(
        self,
        active_courses: List[CourseResponse],
        industry: Optional[str],
        employee_count: Optional[int],
        average_age: Optional[float],
        interest_category: Optional[CourseCategory],
    ) -> List[float]:
        weights = Counter(course.category for course in active_courses)
        if interest_category in WELFIT_CATEGORIES:
            weights[interest_category] += 3

        industry_text = (industry or "").lower()
        if any(word in industry_text for word in ("it", "tech", "정보", "스타트업")):
            weights[CourseCategory.MENTAL] += 1
            weights[CourseCategory.EDUCATION] += 1
        elif any(word in industry_text for word in ("제조", "건설", "물류")):
            weights[CourseCategory.HEALTH] += 1
            weights[CourseCategory.FITNESS] += 1

        if employee_count:
            weights[CourseCategory.FAMILY if employee_count >= 300 else CourseCategory.CULTURE] += 1
        if average_age:
            weights[CourseCategory.HEALTH if average_age >= 40 else CourseCategory.FITNESS] += 1

        if not weights:
            return [1.0] * len(WELFIT_CATEGORIES)
        return [float(weights[category]) for category in WELFIT_CATEGORIES]

    def _course_vector(self, course: CourseResponse) -> List[float]:
        text = f"{course.title} {course.description or ''}".lower()
        vector = []
        for category in WELFIT_CATEGORIES:
            weight = 2.0 if course.category == category else 0.0
            weight += sum(0.5 for keyword in CATEGORY_KEYWORDS[category] if keyword in text)
            vector.append(weight)
        return vector

    def _dominant_category(self, courses: List[CourseResponse]) -> Optional[CourseCategory]:
        categories = [course.category for course in courses if course.category in WELFIT_CATEGORIES]
        return Counter(categories).most_common(1)[0][0] if categories else None


recommend_service = RecommendService()
