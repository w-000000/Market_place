<template>
  <div class="page-wrapper">
    <AppHeader />
    <main class="workspace">
      <section class="profile-bar">
        <div class="avatar">{{ auth.user?.name?.charAt(0) || '?' }}</div>
        <div><span>{{ isInstructor ? 'WELFIT PARTNER' : 'WELFIT COMPANY' }}</span><h1>{{ auth.user?.name || '사용자' }}</h1><p>{{ auth.user?.email || '-' }}</p></div>
        <strong>{{ isInstructor ? '복지 서비스 공급사' : '기업 HR 담당자' }}</strong>
      </section>

      <template v-if="!isInstructor">
        <section id="recommendations" class="recommend-head">
          <div><span>AI BENEFIT CURATION</span><h2>AI 맞춤 복지 추천</h2><p>기업 특성과 현재 이용 중인 복지를 조합해 도입 가능성이 높은 프로그램을 찾습니다.</p></div>
          <div class="ai-mark">✦</div>
        </section>

        <form class="profile-form" @submit.prevent="loadRecommendations">
          <label>업종<input v-model.trim="company.industry" placeholder="예: IT, 제조, 물류" /></label>
          <label>임직원 수<input v-model.number="company.employeeCount" type="number" min="1" placeholder="120" /></label>
          <label>평균 연령<input v-model.number="company.averageAge" type="number" min="15" max="100" placeholder="34" /></label>
          <label>관심 복지 분야<select v-model="company.interestCategory"><option value="">선택 안 함</option><option v-for="item in categories" :key="item.value" :value="item.value">{{ item.label }}</option></select></label>
          <button class="btn btn-primary" :disabled="recommendLoading">{{ recommendLoading ? '분석 중...' : '맞춤 추천 받기' }}</button>
        </form>

        <p v-if="recommendMessage" class="recommend-message">{{ recommendMessage }}</p>
        <div v-if="recommendLoading" class="loading-grid"><div v-for="i in 3" :key="i"></div></div>
        <div v-else-if="recommendations.length" class="recommend-grid"><CourseCard v-for="course in recommendations" :key="course.id" :course="course" /></div>
        <div v-else class="empty"><b>{{ recommendError || '추천할 프로그램이 없습니다.' }}</b><p>기업 정보를 입력하거나 도입 이력을 쌓으면 추천이 더 정확해집니다.</p></div>
      </template>

      <template v-else>
        <section class="supplier-head"><div><span>PARTNER CONSOLE</span><h2>공급 프로그램 관리</h2><p>등록한 프로그램과 기업 도입 현황을 관리하세요.</p></div><router-link to="/courses/new" class="btn btn-primary">새 프로그램 등록</router-link></section>
        <section class="metrics"><div><small>등록 프로그램</small><strong>{{ myCourses.length }}</strong></div><div><small>누적 도입 기업</small><strong>{{ totalEnrollmentCount }}</strong></div><div><small>운영 중</small><strong>{{ activeCourseCount }}</strong></div></section>
        <div v-if="instructorLoading" class="empty">프로그램을 불러오는 중입니다.</div>
        <div v-else-if="myCourses.length" class="supplier-list">
          <article v-for="course in myCourses" :key="course.id"><div><small>{{ course.category }}</small><h3>{{ course.title }}</h3><p>{{ course.description || '프로그램 설명이 없습니다.' }}</p></div><span>{{ course.status === 'ACTIVE' ? '운영 중' : '비활성' }}</span><strong>도입 기업 {{ course.enrollmentCount || 0 }}곳</strong><router-link :to="`/courses/${course.id}`">상세 보기 →</router-link></article>
        </div>
        <div v-else class="empty"><b>{{ instructorError || '등록한 프로그램이 없습니다.' }}</b><p>첫 복지 프로그램을 등록해 기업 고객을 만나보세요.</p></div>
      </template>
    </main>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import AppHeader from '@/components/AppHeader.vue'
import CourseCard from '@/components/CourseCard.vue'
import { useAuthStore } from '@/store/auth.js'
import { useCourseStore } from '@/store/course.js'
import { enrollmentApi } from '@/api/enrollment.js'
import { courseApi } from '@/api/course.js'

const auth = useAuthStore(), courseStore = useCourseStore()
const isInstructor = computed(() => auth.user?.role === 'INSTRUCTOR')
const recommendations = ref([]), recommendLoading = ref(false), recommendError = ref(''), recommendMessage = ref('')
const myCourses = ref([]), instructorLoading = ref(false), instructorError = ref('')
const company = reactive({ industry: '', employeeCount: null, averageAge: null, interestCategory: '' })
const categories = [
  { label: '건강', value: 'HEALTH' }, { label: '운동', value: 'FITNESS' }, { label: '마음건강', value: 'MENTAL' }, { label: '교육', value: 'EDUCATION' },
  { label: '가족', value: 'FAMILY' }, { label: '문화', value: 'CULTURE' }, { label: '여행', value: 'TRAVEL' }, { label: '식음료', value: 'FOOD' },
]
const totalEnrollmentCount = computed(() => myCourses.value.reduce((sum, course) => sum + Number(course.enrollmentCount || 0), 0))
const activeCourseCount = computed(() => myCourses.value.filter(course => course.status === 'ACTIVE').length)

