import json
import logging
import math
from collections import Counter
from typing import List, Optional
import httpx

from app.config.settings import settings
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
    CourseCategory.HEALTH: ("건강", "검진", "의료", "병원", "치과", "안과", "정밀"),
    CourseCategory.FITNESS: ("운동", "헬스", "피트니스", "요가", "필라테스", "스트레칭", "체형"),
    CourseCategory.MENTAL: ("마음", "심리", "상담", "스트레스", "번아웃", "명상", "힐링", "eap"),
    CourseCategory.EDUCATION: ("교육", "학습", "자기계발", "직무", "ai", "온라인", "어학", "영어"),
    CourseCategory.FAMILY: ("가족", "자녀", "돌봄", "육아", "시터", "입시", "진로"),
    CourseCategory.CULTURE: ("문화", "공연", "영화", "전시", "도서", "취미", "클래스"),
    CourseCategory.TRAVEL: ("여행", "휴양", "숙박", "리조트", "호텔", "워케이션", "제주"),
    CourseCategory.FOOD: ("식사", "간식", "식음료", "푸드", "스낵", "식대", "커피"),
}

CATEGORY_NAMES = {
    CourseCategory.HEALTH: "건강/의료",
    CourseCategory.FITNESS: "운동/피트니스",
    CourseCategory.MENTAL: "심리상담/멘탈케어",
    CourseCategory.EDUCATION: "교육/자기계발",
    CourseCategory.FAMILY: "가족/자녀돌봄",
    CourseCategory.CULTURE: "문화/여가생활",
    CourseCategory.TRAVEL: "휴양/워케이션",
    CourseCategory.FOOD: "식대/사내스낵바",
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
        requirements: Optional[str] = None,
    ) -> RecommendResponse:
        logger.info(f"[RecommendService] 추천 요청 수신 - userId: {user_id}, industry: {industry}, "
                    f"employeeCount: {employee_count}, interestCategory: {interest_category}")

        # 1. 기 도입 복지 목록(ACTIVE) 조회 (추천 제외용)
        history = await enrollment_client.get_enrollment_history(user_id)
        active_ids = set(history.activeCourseIds)

        # 2. 전체 복지 프로그램 조회 (DB 실데이터)
        all_courses = await course_client.get_all_courses()
        active_courses = [course for course in all_courses if course.id in active_ids]
        candidates = [course for course in all_courses if course.id not in active_ids]

        # 3. 기업 Profile 특성 벡터 생성
        profile = self._profile_vector(
            active_courses, industry, employee_count, average_age, interest_category, requirements
        )
        max_popularity = max((course.enrollmentCount for course in candidates), default=1) or 1

        # 4. 코사인 유사도 및 인기도 기반 정렬
        ranked = sorted(
            candidates,
            key=lambda course: (
                cosine_similarity(profile, self._course_vector(course)),
                course.enrollmentCount,
            ),
            reverse=True,
        )[:self.MAX_RECOMMEND_COUNT]

        # 5. 추천 프로그램 리스트 구성
        recommendations = []
        for course in ranked:
            similarity = cosine_similarity(profile, self._course_vector(course))
            popularity = course.enrollmentCount / max_popularity
            score = round(min(0.99, max(0.50, similarity * 0.85 + popularity * 0.15)), 2)

            match_reason = self._generate_individual_reason(
                course, industry, employee_count, average_age, interest_category, requirements
            )

            recommendations.append(
                RecommendedCourse(
                    **course.model_dump(),
                    score=score,
                    matchReason=match_reason,
                )
            )

        dominant = interest_category or self._dominant_category(active_courses)

        # 6. LLM 기반 종합 추천 사유 생성 (OpenAI 연동 + Fallback 엔진)
        llm_summary = await self._generate_llm_summary(
            recommendations,
            active_courses,
            industry,
            employee_count,
            average_age,
            interest_category,
            requirements,
        )

        return RecommendResponse(
            userId=user_id,
            recommendedCourses=recommendations,
            basedOnCategory=dominant,
            message="기업 특성, 임직원 구성 및 복지 도입 이력을 분석한 AI 맞춤 추천 결과입니다.",
            llmSummary=llm_summary,
        )

    def _profile_vector(
        self,
        active_courses: List[CourseResponse],
        industry: Optional[str],
        employee_count: Optional[int],
        average_age: Optional[float],
        interest_category: Optional[CourseCategory],
        requirements: Optional[str],
    ) -> List[float]:
        weights = Counter(course.category for course in active_courses)

        # 관심 카테고리 가중치
        if interest_category in WELFIT_CATEGORIES:
            weights[interest_category] += 3.5

        # 업종별 특성 반영
        industry_text = (industry or "").lower()
        if any(word in industry_text for word in ("it", "tech", "정보", "스타트업", "소프트웨어", "개발")):
            weights[CourseCategory.MENTAL] += 2.0
            weights[CourseCategory.EDUCATION] += 2.0
            weights[CourseCategory.FOOD] += 1.5
        elif any(word in industry_text for word in ("제조", "건설", "물류", "생산", "공장")):
            weights[CourseCategory.HEALTH] += 2.5
            weights[CourseCategory.FITNESS] += 2.0
            weights[CourseCategory.FOOD] += 1.5
        elif any(word in industry_text for word in ("금융", "컨설팅", "전문직", "증권")):
            weights[CourseCategory.HEALTH] += 2.0
            weights[CourseCategory.MENTAL] += 2.0
            weights[CourseCategory.TRAVEL] += 1.5

        # 기업 규모 반영
        if employee_count:
            if employee_count >= 300:
                weights[CourseCategory.FAMILY] += 2.0
                weights[CourseCategory.HEALTH] += 1.5
            elif employee_count >= 50:
                weights[CourseCategory.CULTURE] += 1.5
                weights[CourseCategory.FOOD] += 1.5
            else:
                weights[CourseCategory.EDUCATION] += 1.5
                weights[CourseCategory.FOOD] += 1.5

        # 평균 연령 반영
        if average_age:
            if average_age >= 45:
                weights[CourseCategory.HEALTH] += 2.5
                weights[CourseCategory.FAMILY] += 2.0
            elif average_age >= 35:
                weights[CourseCategory.FAMILY] += 2.0
                weights[CourseCategory.FITNESS] += 1.5
            else:
                weights[CourseCategory.EDUCATION] += 2.0
                weights[CourseCategory.CULTURE] += 2.0
                weights[CourseCategory.FOOD] += 1.5

        # HR 담당자 추가 요구사항 키워드 반영
        req_text = (requirements or "").lower()
        if req_text:
            for cat, keywords in CATEGORY_KEYWORDS.items():
                if any(kw in req_text for kw in keywords):
                    weights[cat] += 3.0

        if not weights:
            return [1.0] * len(WELFIT_CATEGORIES)
        return [float(weights[category]) for category in WELFIT_CATEGORIES]

    def _course_vector(self, course: CourseResponse) -> List[float]:
        text = f"{course.title} {course.description or ''}".lower()
        vector = []
        for category in WELFIT_CATEGORIES:
            weight = 2.5 if course.category == category else 0.0
            weight += sum(0.6 for keyword in CATEGORY_KEYWORDS[category] if keyword in text)
            vector.append(weight)
        return vector

    def _dominant_category(self, courses: List[CourseResponse]) -> Optional[CourseCategory]:
        categories = [course.category for course in courses if course.category in WELFIT_CATEGORIES]
        return Counter(categories).most_common(1)[0][0] if categories else None

    def _generate_individual_reason(
        self,
        course: CourseResponse,
        industry: Optional[str],
        employee_count: Optional[int],
        average_age: Optional[float],
        interest_category: Optional[CourseCategory],
        requirements: Optional[str],
    ) -> str:
        cat_name = CATEGORY_NAMES.get(course.category, course.category.value)
        reasons = []

        if industry:
            reasons.append(f"{industry} 업계의 근무 특성과 임직원 직무 몰입도 향상에 기여합니다.")
        if employee_count and employee_count >= 100:
            reasons.append(f"{employee_count}명 규모 기업에 최적화된 운영 관리 및 만족도를 제공합니다.")
        if average_age:
            reasons.append(f"평균 연령 {int(average_age)}세 임직원들의 라이프스타일과 복지 선호도에 부합합니다.")

        if not reasons:
            reasons.append(f"현재 {course.enrollmentCount}개 기업이 도입하여 검증된 인기 {cat_name} 복지 프로그램입니다.")

        return " ".join(reasons)

    async def _generate_llm_summary(
        self,
        recommended_courses: List[RecommendedCourse],
        active_courses: List[CourseResponse],
        industry: Optional[str],
        employee_count: Optional[int],
        average_age: Optional[float],
        interest_category: Optional[CourseCategory],
        requirements: Optional[str],
    ) -> str:
        # 1. OpenAI API 호출 시도 (API Key가 제공된 경우)
        if settings.openai_api_key:
            try:
                summary = await self._call_openai_llm(
                    recommended_courses,
                    active_courses,
                    industry,
                    employee_count,
                    average_age,
                    interest_category,
                    requirements,
                )
                if summary:
                    return summary
            except Exception as e:
                logger.warning(f"[LLM] OpenAI API 호출 실패, 컨텍스트 엔진으로 폴백: {e}")

        # 2. Fallback: 컨텍스트 기반 자연어 추천 사유 엔진
        return self._generate_contextual_summary(
            recommended_courses,
            active_courses,
            industry,
            employee_count,
            average_age,
            interest_category,
            requirements,
        )

    async def _call_openai_llm(
        self,
        recommended_courses: List[RecommendedCourse],
        active_courses: List[CourseResponse],
        industry: Optional[str],
        employee_count: Optional[int],
        average_age: Optional[float],
        interest_category: Optional[CourseCategory],
        requirements: Optional[str],
    ) -> Optional[str]:
        course_list_str = "\n".join([
            f"- [{c.category.value}] {c.title}: {c.description} (가격: {int(c.price):,}원, 도입기업수: {c.enrollmentCount}개사)"
            for c in recommended_courses
        ])
        active_str = ", ".join([c.title for c in active_courses]) or "없음"

        prompt = f"""당신은 기업 복지 컨설팅 AI 전문가 'Welfit AI'입니다.
아래 기업의 정보와 DB에서 추천된 후보 복지 프로그램을 분석하여, HR 담당자에게 전하는 전문적이고 설득력 있는 추천 총평(3~4문장)을 작성해 주세요.

[기업 프로필]
- 업종: {industry or '미지정'}
- 임직원 수: {employee_count or '미지정'}명
- 평균 연령: {average_age or '미지정'}세
- 관심 분야: {interest_category.value if interest_category else '미지정'}
- HR 담당자 요구사항: {requirements or '없음'}
- 현재 도입 중인 복지: {active_str}

[추천된 Top 3 복지 프로그램]
{course_list_str}

[작성 지침]
1. 기업의 업종, 연령대, 규모 및 요구사항을 종합적으로 연결하여 추천 배경을 설명하세요.
2. 추천된 3개 복지 프로그램이 가져올 기업 생산성 및 임직원 만족도 효과를 강조하세요.
3. 정중하고 신뢰감 있는 비즈니스 톤으로 한국어로 작성하세요."""

        async with httpx.AsyncClient(timeout=10.0) as client:
            res = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.openai_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.llm_model,
                    "messages": [
                        {"role": "system", "content": "You are a professional B2B corporate welfare AI consultant."},
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.7,
                    "max_tokens": 500,
                },
            )
            if res.status_code == 200:
                data = res.json()
                return data["choices"][0]["message"]["content"].strip()
            else:
                logger.warning(f"[OpenAI API] 응답 오류: {res.status_code} - {res.text}")
                return None

    def _generate_contextual_summary(
        self,
        recommended_courses: List[RecommendedCourse],
        active_courses: List[CourseResponse],
        industry: Optional[str],
        employee_count: Optional[int],
        average_age: Optional[float],
        interest_category: Optional[CourseCategory],
        requirements: Optional[str],
    ) -> str:
        course_names = ", ".join([f"'{c.title}'" for c in recommended_courses[:2]])
        ind_desc = f"{industry} 산업군의 특성" if industry else "귀사의 조직 구성"
        scale_desc = f" {employee_count}명 규모에 맞는 복지 운영 효율성" if employee_count else ""
        age_desc = f" 및 평균 연령 {int(average_age)}세 임직원의 라이프사이클 수요" if average_age else ""

        summary = (
            f"Welfit AI 분석 결과, {ind_desc}{scale_desc}{age_desc}를 종합적으로 고려하여 {course_names} 등을 최우선 추천 프로그램으로 선정하였습니다. "
            f"현재 도입 중인 복지와의 시너지를 극대화하여 임직원 직무 몰입도 향상과 이탈 방지(리텐션)에 크게 기여할 것으로 기대됩니다."
        )
        return summary


recommend_service = RecommendService()
