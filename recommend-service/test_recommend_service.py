import unittest
from unittest.mock import AsyncMock, patch

from app.model.schemas import CourseCategory, CourseResponse, EnrollmentHistoryResponse
from app.service.recommend_service import RecommendService, cosine_similarity, course_client, enrollment_client


class RecommendServiceTest(unittest.TestCase):
    def test_profile_prefers_interest_category(self):
        service = RecommendService()
        profile = service._profile_vector([], None, None, None, CourseCategory.MENTAL, None)
        mental = service._course_vector(self._course(CourseCategory.MENTAL))
        fitness = service._course_vector(self._course(CourseCategory.FITNESS))
        self.assertGreater(cosine_similarity(profile, mental), cosine_similarity(profile, fitness))

    def test_profile_industry_and_requirements(self):
        service = RecommendService()
        profile = service._profile_vector([], "IT 스타트업", 120, 32.0, None, "개발자 스트레스 관리")
        mental = service._course_vector(self._course(CourseCategory.MENTAL))
        travel = service._course_vector(self._course(CourseCategory.TRAVEL))
        self.assertGreater(cosine_similarity(profile, mental), cosine_similarity(profile, travel))

    @staticmethod
    def _course(category):
        return CourseResponse(
            id=1,
            title="기업 맞춤형 심리상담 복지 프로그램",
            description="직무 스트레스 번아웃 케어",
            category=category,
            price=10000,
            instructorId=1,
            enrollmentCount=1,
            status="ACTIVE",
        )


class RecommendationFlowTest(unittest.IsolatedAsyncioTestCase):
    async def test_returns_top_three_and_excludes_active_program(self):
        courses = [
            CourseResponse(id=index, title=f"프로그램 {index}", description=f"설명 {index}",
                           category=category, price=10000,
                           instructorId=1, enrollmentCount=index * 10, status="ACTIVE")
            for index, category in enumerate(
                [CourseCategory.HEALTH, CourseCategory.MENTAL, CourseCategory.FITNESS,
                 CourseCategory.CULTURE, CourseCategory.FOOD], start=1
            )
        ]
        with patch.object(enrollment_client, "get_enrollment_history", AsyncMock(
            return_value=EnrollmentHistoryResponse(userId=1, activeCourseIds=[1])
        )), patch.object(course_client, "get_all_courses", AsyncMock(return_value=courses)):
            result = await RecommendService().get_recommendations(
                1,
                industry="IT",
                employee_count=100,
                interest_category=CourseCategory.MENTAL,
                requirements="야근이 잦아서 힐링 복지 필요"
            )

        # 1. Top 3 개수 확인
        self.assertEqual(3, len(result.recommendedCourses))
        # 2. 이미 도입한 복지(id=1) 제외 확인
        self.assertNotIn(1, [course.id for course in result.recommendedCourses])
        # 3. 점수 및 추천 사유 확인
        self.assertTrue(all(0.5 <= course.score <= 0.99 for course in result.recommendedCourses))
        self.assertTrue(all(course.matchReason is not None for course in result.recommendedCourses))
        # 4. LLM 종합 요약 리포트 확인
        self.assertIsNotNone(result.llmSummary)
        self.assertTrue(len(result.llmSummary) > 10)


if __name__ == "__main__":
    unittest.main()
