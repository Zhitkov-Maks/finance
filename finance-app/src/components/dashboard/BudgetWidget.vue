<template>
  <div
    v-if="summary?.total_budget"
    class="budget-widget card hoverable-card"
    role="button"
    tabindex="0"
    @click="$emit('click')"
    @keydown.enter="$emit('click')"
  >
    <div class="budget-header">
      <h3 class="card-title"><i class="fas fa-wallet"></i> Бюджет месяца</h3>
      <i class="fas fa-chevron-right budget-arrow"></i>
    </div>

    <div class="budget-amounts">
      <span class="budget-spent" :class="isExceeded ? 'text-danger' : ''">
        {{ formatCurrency(summary.total_budget.spent) }}
      </span>
      <span class="budget-sep">из</span>
      <span class="budget-limit">{{ formatCurrency(summary.total_budget.amount) }}</span>
    </div>

    <div class="budget-progress">
      <div class="progress-bar">
        <div
          class="progress-fill"
          :class="progressClass"
          :style="{ width: Math.min(summary.total_budget.percent, 100) + '%' }"
        ></div>
      </div>
      <div class="budget-info">
        <span class="budget-percent">{{ summary.total_budget.percent }}%</span>
        <span :class="summary.total_budget.remaining >= 0 ? 'text-success' : 'text-danger'">
          {{ summary.total_budget.remaining >= 0 ? 'Осталось' : 'Перерасход' }}:
          {{ formatCurrency(Math.abs(summary.total_budget.remaining)) }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  summary: { type: Object, required: true }
})

defineEmits(['click'])

const formatCurrency = (val) => new Intl.NumberFormat('ru-RU', {
  style: 'currency',
  currency: 'RUB',
  maximumFractionDigits: 0
}).format(val || 0)

const isExceeded = computed(() => props.summary.total_budget?.is_exceeded)

const progressClass = computed(() => {
  const p = props.summary.total_budget?.percent || 0
  if (p >= 100) return 'progress-danger'
  if (p >= 80) return 'progress-warning'
  return 'progress-success'
})
</script>

<style scoped>
.budget-widget {
  cursor: pointer;
  margin-bottom: 1.5rem;
  user-select: none;
  -webkit-tap-highlight-color: transparent;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

/* Эффект нажатия для мобильных */
.budget-widget:active {
  transform: scale(0.98);
  box-shadow: var(--shadow-sm);
}

.budget-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.budget-header .card-title {
  font-size: 1.1rem;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.budget-arrow {
  color: var(--gray-color);
  font-size: 0.875rem;
  transition: transform 0.2s ease;
}

.budget-widget:hover .budget-arrow {
  transform: translateX(3px);
  color: var(--primary-color);
}

.budget-amounts {
  display: flex;
  align-items: baseline;
  gap: 0.5rem;
  margin-bottom: 1rem;
  flex-wrap: wrap;
}

.budget-spent {
  font-size: 1.75rem;
  font-weight: 700;
  color: var(--dark-color);
  line-height: 1.2;
}

.budget-sep {
  color: var(--gray-color);
  font-size: 0.875rem;
}

.budget-limit {
  color: var(--gray-color);
  font-size: 1rem;
}

.progress-bar {
  height: 8px;
  background: var(--light-color);
  border-radius: 99px;
  overflow: hidden;
  margin-bottom: 0.5rem;
}

.progress-fill {
  height: 100%;
  border-radius: 99px;
  transition: width 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.progress-success { background: #10b981; }
.progress-warning { background: #f59e0b; }
.progress-danger { background: #ef4444; }

.budget-info {
  display: flex;
  justify-content: space-between;
  font-size: 0.8rem;
  color: var(--gray-color);
  font-weight: 500;
  gap: 0.5rem;
}

.budget-percent {
  font-weight: 700;
  color: var(--dark-color);
}

.text-success { color: var(--secondary-color); }
.text-danger { color: var(--danger-color); }

/* Адаптив для маленьких экранов */
@media (max-width: 480px) {
  .budget-widget { padding: 1rem; }
  .budget-spent { font-size: 1.5rem; }
  .budget-limit { font-size: 0.85rem; }
  .budget-info { font-size: 0.75rem; }
}
</style>