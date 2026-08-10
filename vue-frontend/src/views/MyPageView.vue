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

        <section class="ai-chat">
          <div ref="chatBody" class="chat-body">
            <div v-for="(item, index) in messages" :key="index" :class="['chat-row', item.role]">
              <div class="chat-avatar">{{ item.role === 'assistant' ? '✦' : (auth.user?.name?.charAt(0) || '나') }}</div>
              <div class="chat-bubble">{{ item.content }}</div>
            </div>
            <div v-if="recommendLoading" class="chat-row assistant"><div class="chat-avatar">✦</div><div class="chat-bubble typing">상품을 비교하고 있어요<span>...</span></div></div>
          </div>
          <form class="chat-input" @submit.prevent="sendMessage">
            <textarea v-model.trim="chatInput" rows="2" placeholder="예: 서울의 IT 회사이고 직원은 150명입니다. 최근 스트레스가 높아져 적합한 복지를 추천해 주세요." @keydown.enter.exact.prevent="sendMessage"></textarea>
            <button class="btn btn-primary" :disabled="recommendLoading || !chatInput">전송</button>
          </form>
        </section>

        <p v-if="recommendError" class="recommend-message error">{{ recommendError }}</p>
        <div v-if="recommendations.length" class="recommend-grid"><CourseCard v-for="course in recommendations" :key="course.id" :course="course" /></div>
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
import { computed, nextTick, onMounted, ref } from 'vue'
import AppHeader from '@/components/AppHeader.vue'
import CourseCard from '@/components/CourseCard.vue'
import { useAuthStore } from '@/store/auth.js'
import { useCourseStore } from '@/store/course.js'
import { enrollmentApi } from '@/api/enrollment.js'
import { courseApi } from '@/api/course.js'

const auth = useAuthStore(), courseStore = useCourseStore()
const isInstructor = computed(() => auth.user?.role === 'INSTRUCTOR')
const recommendations = ref([]), recommendLoading = ref(false), recommendError = ref('')
const myCourses = ref([]), instructorLoading = ref(false), instructorError = ref('')
const chatInput = ref(''), chatBody = ref(null)
const messages = ref([{ role: 'assistant', content: '안녕하세요. 회사의 업종, 임직원 수, 구성원 특징, 고민과 예산을 편하게 알려주세요. 등록된 복지 공급업체의 실제 상품 중에서 적합한 프로그램을 찾아드릴게요.' }])
const totalEnrollmentCount = computed(() => myCourses.value.reduce((sum, course) => sum + Number(course.enrollmentCount || 0), 0))
const activeCourseCount = computed(() => myCourses.value.filter(course => course.status === 'ACTIVE').length)

async function sendMessage() {
  const text = chatInput.value
  if (!auth.user?.id || !text || recommendLoading.value) return
  const history = messages.value.slice(1).map(({ role, content }) => ({ role, content }))
  messages.value.push({ role: 'user', content: text })
  chatInput.value = ''
  recommendLoading.value = true
  recommendError.value = ''
  await scrollChat()
  try {
    const { data } = await enrollmentApi.chatRecommendations(auth.user.id, { message: text, history })
    messages.value.push({ role: 'assistant', content: data.reply })
    recommendations.value = (data.recommendedCourses || []).map(courseStore.normalizeCourse)
  } catch (error) {
    console.error('[MyPage] AI 채팅 실패:', error)
    recommendError.value = 'AI 추천 답변을 받지 못했습니다. 잠시 후 다시 시도해 주세요.'
  } finally {
    recommendLoading.value = false
    await scrollChat()
  }
}

