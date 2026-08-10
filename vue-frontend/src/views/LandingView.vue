<template>
  <div class="landing">
    <AppHeader />

    <main>
      <section class="hero">
        <div class="hero-inner">
          <div class="hero-copy fade-in-up">
            <span class="eyebrow"><i></i> 기업 복지를 위한 하나의 워크스페이스</span>
            <h1>우리 회사에 맞는 복지를 <em>더 쉽게</em></h1>
            <p>다양한 기업 복지 프로그램을 한 곳에서 비교하고,<br />도입부터 관리까지 간편하게 진행하세요.</p>
            <div class="hero-actions">
              <router-link to="/courses" class="btn btn-primary hero-btn">복지 프로그램 둘러보기</router-link>
              <router-link to="/login" class="btn btn-ghost hero-btn">기업 복지 시작하기</router-link>
            </div>
            <div class="trust-row">
              <span>✓ 검증된 복지 공급사</span><span>✓ 통합 도입 관리</span><span>✓ 맞춤 추천</span>
            </div>
          </div>

          <div class="dashboard-preview fade-in" aria-label="Welfit 대시보드 미리보기">
            <div class="preview-top"><span class="mini-logo">W</span><span>기업 복지 현황</span><small>2026.08</small></div>
            <div class="metric-row">
              <div><small>이용 중</small><strong>6</strong><span>프로그램</span></div>
              <div><small>도입 대기</small><strong>2</strong><span>프로그램</span></div>
              <div><small>임직원 만족도</small><strong>92%</strong><span>전월 +4%</span></div>
            </div>
            <div class="preview-content">
              <div class="chart-card">
                <div class="card-heading"><b>카테고리별 이용률</b><small>최근 6개월</small></div>
                <div v-for="bar in bars" :key="bar.name" class="bar-row">
                  <span>{{ bar.name }}</span><i><b :style="{ width: bar.value + '%' }"></b></i><strong>{{ bar.value }}%</strong>
                </div>
              </div>
              <div class="recommend-card">
                <span>AI 추천</span><b>임직원 마음건강 상담</b><small>기업 특성 기준 적합도</small><strong>91%</strong>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="proof">
        <div><strong>120+</strong><span>검증된 복지 프로그램</span></div>
        <div><strong>48</strong><span>전문 공급 파트너</span></div>
        <div><strong>320+</strong><span>도입 기업</span></div>
        <div><strong>4.8/5</strong><span>HR 담당자 만족도</span></div>
      </section>

      <section class="values">
        <div class="section-copy">
          <span class="eyebrow">WELFIT WORKFLOW</span>
          <h2>흩어진 기업 복지를<br />하나의 흐름으로</h2>
          <p>탐색과 비교, 도입 신청, 운영 현황 확인까지 HR 담당자의 반복 업무를 단순하게 만듭니다.</p>
        </div>
        <div class="value-grid">
          <article v-for="(item, index) in values" :key="item.title">
            <span class="step">0{{ index + 1 }}</span>
            <div class="value-icon">{{ item.icon }}</div>
            <h3>{{ item.title }}</h3>
            <p>{{ item.description }}</p>
          </article>
        </div>
      </section>

      <section class="cta">
        <div><span>더 나은 복지 운영의 시작</span><h2>구성원이 체감하는 복지를 설계하세요.</h2></div>
        <router-link to="/login" class="btn cta-btn">Welfit 시작하기 →</router-link>
      </section>
    </main>

    <footer><router-link to="/" class="footer-brand"><span>W</span> Welfit</router-link><p>기업과 구성원을 연결하는 복지 플랫폼</p><small>© 2026 Welfit. All rights reserved.</small></footer>
  </div>
</template>

<script setup>
import AppHeader from '@/components/AppHeader.vue'

const bars = [{ name: '건강', value: 86 }, { name: '운동', value: 72 }, { name: '마음건강', value: 64 }, { name: '문화', value: 51 }]
const values = [
  { icon: '⌕', title: '복지 서비스 통합 탐색', description: '분산된 공급사의 프로그램을 카테고리와 조건별로 한 번에 비교합니다.' },
  { icon: '↗', title: '간편한 기업 도입', description: '복잡한 문의 과정을 줄이고 필요한 프로그램을 바로 신청합니다.' },
  { icon: '▦', title: '도입 현황 통합 관리', description: '대기와 이용 중인 프로그램을 하나의 대시보드에서 관리합니다.' },
  { icon: '✦', title: 'AI 맞춤 복지 추천', description: '기업 특성과 기존 도입 이력을 분석해 다음 프로그램을 추천합니다.' },
]
</script>

