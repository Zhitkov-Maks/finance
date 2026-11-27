<template>
  <div class="card comparison-card hoverable-card">
    <div class="card-header">
      <h3 class="card-title">📊 Сравнение</h3>
      <span class="comparison-period">{{ formatMonthYear(period) }}</span>
    </div>

    <div class="comparison-content">
      <!-- Доходы -->
      <div class="comparison-item">
        <div class="comparison-label">
          <i class="fas fa-arrow-up text-success"></i> Доходы
        </div>
        <div class="comparison-values">
          <span class="comparison-current">{{ formatCurrency(data.income) }}</span>
          <span class="comparison-change" :class="incomeClass">
            <i v-if="incomeChange !== 'Нет данных'" class="fas" :class="incomeChange.startsWith('+') ? 'fa-caret-up' : 'fa-caret-down'"></i>
            {{ incomeChange }}
          </span>
        </div>
      </div>

      <!-- Расходы -->
      <div class="comparison-item">
        <div class="comparison-label">
          <i class="fas fa-arrow-down text-danger"></i> Расходы
        </div>
        <div class="comparison-values">
          <span class="comparison-current">{{ formatCurrency(data.expense) }}</span>
          <span class="comparison-change" :class="expenseClass">
            <i v-if="expenseChange !== 'Нет данных'" class="fas" :class="expenseChange.startsWith('+') ? 'fa-caret-up' : 'fa-caret-down'"></i>
            {{ expenseChange }}
          </span>
        </div>
      </div>

      <!-- Остаток -->
      <div class="comparison-item highlight">
        <div class="comparison-label">
          <i class="fas fa-wallet"></i> Остаток
        </div>
        <div class="comparison-values">
          <span class="comparison-current">{{ formatCurrency(data.income - data.expense) }}</span>
          <span class="comparison-change" :class="savingsClass">
            <i v-if="savingsChange !== 'Нет данных'" class="fas" :class="savingsChange.startsWith('+') ? 'fa-caret-up' : 'fa-caret-down'"></i>
            {{ savingsChange }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  data: { type: Object, required: true }, // previousMonthData
  currentIncome: { type: Number, default: 0 },
  currentExpense: { type: Number, default: 0 },
  period: { type: Object, required: true } // { month: 1, year: 2023 }
})

const formatCurrency = (val) => new Intl.NumberFormat('ru-RU', {
  style: 'currency',
  currency: 'RUB',
  maximumFractionDigits: 0
}).format(val || 0)

const formatMonthYear = (p) => {
  const months = ['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']
  return `${months[p.month - 1]} ${p.year}`
}

const calcChange = (current, previous) => {
  if (previous === 0) return { text: 'Нет данных', diff: 0 }
  const diff = current - previous
  const percent = (diff / previous) * 100
  return {
    text: `${diff > 0 ? '+' : ''}${percent.toFixed(1)}%`,
    diff
  }
}

// --- Доходы (больше = хорошо) ---
const incomeChange = computed(() => calcChange(props.currentIncome, props.data.income).text)
const incomeClass = computed(() => {
  if (props.data.income === 0) return 'bg-neutral'
  return props.currentIncome >= props.data.income ? 'bg-success-light' : 'bg-danger-light'
})

// --- Расходы (меньше = хорошо) ---
const expenseChange = computed(() => calcChange(props.currentExpense, props.data.expense).text)
const expenseClass = computed(() => {
  if (props.data.expense === 0) return 'bg-neutral'
  return props.currentExpense <= props.data.expense ? 'bg-success-light' : 'bg-danger-light'
})

// --- Остаток ---
const savingsChange = computed(() => {
  const cur = props.currentIncome - props.currentExpense
  const prev = props.data.income - props.data.expense
  if (prev === 0) return 'Нет данных'
  const diff = cur - prev
  const percent = (diff / Math.abs(prev)) * 100
  return `${diff > 0 ? '+' : ''}${percent.toFixed(1)}%`
})

const savingsClass = computed(() => {
  const cur = props.currentIncome - props.currentExpense
  const prev = props.data.income - props.data.expense
  if (prev === 0) return 'bg-neutral'
  return cur >= prev ? 'bg-success-light' : 'bg-danger-light'
})
</script>

<style scoped>
.comparison-card {
  display: flex;
  flex-direction: column;
  height: 100%;
  user-select: none;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid var(--light-color);
  flex-wrap: wrap;
  gap: 0.5rem;
}

.card-title {
  font-size: 1.15rem;
  font-weight: 600;
  margin: 0;
}

.comparison-period {
  font-size: 0.85rem;
  color: var(--gray-color);
  font-weight: 500;
  background: var(--light-color);
  padding: 0.2rem 0.6rem;
  border-radius: 6px;
}

.comparison-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-evenly;
  gap: 0.75rem;
}

.comparison-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.85rem 1rem;
  border-radius: 10px;
  background: var(--light-color);
  flex-wrap: wrap;
  gap: 0.5rem;
  transition: transform 0.2s ease;
}

.comparison-item.highlight {
  border: 1px solid var(--primary-color);
  background: rgba(59, 130, 246, 0.05);
}

.comparison-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-weight: 600;
  color: var(--dark-color);
}

.comparison-values {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.comparison-current {
  font-weight: 700;
  color: var(--dark-color);
  font-size: 1rem;
}

/* Плашки изменений */
.comparison-change {
  display: inline-flex;
  align-items: center;
  gap: 0.2rem;
  font-size: 0.8rem;
  font-weight: 600;
  padding: 0.2rem 0.5rem;
  border-radius: 6px;
}

.bg-success-light { background: rgba(16, 185, 129, 0.15); color: #059669; }
.bg-danger-light { background: rgba(239, 68, 68, 0.15); color: #dc2626; }
.bg-neutral { background: var(--light-color); color: var(--gray-color); }

.text-success { color: var(--secondary-color); }
.text-danger { color: var(--danger-color); }

/* --- Мобильная адаптация --- */
@media (max-width: 768px) {
  .card-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.25rem;
  }

  .comparison-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
    padding: 0.75rem;
  }

  .comparison-values {
    width: 100%;
    justify-content: space-between;
    margin-top: 0.25rem;
  }
}
</style>