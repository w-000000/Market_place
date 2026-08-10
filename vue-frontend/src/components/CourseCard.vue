<template>
  <router-link :to="`/courses/${course.id}`" class="program-card">
    <div class="program-visual" :style="{ '--accent': config.color, '--surface': config.surface }">
      <span class="program-icon" aria-hidden="true">{{ config.icon }}</span>
      <span v-if="course.score !== undefined" class="score">적합도 {{ scorePercent }}%</span>
    </div>
    <div class="program-body">
      <span class="category">{{ course.category }}</span>
      <h3>{{ course.title }}</h3>
      <p class="description">{{ course.description || '기업 구성원을 위한 복지 프로그램입니다.' }}</p>
      <div class="provider">{{ providerName }}</div>
      <div class="program-footer">
        <strong>₩{{ Number(course.price || 0).toLocaleString() }}</strong>
        <span>도입 기업 {{ Number(course.enrollmentCount || 0).toLocaleString() }}곳</span>
      </div>
    </div>
  </router-link>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({ course: { type: Object, required: true } })

const configs = {
  '건강': { icon: '✚', color: '#167a5b', surface: '#e8f6f1' },
  '운동': { icon: '↗', color: '#2368a2', surface: '#eaf3fb' },
  '마음건강': { icon: '◡', color: '#7b5ab5', surface: '#f0ebf8' },
  '교육': { icon: 'A', color: '#ad6d16', surface: '#fbf1e2' },
  '가족': { icon: '⌂', color: '#be5267', surface: '#fbecef' },
  '문화': { icon: '◇', color: '#7152a4', surface: '#f1edf7' },
  '여행': { icon: '✈', color: '#287b93', surface: '#e7f4f7' },
  '식음료': { icon: '●', color: '#a2632b', surface: '#f8eee5' },
}

const config = computed(() => configs[props.course.category] || { icon: 'W', color: '#50645d', surface: '#edf2f0' })
const providerName = computed(() => props.course.instructorName || `공급사 #${props.course.instructorId || '-'}`)
const scorePercent = computed(() => Math.round(Number(props.course.score || 0) * 100))
</script>

<style scoped>
.program-card { display: flex; flex-direction: column; min-height: 330px; background: white; border: 1px solid var(--color-border); border-radius: 18px; overflow: hidden; transition: var(--transition); }
.program-card:hover { transform: translateY(-4px); border-color: var(--color-border-hover); box-shadow: var(--shadow-md); }
.program-visual { height: 110px; padding: 18px; display: flex; align-items: flex-start; justify-content: space-between; background: var(--surface); color: var(--accent); }
.program-icon { width: 52px; height: 52px; display: grid; place-items: center; border-radius: 16px; background: rgba(255,255,255,.8); font-size: 25px; font-weight: 800; }
.score { padding: 5px 9px; border-radius: 999px; background: white; font-size: 11px; font-weight: 700; }
.program-body { padding: 18px; display: flex; flex: 1; flex-direction: column; gap: 8px; }
.category { color: var(--color-primary); font-size: 11px; font-weight: 700; }
h3 { min-height: 46px; font-size: 17px; line-height: 1.4; }
.description { display: -webkit-box; overflow: hidden; color: var(--color-text-secondary); font-size: 12px; line-height: 1.55; -webkit-box-orient: vertical; -webkit-line-clamp: 2; }
.provider { margin-top: auto; color: var(--color-text-muted); font-size: 12px; }
.program-footer { padding-top: 12px; display: flex; justify-content: space-between; align-items: end; border-top: 1px solid var(--color-border); }
.program-footer strong { font-size: 15px; }
.program-footer span { color: var(--color-text-muted); font-size: 11px; }
</style>