<style scoped>
.landing { width: 100%; max-width: 100vw; overflow: hidden; background: #fff; }.landing * { min-width: 0; }
.hero { padding: 90px 24px 72px; background: radial-gradient(circle at 80% 10%, #dff4eb 0, transparent 35%), linear-gradient(180deg, #f8fbfa 0%, #fff 100%); }
.hero-inner { max-width: 1240px; margin: 0 auto; display: grid; grid-template-columns: .9fr 1.1fr; align-items: center; gap: 70px; }
.eyebrow { display: inline-flex; align-items: center; gap: 8px; color: var(--color-primary); font-size: 12px; font-weight: 800; letter-spacing: .06em; }
.eyebrow i { width: 7px; height: 7px; border-radius: 50%; background: #39b98b; box-shadow: 0 0 0 5px #dff4eb; }
.hero h1 { margin: 22px 0; font-size: clamp(44px, 5vw, 68px); line-height: 1.14; letter-spacing: -3px; }
.hero h1 em { display: block; color: var(--color-primary); font-style: normal; }
.hero-copy > p { color: var(--color-text-secondary); font-size: 17px; line-height: 1.8; }
.hero-actions { display: flex; gap: 10px; margin: 32px 0 24px; }
.hero-btn { padding: 13px 22px; }
.trust-row { display: flex; flex-wrap: wrap; gap: 16px; color: var(--color-text-muted); font-size: 11px; }
.dashboard-preview { padding: 20px; border: 1px solid #dce9e4; border-radius: 24px; background: rgba(255,255,255,.9); box-shadow: 0 30px 70px rgba(21,89,66,.14); transform: rotate(1deg); }
.preview-top { display: flex; align-items: center; gap: 8px; padding-bottom: 14px; border-bottom: 1px solid var(--color-border); font-size: 12px; font-weight: 700; }.preview-top small { margin-left: auto; color: var(--color-text-muted); }.mini-logo { width: 24px; height: 24px; display: grid; place-items: center; border-radius: 7px; color: white; background: var(--color-primary); }
.metric-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 16px 0; }.metric-row div { padding: 14px; border-radius: 12px; background: var(--color-bg-secondary); }.metric-row small,.metric-row span { display: block; color: var(--color-text-muted); font-size: 9px; }.metric-row strong { display: inline-block; margin: 6px 5px 0 0; font-size: 23px; }
.preview-content { display: grid; grid-template-columns: 1.5fr .8fr; gap: 12px; }.chart-card,.recommend-card { padding: 16px; border: 1px solid var(--color-border); border-radius: 14px; }.card-heading { display: flex; justify-content: space-between; margin-bottom: 12px; font-size: 11px; }.card-heading small { color: var(--color-text-muted); }.bar-row { display: grid; grid-template-columns: 52px 1fr 28px; align-items: center; gap: 8px; margin: 9px 0; font-size: 9px; }.bar-row i { height: 6px; overflow: hidden; border-radius: 9px; background: #edf2f0; }.bar-row i b { display: block; height: 100%; border-radius: inherit; background: var(--color-primary); }.recommend-card { display: flex; flex-direction: column; background: #123e32; color: white; }.recommend-card span { color: #72d7b4; font-size: 9px; }.recommend-card b { margin: 16px 0 6px; font-size: 13px; }.recommend-card small { color: #a9c8bd; font-size: 9px; }.recommend-card strong { margin-top: auto; font-size: 28px; }
.proof { max-width: 1240px; margin: 0 auto; padding: 36px 24px; display: grid; grid-template-columns: repeat(4,1fr); border-top: 1px solid var(--color-border); border-bottom: 1px solid var(--color-border); }.proof div { text-align: center; border-right: 1px solid var(--color-border); }.proof div:last-child { border: 0; }.proof strong,.proof span { display: block; }.proof strong { font-size: 25px; }.proof span { color: var(--color-text-muted); font-size: 11px; }
.values { max-width: 1240px; margin: 0 auto; padding: 100px 24px; display: grid; grid-template-columns: 300px 1fr; gap: 80px; }.section-copy h2 { margin: 15px 0; font-size: 36px; line-height: 1.25; letter-spacing: -1.5px; }.section-copy p,.value-grid p { color: var(--color-text-secondary); font-size: 13px; }.value-grid { display: grid; grid-template-columns: repeat(2,1fr); gap: 14px; }.value-grid article { position: relative; padding: 24px; border: 1px solid var(--color-border); border-radius: 16px; }.step { position: absolute; top: 18px; right: 18px; color: #b9c6c1; font-size: 10px; font-weight: 700; }.value-icon { width: 40px; height: 40px; display: grid; place-items: center; margin-bottom: 22px; border-radius: 11px; color: var(--color-primary); background: var(--color-primary-light); font-size: 18px; }.value-grid h3 { margin-bottom: 8px; font-size: 16px; }
.cta { max-width: 1192px; margin: 0 auto 80px; padding: 46px 52px; display: flex; justify-content: space-between; align-items: center; border-radius: 24px; background: #123e32; color: white; }.cta span { color: #7bd9b8; font-size: 11px; font-weight: 700; }.cta h2 { margin-top: 8px; font-size: 27px; }.cta-btn { color: #123e32; background: white; }
footer { padding: 36px 24px; display: flex; align-items: center; gap: 20px; border-top: 1px solid var(--color-border); color: var(--color-text-muted); font-size: 11px; }footer p { flex: 1; }.footer-brand { display: flex; align-items: center; gap: 7px; color: var(--color-text-primary); font-size: 16px; font-weight: 800; }.footer-brand span { width: 25px; height: 25px; display: grid; place-items: center; border-radius: 7px; color: white; background: var(--color-primary); }
@media (max-width: 900px) { .hero-inner,.values { grid-template-columns: 1fr; gap: 45px; }.hero { padding-top: 60px; }.proof { grid-template-columns: repeat(2,1fr); gap: 24px; }.proof div { border: 0; }.cta { margin-inline: 20px; } }
@media (max-width: 600px) { .hero { padding-inline: 18px; }.hero h1 { font-size: 38px; letter-spacing: -2px; overflow-wrap: anywhere; }.hero-actions,.cta,footer { align-items: stretch; flex-direction: column; }.preview-content,.metric-row,.value-grid { grid-template-columns: minmax(0,1fr); }.dashboard-preview { width: 100%; max-width: calc(100vw - 36px); padding: 14px; transform: none; }.proof { width: 100%; grid-template-columns: repeat(2,minmax(0,1fr)); }.values { padding-block: 70px; }.cta { padding: 34px 28px; } }
</style>
