from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum
from decimal import Decimal
from datetime import datetime


class CourseCategory(str, Enum):
    HEALTH = "HEALTH"
    FITNESS = "FITNESS"
    MENTAL = "MENTAL"
    EDUCATION = "EDUCATION"
    FAMILY = "FAMILY"
    CULTURE = "CULTURE"
    TRAVEL = "TRAVEL"
    FOOD = "FOOD"
    BACKEND = "BACKEND"
    FRONTEND = "FRONTEND"
    DEVOPS = "DEVOPS"
    DATA_SCIENCE = "DATA_SCIENCE"
    MOBILE = "MOBILE"
    SECURITY = "SECURITY"
    DATABASE = "DATABASE"
    OTHER = "OTHER"


class CourseResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    category: CourseCategory
    price: Decimal
    instructorId: int
    enrollmentCount: int
    status: str
    createdAt: Optional[datetime] = None


class EnrollmentHistoryResponse(BaseModel):
    userId: int
    activeCourseIds: List[int]


class RecommendedCourse(CourseResponse):
    score: float
    reason: Optional[str] = None


class RecommendResponse(BaseModel):
    userId: int
    recommendedCourses: List[RecommendedCourse]
    basedOnCategory: Optional[CourseCategory] = None
    message: str


class ChatMessage(BaseModel):
    role: str
    content: str


class RecommendChatRequest(BaseModel):
    message: str
    history: List[ChatMessage] = Field(default_factory=list)


class RecommendChatResponse(BaseModel):
    reply: str
    recommendedCourses: List[RecommendedCourse]


class ApiResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None
