import { defineStore } from 'pinia'
import { ref } from 'vue'
import { courseApi } from '@/api/course.js'

export const useCourseStore = defineStore('course', () => {
  const courses = ref([])
  const selectedCourse = ref(null)
  const loading = ref(false)
  const error = ref(null)
  const selectedCategory = ref('전체')

  const categories = ['전체', '건강', '운동', '마음건강', '교육', '가족', '문화', '여행', '식음료']

  // 백엔드 카테고리 → 프론트 표시용 카테고리
  const categoryLabelMap = {
    HEALTH: '건강',
    FITNESS: '운동',
    MENTAL: '마음건강',
    EDUCATION: '교육',
    FAMILY: '가족',
    CULTURE: '문화',
    TRAVEL: '여행',
    FOOD: '식음료',
    BACKEND: '백엔드',
    FRONTEND: '프론트엔드',
    DEVOPS: 'DevOps',
    DATA: '데이터',
    AI: 'AI'
  }

  function normalizeCategory(category) {
    if (!category) return ''
    return categoryLabelMap[category] || category
  }

  function normalizeCourse(course) {
    if (!course || typeof course !== 'object') return course

    return {
      ...course,
      category: normalizeCategory(course.category)
    }
  }

  async function fetchCourses() {
    loading.value = true
    error.value = null

    try {
      const res = await courseApi.getAll()
      const rawCourses = Array.isArray(res.data?.data)
        ? res.data.data
        : Array.isArray(res.data)
          ? res.data
          : []

      courses.value = rawCourses.map(normalizeCourse)

    } catch (e) {
      console.error('[CourseStore] fetchCourses failed:', e)
      error.value = e.message || '복지 프로그램 목록을 불러오지 못했습니다.'
      courses.value = []
    } finally {
      loading.value = false
    }
  }

  async function fetchCourse(id) {
    loading.value = true
    error.value = null

    try {
      const res = await courseApi.getById(id)
      const rawCourse =
        res.data?.data && typeof res.data.data === 'object'
          ? res.data.data
          : res.data

      selectedCourse.value = normalizeCourse(rawCourse)

    } catch (e) {
      console.error('[CourseStore] fetchCourse failed:', e)
      error.value = e.message || '복지 프로그램 정보를 불러오지 못했습니다.'
      selectedCourse.value = null
    } finally {
      loading.value = false
    }
  }

  function setCategory(cat) {
    selectedCategory.value = cat
  }

  return {
    courses,
    selectedCourse,
    loading,
    error,
    categories,
    selectedCategory,
    categoryLabelMap,
    normalizeCategory,
    normalizeCourse,
    fetchCourses,
    fetchCourse,
    setCategory
  }
})
