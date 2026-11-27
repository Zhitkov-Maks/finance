<script setup>
import { computed } from 'vue'

const props = defineProps({
  forecast: { type: Object, required: true },
  dailyProgress: { type: Number, default: 0 },
  progressClass: { type: String, default: 'progress-medium' }
})

// Форматирование без копеек для лучшей читаемости крупных сумм
const formatCurrency = (val) => new Intl.NumberFormat('ru-RU', {
  style: 'currency',
  currency: 'RUB',
  maximumFractionDigits: 0
}).format(val || 0)

const recurringPaidToday = computed(() => Number(props.forecast?.recurring_paid_today) || 0)

// Цветовая схема для главного блока (в зависимости от статуса)
const mainBlockClass = computed(() => {
  return props.forecast.expected_balance >= 0 ? 'bg-safe-light' : 'bg-danger-light'
})
</script>

<template>
  <div class="card forecast-card hoverable-card">
    <div class="card-header">
      <h3 class="card-title">📈 Умный прогноз</h3>
    </div>

    <div class="forecast-content">
      <!-- Главный блок: Ожидаемый остаток -->
      <div class="forecast-main" :class="mainBlockClass">
        <div class="forecast-label">Ожидаемый остаток</div>
        <div class="forecast-value" :class="forecast.expected_balance >= 0 ? 'text-success' : 'text-danger'">
          {{ formatCurrency(forecast.expected_balance) }}
        </div>
      </div>

      <!-- Детализация -->
      <div class="forecast-details">
        <div class="forecast-item">
          <span class="forecast-item-label">Гарантированный остаток</span>
          <span class="forecast-item-value text-success">{{ formatCurrency(forecast.guaranteed_balance) }}</span>
        </div>

        <div class="forecast-lines-wrapper">
          <div class="forecast-line">
            <span class="line-label">Текущий баланс:</span>
            <span class="line-value">{{ formatCurrency(forecast.current_balance) }}</span>
          </div>

          <div class="forecast-line income-line">
            <span class="line-label">+ Ожидаемый доход:</span>
            <span class="line-value">{{ formatCurrency(forecast.expected_income) }}</span>
          </div>

          <div class="forecast-line expense-line">
            <span class="line-label">
              − Обязательные траты:
              <span v-if="recurringPaidToday > 0" class="badge-auto" title="Включает регулярные списания">
                <i class="fas fa-sync-alt"></i> авто
              </span>
            </span>
            <span class="line-value">{{ formatCurrency(forecast.obligatory_expenses) }}</span>
          </div>

          <div class="forecast-line variable-line">
            <span class="line-label">− Переменные траты ({{ forecast.days_left }} дн.):</span>
            <span class="line-value">{{ formatCurrency(forecast.variable_expenses) }}</span>
          </div>
        </div>
      </div>

      <!-- Прогресс месяца -->
      <div class="daily-progress">
        <div class="progress-label">
          <span>Прогресс месяца</span>
          <span>{{ dailyProgress }}%</span>
        </div>
        <div class="progress-bar bg-light">
          <div class="progress-fill" :style="{ width: dailyProgress + '%' }" :class="progressClass"></div>
        </div>
      </div>

      <!-- Статус -->
      <div class="forecast-status" :class="forecast.expected_balance >= 0 ? 'status-positive' : 'status-negative'">
        <i :class="forecast.expected_balance >= 0 ? 'fas fa-check-circle' : 'fas fa-exclamation-triangle'"></i>
        <span>
          {{ forecast.expected_balance >= 0 ? 'Бюджет сходится. Можно тратить спокойно.' : 'Внимание! Траты превышают доходы.' }}
        </span>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* --- База --- */
.forecast-card {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: linear-gradient(135deg, var(--white) 0%, rgba(99, 102, 241, 0.03) 100%);
  border-top: 4px solid var(--primary-color);
  user-select: none;
}

.card-header {
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid var(--light-color);
}

.card-title {
  font-size: 1.15rem;
  font-weight: 600;
  margin: 0;
  color: var(--dark-color);
}

