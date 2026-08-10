<template>
  <header class="app-header">
    <div class="header-inner">
      <router-link to="/" class="logo" aria-label="Welfit 홈">
        <span class="logo-mark">W</span>
        <span>Welfit</span>
      </router-link>

      <nav v-if="auth.isAuthenticated" class="nav-links" aria-label="주요 메뉴">
        <router-link to="/courses" class="nav-link">복지 프로그램</router-link>
        <router-link v-if="!isInstructor" to="/enrollments" class="nav-link">도입 현황</router-link>
        <router-link v-if="!isInstructor" to="/mypage#recommendations" class="nav-link">AI 맞춤 추천</router-link>
        <router-link v-if="isInstructor" to="/courses/new" class="nav-link">프로그램 등록</router-link>
      </nav>

      <div class="header-actions">
        <template v-if="auth.isAuthenticated">
          <router-link to="/mypage" class="account-chip">
            <span class="user-avatar">{{ auth.user?.name?.charAt(0) || '?' }}</span>
            <span class="account-copy">
              <strong>{{ auth.user?.name || '사용자' }}</strong>
              <small>{{ isInstructor ? '복지 서비스 공급사' : '기업 HR 담당자' }}</small>
            </span>
          </router-link>
          <button class="btn btn-ghost btn-sm" @click="handleLogout">로그아웃</button>
        </template>
        <template v-else>
          <router-link to="/login" class="btn btn-ghost btn-sm">로그인</router-link>
          <router-link to="/login" class="btn btn-primary btn-sm">기업 복지 시작하기</router-link>
        </template>
      </div>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue'
import { useAuthStore } from '@/store/auth.js'

const auth = useAuthStore()
const isInstructor = computed(() => auth.user?.role === 'INSTRUCTOR')

function handleLogout() {
  auth.logout()
}
</script>

<style scoped>
.app-header { position: sticky; top: 0; z-index: 100; background: rgba(255,255,255,.94); backdrop-filter: blur(16px); border-bottom: 1px solid var(--color-border); }
.header-inner { max-width: 1240px; min-height: 68px; margin: 0 auto; padding: 10px 24px; display: flex; align-items: center; gap: 30px; }
.logo { display: flex; align-items: center; gap: 10px; font-size: 20px; font-weight: 800; letter-spacing: -.6px; }
.logo-mark { width: 34px; height: 34px; display: grid; place-items: center; color: white; background: var(--color-primary); border-radius: 10px 10px 10px 3px; }
.nav-links { display: flex; align-items: center; gap: 4px; flex: 1; }
.nav-link { padding: 8px 12px; border-radius: 8px; font-size: 14px; font-weight: 600; color: var(--color-text-secondary); }
.nav-link:hover, .nav-link.router-link-active { color: var(--color-primary); background: var(--color-primary-light); }
.header-actions, .account-chip { display: flex; align-items: center; gap: 10px; }
.header-actions { margin-left: auto; }
.user-avatar { width: 34px; height: 34px; display: grid; place-items: center; border-radius: 10px; color: var(--color-primary); background: var(--color-primary-light); font-weight: 700; }
.account-copy { display: flex; flex-direction: column; line-height: 1.25; }
.account-copy strong { font-size: 12px; }
.account-copy small { font-size: 10px; color: var(--color-text-muted); }
.btn-sm { padding: 7px 14px; font-size: 12px; }
@media (max-width: 840px) { .header-inner { flex-wrap: wrap; gap: 8px; } .nav-links { order: 3; width: 100%; overflow-x: auto; } .account-copy { display: none; } }
@media (max-width: 480px) { .header-inner { padding-inline: 18px; } .header-actions .btn-primary { display: none; } }
</style>