async function loadRecommendations() {
  if (!auth.user?.id) return
  recommendLoading.value = true
  recommendError.value = ''
  try {
    const params = Object.fromEntries(Object.entries(company).filter(([, value]) => value !== '' && value !== null))
    const { data } = await enrollmentApi.getRecommendations(auth.user.id, params)
    recommendations.value = (data.recommendedCourses || []).map(courseStore.normalizeCourse)
    recommendMessage.value = data.message || ''
  } catch (error) {
    console.error('[MyPage] 추천 조회 실패:', error)
    recommendError.value = '추천 데이터를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.'
  } finally { recommendLoading.value = false }
}

async function loadSupplierCourses() {
  instructorLoading.value = true
  try {
    const { data } = await courseApi.getCourses()
    const items = Array.isArray(data?.data) ? data.data : Array.isArray(data) ? data : []
    myCourses.value = items.filter(course => Number(course.instructorId) === Number(auth.user?.id)).map(courseStore.normalizeCourse)
  } catch (error) {
    console.error('[MyPage] 공급 프로그램 조회 실패:', error)
    instructorError.value = '프로그램을 불러오지 못했습니다.'
  } finally { instructorLoading.value = false }
}

onMounted(() => isInstructor.value ? loadSupplierCourses() : loadRecommendations())
</script>

<style scoped>
.page-wrapper { min-height: 100vh; background: var(--color-bg-secondary); }.workspace { max-width: 1120px; margin: auto; padding: 36px 24px 80px; }.profile-bar { padding: 20px 24px; display: flex; align-items: center; gap: 15px; border: 1px solid var(--color-border); border-radius: 16px; background: white; }.avatar { width: 48px; height: 48px; display: grid; place-items: center; border-radius: 13px; color: white; background: var(--color-primary); font-weight: 800; }.profile-bar div:nth-child(2) { flex: 1; }.profile-bar span,.supplier-head span,.recommend-head span { color: var(--color-primary); font-size: 9px; font-weight: 800; letter-spacing: .12em; }.profile-bar h1 { font-size: 17px; }.profile-bar p { color: var(--color-text-muted); font-size: 10px; }.profile-bar > strong { padding: 6px 10px; border-radius: 999px; color: var(--color-primary); background: var(--color-primary-light); font-size: 10px; }.recommend-head,.supplier-head { margin: 54px 0 22px; display: flex; justify-content: space-between; align-items: end; }.recommend-head h2,.supplier-head h2 { margin: 7px 0; font-size: 29px; }.recommend-head p,.supplier-head p { color: var(--color-text-secondary); font-size: 12px; }.ai-mark { width: 55px; height: 55px; display: grid; place-items: center; border-radius: 17px; color: white; background: #173f34; font-size: 24px; }.profile-form { padding: 18px; display: grid; grid-template-columns: repeat(4,1fr) auto; align-items: end; gap: 10px; border: 1px solid var(--color-border); border-radius: 15px; background: white; }.profile-form label { color: var(--color-text-secondary); font-size: 10px; font-weight: 700; }.profile-form input,.profile-form select { width: 100%; margin-top: 6px; padding: 10px; border: 1px solid var(--color-border); border-radius: 8px; background: white; font: inherit; color: var(--color-text-primary); }.profile-form .btn { white-space: nowrap; }.recommend-message { margin: 18px 0 10px; color: var(--color-text-secondary); font-size: 11px; }.recommend-grid,.loading-grid { display: grid; grid-template-columns: repeat(3,1fr); gap: 14px; }.loading-grid div { height: 330px; border-radius: 18px; background: linear-gradient(90deg,#edf2f0,#fff,#edf2f0); background-size: 200%; animation: shimmer 1.4s infinite; }.metrics { display: grid; grid-template-columns: repeat(3,1fr); gap: 12px; }.metrics div { padding: 22px; border: 1px solid var(--color-border); border-radius: 14px; background: white; }.metrics small,.metrics strong { display: block; }.metrics small { color: var(--color-text-muted); font-size: 10px; }.metrics strong { margin-top: 5px; font-size: 27px; }.supplier-list { margin-top: 16px; display: grid; gap: 10px; }.supplier-list article { padding: 22px; display: grid; grid-template-columns: 1fr 80px 130px 80px; align-items: center; gap: 16px; border: 1px solid var(--color-border); border-radius: 14px; background: white; }.supplier-list small { color: var(--color-primary); font-size: 9px; font-weight: 700; }.supplier-list h3 { margin: 3px 0; font-size: 15px; }.supplier-list p { color: var(--color-text-muted); font-size: 10px; }.supplier-list > article > span { padding: 5px 8px; border-radius: 999px; color: var(--color-success); background: var(--color-success-light); font-size: 10px; }.supplier-list > article > strong,.supplier-list a { font-size: 11px; }.supplier-list a { color: var(--color-primary); font-weight: 700; }.empty { margin-top: 16px; padding: 60px 20px; text-align: center; border: 1px dashed var(--color-border-hover); border-radius: 15px; color: var(--color-text-muted); }.empty p { margin-top: 6px; font-size: 11px; }
@keyframes shimmer { to { background-position: -200% 0; } }
@media (max-width: 900px) { .profile-form { grid-template-columns: repeat(2,1fr); }.recommend-grid,.loading-grid { grid-template-columns: repeat(2,1fr); }.supplier-list article { grid-template-columns: 1fr 100px; } }
@media (max-width: 600px) { .profile-bar,.recommend-head,.supplier-head { align-items: flex-start; }.profile-bar > strong { display: none; }.profile-form,.recommend-grid,.loading-grid,.metrics { grid-template-columns: 1fr; }.recommend-head,.supplier-head { flex-direction: column; gap: 16px; }.supplier-list article { grid-template-columns: 1fr; } }
</style>