async function scrollChat() {
  await nextTick()
  if (chatBody.value) chatBody.value.scrollTop = chatBody.value.scrollHeight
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

onMounted(async () => {
  if (isInstructor.value) return loadSupplierCourses()
})
</script>

<style scoped>
.page-wrapper { min-height: 100vh; background: var(--color-bg-secondary); }.workspace { max-width: 1120px; margin: auto; padding: 36px 24px 80px; }.profile-bar { padding: 20px 24px; display: flex; align-items: center; gap: 15px; border: 1px solid var(--color-border); border-radius: 16px; background: white; }.avatar { width: 48px; height: 48px; display: grid; place-items: center; border-radius: 13px; color: white; background: var(--color-primary); font-weight: 800; }.profile-bar div:nth-child(2) { flex: 1; }.profile-bar span,.supplier-head span,.recommend-head span { color: var(--color-primary); font-size: 9px; font-weight: 800; letter-spacing: .12em; }.profile-bar h1 { font-size: 17px; }.profile-bar p { color: var(--color-text-muted); font-size: 10px; }.profile-bar > strong { padding: 6px 10px; border-radius: 999px; color: var(--color-primary); background: var(--color-primary-light); font-size: 10px; }.recommend-head,.supplier-head { margin: 54px 0 22px; display: flex; justify-content: space-between; align-items: end; }.recommend-head h2,.supplier-head h2 { margin: 7px 0; font-size: 29px; }.recommend-head p,.supplier-head p { color: var(--color-text-secondary); font-size: 12px; }.ai-mark { width: 55px; height: 55px; display: grid; place-items: center; border-radius: 17px; color: white; background: #173f34; font-size: 24px; }.profile-form { padding: 18px; display: grid; grid-template-columns: repeat(4,1fr) auto; align-items: end; gap: 10px; border: 1px solid var(--color-border); border-radius: 15px; background: white; }.profile-form label { color: var(--color-text-secondary); font-size: 10px; font-weight: 700; }.profile-form input,.profile-form select { width: 100%; margin-top: 6px; padding: 10px; border: 1px solid var(--color-border); border-radius: 8px; background: white; font: inherit; color: var(--color-text-primary); }.profile-form .btn { white-space: nowrap; }.recommend-message { margin: 18px 0 10px; color: var(--color-text-secondary); font-size: 11px; }.recommend-grid,.loading-grid { display: grid; grid-template-columns: repeat(3,1fr); gap: 14px; }.loading-grid div { height: 330px; border-radius: 18px; background: linear-gradient(90deg,#edf2f0,#fff,#edf2f0); background-size: 200%; animation: shimmer 1.4s infinite; }.metrics { display: grid; grid-template-columns: repeat(3,1fr); gap: 12px; }.metrics div { padding: 22px; border: 1px solid var(--color-border); border-radius: 14px; background: white; }.metrics small,.metrics strong { display: block; }.metrics small { color: var(--color-text-muted); font-size: 10px; }.metrics strong { margin-top: 5px; font-size: 27px; }.supplier-list { margin-top: 16px; display: grid; gap: 10px; }.supplier-list article { padding: 22px; display: grid; grid-template-columns: 1fr 80px 130px 80px; align-items: center; gap: 16px; border: 1px solid var(--color-border); border-radius: 14px; background: white; }.supplier-list small { color: var(--color-primary); font-size: 9px; font-weight: 700; }.supplier-list h3 { margin: 3px 0; font-size: 15px; }.supplier-list p { color: var(--color-text-muted); font-size: 10px; }.supplier-list > article > span { padding: 5px 8px; border-radius: 999px; color: var(--color-success); background: var(--color-success-light); font-size: 10px; }.supplier-list > article > strong,.supplier-list a { font-size: 11px; }.supplier-list a { color: var(--color-primary); font-weight: 700; }.empty { margin-top: 16px; padding: 60px 20px; text-align: center; border: 1px dashed var(--color-border-hover); border-radius: 15px; color: var(--color-text-muted); }.empty p { margin-top: 6px; font-size: 11px; }
.ai-chat { overflow: hidden; border: 1px solid var(--color-border); border-radius: 18px; background: white; box-shadow: 0 12px 35px rgba(23,63,52,.06); }
.chat-body { height: 360px; overflow-y: auto; padding: 24px; display: flex; flex-direction: column; gap: 16px; }
.chat-row { display: flex; align-items: flex-end; gap: 9px; }
.chat-row.user { flex-direction: row-reverse; }
.chat-avatar { width: 30px; height: 30px; flex: 0 0 30px; display: grid; place-items: center; border-radius: 10px; color: white; background: #173f34; font-size: 12px; font-weight: 800; }
.chat-row.user .chat-avatar { background: var(--color-primary); }
.chat-bubble { max-width: 72%; padding: 12px 15px; border-radius: 15px 15px 15px 4px; color: var(--color-text-primary); background: var(--color-bg-secondary); font-size: 13px; line-height: 1.65; white-space: pre-wrap; }
.chat-row.user .chat-bubble { border-radius: 15px 15px 4px 15px; color: white; background: var(--color-primary); }
.typing { color: var(--color-text-secondary); }
.chat-input { padding: 14px; display: flex; align-items: end; gap: 10px; border-top: 1px solid var(--color-border); background: #fbfdfc; }
.chat-input textarea { flex: 1; min-height: 48px; max-height: 120px; resize: vertical; padding: 12px 14px; border: 1px solid var(--color-border); border-radius: 11px; outline: none; font: inherit; color: var(--color-text-primary); background: white; }
.chat-input textarea:focus { border-color: var(--color-primary); }
.chat-input .btn { height: 48px; min-width: 72px; }
.recommend-grid { margin-top: 18px; }
.recommend-message.error { color: #b42318; }
@keyframes shimmer { to { background-position: -200% 0; } }
@media (max-width: 900px) { .profile-form { grid-template-columns: repeat(2,1fr); }.recommend-grid,.loading-grid { grid-template-columns: repeat(2,1fr); }.supplier-list article { grid-template-columns: 1fr 100px; } }
@media (max-width: 600px) { .profile-bar,.recommend-head,.supplier-head { align-items: flex-start; }.profile-bar > strong { display: none; }.profile-form,.recommend-grid,.loading-grid,.metrics { grid-template-columns: 1fr; }.recommend-head,.supplier-head { flex-direction: column; gap: 16px; }.supplier-list article { grid-template-columns: 1fr; }.chat-body { height: 420px; padding: 16px; }.chat-bubble { max-width: 86%; }.chat-input { align-items: stretch; }.chat-input .btn { height: auto; } }
</style>
