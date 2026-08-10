<template>
  <div class="page-wrapper">
    <AppHeader />
    <main class="dashboard">
      <div class="page-head"><div><span>BENEFIT OPERATIONS</span><h1>우리 회사 도입 현황</h1><p>신청한 복지 프로그램의 계약 및 이용 상태를 확인하세요.</p></div><router-link to="/courses" class="btn btn-primary">프로그램 추가</router-link></div>

      <section class="summary">
        <div><small>전체 프로그램</small><strong>{{ enrollments.length }}</strong></div>
        <div><small>이용 중</small><strong class="active-color">{{ activeCount }}</strong></div>
        <div><small>도입 대기</small><strong class="pending-color">{{ pendingCount }}</strong></div>
      </section>

      <section class="status-card">
        <div class="table-head"><b>도입 프로그램</b><span>최신 신청 내역 기준</span></div>
        <div v-if="loading" class="empty">불러오는 중...</div>
        <div v-else-if="enrollments.length" class="program-list">
          <article v-for="item in enrollments" :key="item.id">
            <span class="program-icon">{{ categoryIcon[item.course?.category] || 'W' }}</span>
            <div class="program-name"><small>{{ item.course?.category || '복지' }}</small><b>{{ item.course?.title || `프로그램 #${item.courseId}` }}</b><span>{{ item.course?.instructorName || 'Welfit 공급 파트너' }}</span></div>
            <div class="price"><small>계약 가격</small><b>₩{{ Number(item.course?.price || 0).toLocaleString() }}</b></div>
            <span class="status" :class="item.status === 'ACTIVE' ? 'active' : 'pending'">{{ item.status === 'ACTIVE' ? '이용 중' : '도입 대기' }}</span>
            <router-link :to="`/courses/${item.courseId}`" class="detail-link">상세 보기 →</router-link>
          </article>
        </div>
        <div v-else class="empty"><b>아직 도입 신청한 프로그램이 없습니다.</b><p>우리 회사에 필요한 복지 프로그램을 찾아보세요.</p><router-link to="/courses" class="btn btn-primary">복지 프로그램 둘러보기</router-link></div>
      </section>
    </main>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '@/components/AppHeader.vue'
import { enrollmentApi } from '@/api/enrollment.js'
import { useAuthStore } from '@/store/auth.js'

const router = useRouter(), auth = useAuthStore(), enrollments = ref([]), loading = ref(true)
const activeCount = computed(() => enrollments.value.filter(item => item.status === 'ACTIVE').length)
const pendingCount = computed(() => enrollments.value.filter(item => item.status !== 'ACTIVE').length)
const categoryIcon = { '건강': '✚', '운동': '↗', '마음건강': '◡', '교육': 'A', '가족': '⌂', '문화': '◇', '여행': '✈', '식음료': '●' }

onMounted(async () => {
  if (auth.user?.role === 'INSTRUCTOR') return router.replace('/mypage')
  try {
    const res = await enrollmentApi.getMyEnrollments()
    enrollments.value = Array.isArray(res.data?.data) ? res.data.data : Array.isArray(res.data) ? res.data : []
  } catch (error) {
    console.error('[EnrollmentView] 도입 현황 조회 실패:', error)
  } finally { loading.value = false }
})
</script>

<style scoped>
.page-wrapper { min-height: 100vh; background: var(--color-bg-secondary); }.dashboard { max-width: 1120px; margin: auto; padding: 50px 24px 80px; }.page-head { display: flex; justify-content: space-between; align-items: end; }.page-head span { color: var(--color-primary); font-size: 10px; font-weight: 800; letter-spacing: .1em; }.page-head h1 { margin: 8px 0; font-size: 32px; }.page-head p { color: var(--color-text-secondary); font-size: 13px; }.summary { margin: 30px 0 18px; display: grid; grid-template-columns: repeat(3,1fr); gap: 12px; }.summary div { padding: 22px; border: 1px solid var(--color-border); border-radius: 15px; background: white; }.summary small,.summary strong { display: block; }.summary small { color: var(--color-text-muted); font-size: 11px; }.summary strong { margin-top: 7px; font-size: 28px; }.active-color { color: var(--color-success); }.pending-color { color: var(--color-warning); }.status-card { overflow: hidden; border: 1px solid var(--color-border); border-radius: 18px; background: white; }.table-head { padding: 20px 24px; display: flex; justify-content: space-between; border-bottom: 1px solid var(--color-border); }.table-head span { color: var(--color-text-muted); font-size: 10px; }.program-list article { padding: 18px 24px; display: grid; grid-template-columns: 48px 1fr 120px 90px 80px; align-items: center; gap: 15px; border-bottom: 1px solid var(--color-border); }.program-list article:last-child { border: 0; }.program-icon { width: 42px; height: 42px; display: grid; place-items: center; border-radius: 12px; color: var(--color-primary); background: var(--color-primary-light); font-weight: 800; }.program-name { display: flex; flex-direction: column; }.program-name small,.program-name span,.price small { color: var(--color-text-muted); font-size: 10px; }.program-name b { font-size: 14px; }.price { display: flex; flex-direction: column; }.price b { font-size: 12px; }.status { justify-self: start; padding: 5px 9px; border-radius: 999px; font-size: 10px; font-weight: 700; }.status.active { color: var(--color-success); background: var(--color-success-light); }.status.pending { color: var(--color-warning); background: var(--color-warning-light); }.detail-link { color: var(--color-primary); font-size: 11px; font-weight: 700; }.empty { padding: 70px 24px; text-align: center; color: var(--color-text-muted); }.empty p { margin: 6px 0 18px; font-size: 12px; }
@media (max-width: 720px) { .page-head { align-items: flex-start; flex-direction: column; gap: 18px; }.summary { grid-template-columns: 1fr; }.program-list article { grid-template-columns: 45px 1fr; }.price,.status,.detail-link { grid-column: 2; }.status { justify-self: start; } }
</style>
