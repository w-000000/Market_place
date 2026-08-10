<template>
  <div class="page-wrapper">
    <AppHeader />
    <main v-if="course" class="detail-layout">
      <router-link to="/courses" class="back-link">← 복지 프로그램</router-link>
      <section class="program-header">
        <div class="program-copy fade-in-up">
          <span class="category">{{ course.category }}</span>
          <h1>{{ course.title }}</h1>
          <p>{{ course.description || '기업 구성원의 일상과 업무 경험을 개선하는 복지 프로그램입니다.' }}</p>
          <div class="facts">
            <div><small>서비스 공급사</small><strong>{{ providerName }}</strong></div>
            <div><small>도입 기업</small><strong>{{ enrollmentCount }}곳</strong></div>
            <div><small>운영 상태</small><strong>신청 가능</strong></div>
          </div>
        </div>
        <div class="program-symbol" :style="{ background: visual.surface, color: visual.color }">
          <span>{{ visual.icon }}</span><small>{{ course.category }} BENEFIT</small>
        </div>
      </section>

      <section class="detail-grid">
        <article class="description-card">
          <span class="section-label">PROGRAM OVERVIEW</span>
          <h2>프로그램 상세 안내</h2>
          <p>{{ course.description || '공급사가 제공하는 상세 프로그램 정보입니다.' }}</p>
          <div class="feature-grid">
            <div><span>01</span><b>기업 맞춤 운영</b><small>기업 규모와 이용 조건을 반영합니다.</small></div>
            <div><span>02</span><b>간편한 도입 절차</b><small>Welfit에서 신청 현황을 관리합니다.</small></div>
            <div><span>03</span><b>통합 계약 관리</b><small>프로그램 계약과 결제를 연결합니다.</small></div>
          </div>
        </article>

        <aside class="apply-card">
          <span>기업 계약 가격</span>
          <strong>₩{{ price }}</strong>
          <small>세부 이용 인원과 조건은 공급사 협의에 따라 달라질 수 있습니다.</small>
          <button class="btn btn-primary" :disabled="buttonDisabled" @click="handlePrimaryAction">
            {{ enrolling ? '처리 중...' : buttonLabel }}
          </button>
          <p v-if="enrollError" class="error-msg">{{ enrollError }}</p>
          <p class="helper">{{ helperText }}</p>
          <ul><li>✓ 기존 API를 통한 안전한 신청</li><li>✓ 도입 현황에서 상태 확인</li><li>✓ 결제 완료 시 자동 이용 전환</li></ul>
        </aside>
      </section>
    </main>
    <div v-else class="loading-center"><div v-if="loading" class="spinner"></div><p v-else>복지 프로그램 정보를 불러오지 못했습니다.</p></div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppHeader from '@/components/AppHeader.vue'
import { useCourseStore } from '@/store/course.js'
import { enrollmentApi } from '@/api/enrollment.js'
import { useAuthStore } from '@/store/auth.js'

const route = useRoute()
const router = useRouter()
const courseStore = useCourseStore()
const auth = useAuthStore()
const enrolling = ref(false)
const enrollError = ref('')
const enrollmentStatus = ref('NONE')

const course = computed(() => courseStore.selectedCourse)
const loading = computed(() => courseStore.loading)
const isInstructor = computed(() => auth.user?.role === 'INSTRUCTOR')
const visuals = {
  '건강': { icon: '✚', color: '#167a5b', surface: '#e8f6f1' }, '운동': { icon: '↗', color: '#2368a2', surface: '#eaf3fb' },
  '마음건강': { icon: '◡', color: '#7b5ab5', surface: '#f0ebf8' }, '교육': { icon: 'A', color: '#ad6d16', surface: '#fbf1e2' },
  '가족': { icon: '⌂', color: '#be5267', surface: '#fbecef' }, '문화': { icon: '◇', color: '#7152a4', surface: '#f1edf7' },
  '여행': { icon: '✈', color: '#287b93', surface: '#e7f4f7' }, '식음료': { icon: '●', color: '#a2632b', surface: '#f8eee5' },
}
const visual = computed(() => visuals[course.value?.category] || { icon: 'W', color: '#167a5b', surface: '#e8f6f1' })
const providerName = computed(() => course.value?.instructorName || `공급사 #${course.value?.instructorId || '-'}`)
const enrollmentCount = computed(() => Number(course.value?.enrollmentCount || 0).toLocaleString())
const price = computed(() => Number(course.value?.price || 0).toLocaleString())
const buttonLabel = computed(() => isInstructor.value ? '공급사 계정은 신청할 수 없습니다' : enrollmentStatus.value === 'ACTIVE' ? '이용 중 · 도입 현황 보기' : enrollmentStatus.value === 'PENDING' ? '도입 대기' : '복지 프로그램 도입 신청')
const buttonDisabled = computed(() => enrolling.value || isInstructor.value || enrollmentStatus.value === 'PENDING')
const helperText = computed(() => isInstructor.value ? '복지 서비스 공급사는 프로그램 도입 대상이 아닙니다.' : enrollmentStatus.value === 'ACTIVE' ? '현재 이용 중인 프로그램입니다.' : enrollmentStatus.value === 'PENDING' ? '신청이 접수되어 계약·결제 처리를 기다리고 있습니다.' : '신청 후 도입 현황에서 처리 상태를 확인할 수 있습니다.')

