import unittest
from unittest.mock import AsyncMock, patch

from app.model.schemas import CourseCategory, CourseResponse, EnrollmentHistoryResponse
from app.service.recommend_service import RecommendService, cosine_similarity, course_client, enrollment_client


class RecommendServiceTest(unittest.TestCase):
    def test_profile_prefers_interest_category(self):
        service = RecommendService()
        profile = service._profile_vector([], None, None, None, CourseCategory.MENTAL)
        mental = service._course_vector(self._course(CourseCategory.MENTAL))
        fitness = service._course_vector(self._course(CourseCategory.FITNESS))
        self.assertGreater(cosine_similarity(profile, mental), cosine_similarity(profile, fitness))

    @staticmethod
    def _course(category):
        return CourseResponse(
            id=1,
            title="기업 복지 프로그램",
            category=category,
            price=10000,
            instructorId=1,
            enrollmentCount=1,
            status="ACTIVE",
        )


class RecommendationFlowTest(unittest.IsolatedAsyncioTestCase):
    async def test_returns_top_three_and_excludes_active_program(self):
        courses = [
            CourseResponse(id=index, title=f"프로그램 {index}", category=category, price=10000,
                           instructorId=1, enrollmentCount=index, status="ACTIVE")
            for index, category in enumerate(
                [CourseCategory.HEALTH, CourseCategory.MENTAL, CourseCategory.FITNESS,
                 CourseCategory.CULTURE, CourseCategory.FOOD], start=1
            )
        ]
        with patch.object(enrollment_client, "get_enrollment_history", AsyncMock(
            return_value=EnrollmentHistoryResponse(userId=1, activeCourseIds=[1])
        )), patch.object(course_client, "get_all_courses", AsyncMock(return_value=courses)):
            result = await RecommendService().get_recommendations(
                1, interest_category=CourseCategory.MENTAL
            )

        self.assertEqual(3, len(result.recommendedCourses))
        self.assertNotIn(1, [course.id for course in result.recommendedCourses])
        self.assertTrue(all(0 <= course.score <= 0.99 for course in result.recommendedCourses))


if __name__ == "__main__":
    unittest.main()
