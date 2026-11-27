<script setup>
import { computed } from 'vue'

const props = defineProps({
  forecast: { type: Object, required: true }
})

// Форматирование валюты
const formatCurrency = (val) => {
  return new Intl.NumberFormat('ru-RU', {
    style: 'currency',
    currency: 'RUB',
    maximumFractionDigits: 2
  }).format(val || 0)
}

// Вычисление безопасной суммы на сегодня
const safeToSpend = computed(() => {
  if (props.forecast.remaining_safe_today !== undefined) {
    return props.forecast.remaining_safe_today
  }
  const guaranteed = props.forecast.guaranteed_balance || 0
  const days = props.forecast.days_left || 1
  const spent = props.forecast.spent_today || 0
  return guaranteed > 0 ? Math.max(0, guaranteed / days - spent) : 0
})

// Вычисление дневного лимита
const dailyLimit = computed(() => {
  if (props.forecast.safe_to_spend_daily !== undefined) {
    return props.forecast.safe_to_spend_daily
  }
  return (props.forecast.guaranteed_balance || 0) / (props.forecast.days_left || 1)
})

// Процент израсходованного лимита
const percent = computed(() => {
  if (dailyLimit.value <= 0) return 0
  return Math.min(100, ((props.forecast.spent_today || 0) / dailyLimit.value) * 100)
})

// Класс для полосы прогресса
const progressClass = computed(() => {
  if (percent.value >= 100) return 'progress-danger'
  if (percent.value >= 70) return 'progress-warning'
  return 'progress-success'
})

const isSafe = computed(() => safeToSpend.value > 0)
</script>

<template>
  <div class="safe-card">
    <!-- Левая колонка: Иконка (Desktop) / Шапка (Mobile) -->
    <div class="safe-header">
      <div class="safe-icon" :class="isSafe ? 'bg-success-light' : 'bg-danger-light'">
        <i class="fas" :class="isSafe ? 'fa-shield-alt' : 'fa-exclamation-triangle'"></i>
      </div>
      <h3 class="safe-title">Безопасно тратить в день</h3>
    </div>

    <!-- Центральная колонка: Контент -->
    <div class="safe-content">
      <p v-if="isSafe" class="safe-desc">
        Чтобы дожить до конца месяца ({{ forecast.days_left }} дн.) и оплатить обязательные платежи.
      </p>
      <p v-else class="safe-desc text-danger">
        ⚠️ Лимит исчерпан! Дальнейшие траты приведут к кассовому разрыву.
      </p>

      <!-- Детализация трат -->
      <div class="safe-breakdown">
        <div class="breakdown-row">
          <span class="breakdown-label"><i class="fas fa-shopping-basket"></i> Переменные траты:</span>
          <strong class="breakdown-val">{{ formatCurrency(forecast.spent_today || 0) }}</strong>
        </div>
        <div class="breakdown-row" v-if="forecast.recurring_paid_today > 0">
          <span class="breakdown-label"><i class="fas fa-sync-alt"></i> Регулярные списания:</span>
          <strong class="breakdown-val">
            {{ formatCurrency(forecast.recurring_paid_today) }}
            <span class="note-badge" title="Уже учтено в обязательных расходах">учтено</span>
          </strong>
        </div>
      </div>

      <!-- Прогресс-бар -->
      <div class="safe-progress" v-if="dailyLimit > 0">
        <div class="progress-label">
          <span>Из дневного лимита</span>
          <span>{{ formatCurrency(dailyLimit) }}</span>
        </div>
        <div class="progress-bar">
          <div class="progress-fill" :class="progressClass" :style="{ width: percent + '%' }"></div>
        </div>
      </div>
    </div>

    <!-- Правая колонка: Сумма -->
    <div class="safe-amount-box">
      <div class="safe-amount-label">Осталось на сегодня</div>
      <div class="safe-amount" :class="isSafe ? 'text-success' : 'text-danger'">
        {{ formatCurrency(safeToSpend) }}
      </div>
    </div>
  </div>
</template>

<style scoped>
/* --- Базовые стили (Desktop) --- */
.safe-card {
  background: linear-gradient(135deg, var(--white) 0%, var(--light-color) 100%);
  border-left: 4px solid var(--secondary-color);
  border-radius: 12px;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
  display: grid;
  grid-template-columns: auto 1fr auto;
  gap: 1.5rem;
  align-items: center;
  box-shadow: var(--shadow);
  user-select: none;
}