/* --- Главный блок --- */
.forecast-main {
  text-align: center;
  padding: 1.25rem;
  border-radius: 12px;
  margin-bottom: 1.5rem;
}
.bg-safe-light { background: rgba(16, 185, 129, 0.05); border: 1px solid rgba(16, 185, 129, 0.1); }
.bg-danger-light { background: rgba(239, 68, 68, 0.05); border: 1px solid rgba(239, 68, 68, 0.1); }

.forecast-label {
  font-size: 0.85rem;
  color: var(--gray-color);
  margin-bottom: 0.25rem;
  font-weight: 500;
}

.forecast-value {
  font-size: 2.5rem;
  font-weight: 800;
  line-height: 1.1;
  word-break: break-word;
  font-variant-numeric: tabular-nums;
}

/* --- Детализация --- */
.forecast-details {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.forecast-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: var(--light-color);
  padding: 0.85rem 1rem;
  border-radius: 8px;
}

.forecast-item-label {
  font-size: 0.85rem;
  color: var(--dark-color);
  font-weight: 500;
}

.forecast-item-value {
  font-size: 1.1rem;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.forecast-lines-wrapper {
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
  padding: 0 0.25rem;
}

.forecast-line {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 0.5rem;
  font-size: 0.85rem;
  color: var(--gray-color);
}

.line-label { display: flex; align-items: center; flex-wrap: wrap; gap: 0.25rem; }
.line-value { font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; }

.income-line { color: var(--secondary-color); }
.expense-line { color: var(--danger-color); }
.variable-line { color: var(--warning-color); }

.badge-auto {
  display: inline-flex;
  align-items: center;
  gap: 0.2rem;
  background: rgba(59, 130, 246, 0.12);
  color: var(--primary-color);
  font-size: 0.65rem;
  font-weight: 600;
  padding: 0.1rem 0.4rem;
  border-radius: 4px;
  margin-left: 0.25rem;
}

/* --- Прогресс --- */
.daily-progress { margin-bottom: 1rem; }

.progress-label {
  display: flex;
  justify-content: space-between;
  font-size: 0.85rem;
  margin-bottom: 0.4rem;
  color: var(--gray-color);
  font-weight: 500;
}

.progress-bar { height: 8px; border-radius: 99px; overflow: hidden; }
.bg-light { background: var(--light-color); }

.progress-fill {
  height: 100%;
  border-radius: 99px;
  transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1);
}

.progress-low { background: #34d399; }
.progress-medium { background: #fbbf24; }
.progress-high { background: #f87171; }

/* --- Статус --- */
.forecast-status {
  padding: 1rem;
  border-radius: 8px;
  text-align: center;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  font-weight: 600;
  font-size: 0.9rem;
  line-height: 1.3;
}

.status-positive {
  background: rgba(16, 185, 129, 0.1);
  color: var(--secondary-color);
  border: 1px solid rgba(16, 185, 129, 0.2);
}

.status-negative {
  background: rgba(239, 68, 68, 0.1);
  color: var(--danger-color);
  border: 1px solid rgba(239, 68, 68, 0.2);
}

.text-success { color: var(--secondary-color); }
.text-danger { color: var(--danger-color); }

/* --- Мобильная адаптация --- */
@media (max-width: 768px) {
  .forecast-value { font-size: 2rem; }

  /* На мобильных выстраиваем детали в колонку для читаемости */
  .forecast-line {
    flex-direction: column;
    align-items: stretch;
    gap: 0.1rem;
    font-size: 0.8rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px dashed var(--light-color);
  }
  .forecast-line:last-child {
    border-bottom: none;
    padding-bottom: 0;
  }

  .line-value {
    text-align: right;
    color: var(--dark-color);
  }

  .income-line .line-value { color: var(--secondary-color); }
  .expense-line .line-value { color: var(--danger-color); }
  .variable-line .line-value { color: var(--warning-color); }

  .forecast-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.25rem;
  }

  .forecast-status {
    flex-direction: column;
    gap: 0.5rem;
    padding: 1.25rem 1rem;
  }
}
</style>