async function loadEnrollmentStatus() {
  if (!auth.user?.id || !course.value?.id || isInstructor.value) return
  try {
    const res = await enrollmentApi.getMyEnrollments()
    const items = Array.isArray(res.data?.data) ? res.data.data : Array.isArray(res.data) ? res.data : []
    const match = items.find(item => Number(item.courseId) === Number(course.value.id))
    enrollmentStatus.value = match?.status || 'NONE'
  } catch (error) {
    console.error('[CourseDetail] 도입 상태 조회 실패:', error)
  }
}

async function handlePrimaryAction() {
  if (enrollmentStatus.value === 'ACTIVE') return router.push('/enrollments')
  if (!course.value?.id || isInstructor.value || enrollmentStatus.value === 'PENDING') return
  enrolling.value = true
  enrollError.value = ''
  try {
    await enrollmentApi.enroll(course.value.id)
    enrollmentStatus.value = 'PENDING'
  } catch (error) {
    enrollError.value = error.response?.data?.message || '도입 신청에 실패했습니다.'
  } finally {
    enrolling.value = false
  }
}

onMounted(async () => { await courseStore.fetchCourse(route.params.id); await loadEnrollmentStatus() })
</script>

<style scoped>
.page-wrapper { min-height: 100vh; background: var(--color-bg-secondary); }.detail-layout { max-width: 1180px; margin: auto; padding: 34px 24px 80px; }.back-link { color: var(--color-text-muted); font-size: 12px; }.program-header { margin-top: 24px; padding: 48px; display: grid; grid-template-columns: 1.4fr .6fr; gap: 40px; border: 1px solid var(--color-border); border-radius: 24px; background: white; }.category,.section-label { color: var(--color-primary); font-size: 11px; font-weight: 800; letter-spacing: .08em; }.program-copy h1 { margin: 14px 0; font-size: 40px; letter-spacing: -1.5px; }.program-copy > p { max-width: 670px; color: var(--color-text-secondary); }.facts { margin-top: 32px; display: flex; gap: 45px; }.facts div { display: flex; flex-direction: column; }.facts small { color: var(--color-text-muted); font-size: 10px; }.facts strong { margin-top: 3px; font-size: 13px; }.program-symbol { min-height: 230px; display: flex; flex-direction: column; justify-content: center; align-items: center; border-radius: 20px; }.program-symbol span { font-size: 72px; font-weight: 800; }.program-symbol small { margin-top: 18px; font-size: 9px; font-weight: 800; letter-spacing: .12em; }.detail-grid { margin-top: 20px; display: grid; grid-template-columns: 1fr 340px; gap: 20px; }.description-card,.apply-card { padding: 32px; border: 1px solid var(--color-border); border-radius: 20px; background: white; }.description-card h2 { margin: 8px 0 16px; }.description-card > p { color: var(--color-text-secondary); white-space: pre-line; }.feature-grid { margin-top: 36px; display: grid; grid-template-columns: repeat(3,1fr); gap: 10px; }.feature-grid div { padding: 17px; border-radius: 12px; background: var(--color-bg-secondary); }.feature-grid span,.feature-grid small,.apply-card > span,.apply-card > small { display: block; color: var(--color-text-muted); font-size: 10px; }.feature-grid b { display: block; margin: 9px 0 5px; font-size: 12px; }.apply-card { position: sticky; top: 90px; height: fit-content; }.apply-card > strong { display: block; margin: 7px 0; font-size: 30px; }.apply-card .btn { width: 100%; justify-content: center; margin: 24px 0 12px; }.apply-card .btn:disabled { opacity: .55; cursor: not-allowed; }.helper { padding: 12px; border-radius: 9px; color: var(--color-text-secondary); background: var(--color-bg-secondary); font-size: 11px; }.apply-card ul { margin-top: 18px; list-style: none; color: var(--color-text-secondary); font-size: 11px; line-height: 2; }.error-msg { color: var(--color-danger); font-size: 11px; }.loading-center { min-height: 70vh; display: grid; place-items: center; color: var(--color-text-muted); }
@media (max-width: 850px) { .program-header,.detail-grid { grid-template-columns: 1fr; }.program-header { padding: 30px; }.facts { flex-wrap: wrap; gap: 20px; }.feature-grid { grid-template-columns: 1fr; }.apply-card { position: static; } }
</style>