.safe-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
}
.safe-title {
  display: none; /* На десктопе заголовок встроен в текст */
}

.safe-icon {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  flex-shrink: 0;
}

.bg-success-light { background: rgba(16, 185, 129, 0.15); color: var(--secondary-color); }
.bg-danger-light { background: rgba(239, 68, 68, 0.15); color: var(--danger-color); }

.safe-content { min-width: 0; }
.safe-content h3 { margin: 0 0 0.5rem 0; font-size: 1.15rem; color: var(--dark-color); }
.safe-desc { margin: 0 0 0.75rem 0; font-size: 0.85rem; color: var(--gray-color); line-height: 1.4; }

.safe-breakdown {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  background: rgba(0,0,0,0.03);
  padding: 0.6rem 0.85rem;
  border-radius: 8px;
  margin-bottom: 0.85rem;
}
:global(:root[data-theme="dark"]) .safe-breakdown {
  background: rgba(255,255,255,0.05);
}

.breakdown-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.8rem;
  color: var(--dark-color);
  gap: 0.5rem;
}
.breakdown-label { color: var(--gray-color); display: flex; align-items: center; gap: 0.3rem; }
.breakdown-val { white-space: nowrap; font-variant-numeric: tabular-nums; }

.note-badge {
  font-size: 0.65rem;
  color: var(--gray-color);
  background: var(--light-color);
  padding: 0.1rem 0.3rem;
  border-radius: 4px;
  font-weight: 500;
  margin-left: 0.25rem;
}

.safe-progress { width: 100%; }
.progress-label { display: flex; justify-content: space-between; font-size: 0.75rem; color: var(--gray-color); margin-bottom: 0.25rem; font-weight: 500; }
.progress-bar { height: 6px; background: var(--light-color); border-radius: 99px; overflow: hidden; }
.progress-fill { height: 100%; border-radius: 99px; transition: width 0.4s cubic-bezier(0.4, 0, 0.2, 1); }
.progress-success { background: #10b981; }
.progress-warning { background: #f59e0b; }
.progress-danger { background: #ef4444; }

.safe-amount-box { text-align: right; min-width: 150px; }
.safe-amount-label { font-size: 0.75rem; color: var(--gray-color); text-transform: uppercase; margin-bottom: 0.25rem; font-weight: 600; letter-spacing: 0.3px; }
.safe-amount { font-size: 2rem; font-weight: 800; line-height: 1.1; font-variant-numeric: tabular-nums; }

.text-success { color: var(--secondary-color); }
.text-danger { color: var(--danger-color); }

/* --- Мобильный вид (Mobile First) --- */
@media (max-width: 768px) {
  .safe-card {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    padding: 1.25rem;
    gap: 1rem;
    border-left: none; /* Убираем полосу слева на мобилках для симметрии */
    border-top: 4px solid var(--secondary-color);
  }

  /* Возвращаем иконку и заголовок наверх */
  .safe-header {
    flex-direction: row;
    align-items: center;
    justify-content: flex-start;
    gap: 0.75rem;
  }
  .safe-title {
    display: block; /* Показываем заголовок */
    margin: 0;
    font-size: 1.05rem;
    color: var(--dark-color);
  }
  .safe-icon {
    width: 40px;
    height: 40px;
    font-size: 1.1rem;
  }

  /* Сумма теперь главный элемент */
  .safe-amount-box {
    text-align: center;
    order: -1; /* Выносим сумму наверх */
    background: var(--light-color);
    padding: 1rem;
    border-radius: 10px;
    margin-bottom: 0.5rem;
    min-width: auto;
  }
  .safe-amount { font-size: 2.2rem; text-align: center; }
  .safe-amount-label { font-size: 0.75rem; margin-bottom: 0.5rem; }

  /* Текст по центру */
  .safe-content h3 { display: none; } /* Скрываем дубликат заголовка */
  .safe-desc { text-align: center; margin-bottom: 1rem; }

  .safe-breakdown {
    background: transparent;
    padding: 0;
    border-top: 1px solid var(--light-color);
    border-bottom: 1px solid var(--light-color);
    border-radius: 0;
    padding: 0.75rem 0;
  }

  .safe-progress {
    margin-top: 0.5rem;
  }
}
</style>