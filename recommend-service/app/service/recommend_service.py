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

    async def get_recommendations(
        self,
        user_id: int,
        industry: Optional[str] = None,
        employee_count: Optional[int] = None,
        average_age: Optional[float] = None,
        interest_category: Optional[CourseCategory] = None,
    ) -> RecommendResponse:
        history = await enrollment_client.get_enrollment_history(user_id)
        active_ids = set(history.activeCourseIds)
        all_courses = await course_client.get_all_courses()
        active_courses = [course for course in all_courses if course.id in active_ids]
        candidates = [course for course in all_courses if course.id not in active_ids]

        profile = self._profile_vector(
            active_courses, industry, employee_count, average_age, interest_category
        )
        max_popularity = max((course.enrollmentCount for course in candidates), default=1) or 1

        ranked = sorted(
            candidates,
            key=lambda course: (
                cosine_similarity(profile, self._course_vector(course)),
                course.enrollmentCount,
            ),
            reverse=True,
        )[:self.MAX_RECOMMEND_COUNT]

        recommendations = []
        for course in ranked:
            similarity = cosine_similarity(profile, self._course_vector(course))
            popularity = course.enrollmentCount / max_popularity
            recommendations.append(
                RecommendedCourse(
                    **course.model_dump(),
                    score=round(min(0.99, similarity * 0.9 + popularity * 0.1), 2),
                )
            )

        dominant = interest_category or self._dominant_category(active_courses)
        return RecommendResponse(
            userId=user_id,
            recommendedCourses=recommendations,
            basedOnCategory=dominant,
            message="기업 특성과 현재 도입 현황을 반영한 추천입니다",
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
