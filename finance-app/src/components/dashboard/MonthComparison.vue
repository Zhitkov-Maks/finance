<template>
  <div class="card comparison-card hoverable-card">
    <div class="card-header">
      <h3 class="card-title">
        <i class="fas fa-chart-bar text-primary"></i> Сравнение
      </h3>
      <span class="comparison-period">{{ formatMonthYear(period) }}</span>
    </div>

    <div class="comparison-content">
      <!-- Доходы -->
      <div class="comparison-item">
        <div class="comparison-label">
          <div class="icon-wrapper success-light">
            <i class="fas fa-arrow-up"></i>
          </div>
          <span>Доходы</span>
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
          <div class="icon-wrapper danger-light">
            <i class="fas fa-arrow-down"></i>
          </div>
          <span>Расходы</span>
        </div>
        <div class="comparison-values">
          <span class="comparison-current">{{ formatCurrency(data.expense) }}</span>
          <span class="comparison-change" :class="expenseClass">
            <i v-if="expenseChange !== 'Нет данных'" class="fas" :class="expenseChange.startsWith('+') ? 'fa-caret-up' : 'fa-caret-down'"></i>
            {{ expenseChange }}
          </span>
        </div>
      </div>

      <!-- Остаток (Итог) -->
      <div class="comparison-item highlight">
        <div class="comparison-label">
          <div class="icon-wrapper primary-light">
            <i class="fas fa-wallet"></i>
          </div>
          <span>Остаток</span>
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
  data: { type: Object, required: true },
  currentIncome: { type: Number, default: 0 },
  currentExpense: { type: Number, default: 0 },
  period: { type: Object, required: true }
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
  if (previous === 0) return 'Нет данных'
  const diff = current - previous
  const percent = (diff / previous) * 100
  return `${diff > 0 ? '+' : ''}${percent.toFixed(1)}%`
}

const incomeChange = computed(() => calcChange(props.currentIncome, props.data.income))
const incomeClass = computed(() => {
  if (props.data.income === 0) return 'bg-neutral'
  return props.currentIncome >= props.data.income ? 'bg-success-light' : 'bg-danger-light'
})

const expenseChange = computed(() => calcChange(props.currentExpense, props.data.expense))
const expenseClass = computed(() => {
  if (props.data.expense === 0) return 'bg-neutral'
  return props.currentExpense <= props.data.expense ? 'bg-success-light' : 'bg-danger-light'
})

const savingsChange = computed(() => {
  const cur = props.currentIncome - props.currentExpense
  const prev = props.data.income - props.data.expense
  return calcChange(cur, prev)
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

/* Заголовок */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.25rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid var(--light-color);
  flex-wrap: wrap;
  gap: 0.5rem;
}

.card-title {
  font-size: 1.15rem;
  font-weight: 700;
  margin: 0;
  color: var(--dark-color);
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.text-primary { color: var(--primary-color); }

.comparison-period {
  font-size: 0.85rem;
  color: var(--gray-color);
  font-weight: 600;
  background: var(--light-color);
  padding: 0.25rem 0.75rem;
  border-radius: 8px;
}

.comparison-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.75rem; /* Уменьшили отступы между строками */
  justify-content: center; /* Центрируем контент по вертикали, чтобы не было пустоты */
}

/* Строка сравнения */
.comparison-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.85rem 1rem;
  border-radius: 12px;
  background: var(--light-color);
  flex-wrap: wrap;
  gap: 0.5rem;
  transition: transform 0.2s ease;
}

.comparison-item.highlight {
  background: rgba(59, 130, 246, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.2);
}

/* Левая часть (иконка + текст) */
.comparison-label {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  font-weight: 600;
  color: var(--dark-color);
}

.icon-wrapper {
  width: 32px;
  height: 32px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.9rem;
}

.success-light { background: rgba(16, 185, 129, 0.15); color: #059669; }
.danger-light { background: rgba(239, 68, 68, 0.15); color: #dc2626; }
.primary-light { background: rgba(59, 130, 246, 0.15); color: #2563eb; }

/* Правая часть (сумма + бейдж) */
.comparison-values {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.comparison-current {
  font-weight: 800;
  color: var(--dark-color);
  font-size: 1.05rem;
  font-variant-numeric: tabular-nums;
}

.comparison-change {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.8rem;
  font-weight: 700;
  padding: 0.25rem 0.6rem;
  border-radius: 8px;
}

.bg-success-light { background: rgba(16, 185, 129, 0.15); color: #059669; }
.bg-danger-light { background: rgba(239, 68, 68, 0.15); color: #dc2626; }
.bg-neutral { background: rgba(107, 114, 128, 0.15); color: var(--gray-color); }

@media (max-width: 768px) {
  .comparison-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.75rem;
    padding: 1rem;
  }

  .comparison-values {
    width: 100%;
    justify-content: space-between;
  }
}
</style>