<script setup>
import { ref } from 'vue'

defineProps({
  balance: { type: Number, default: 0 },
  income: { type: Number, default: 0 },
  expense: { type: Number, default: 0 }
})

const isExpanded = ref(false)

const formatCurrency = (val) => {
  return new Intl.NumberFormat('ru-RU', {
    style: 'currency',
    currency: 'RUB',
    maximumFractionDigits: 0
  }).format(val || 0)
}
</script>

<template>
  <div class="stats-widget">
    <!-- Обертка для сетки/списка -->
    <div class="stats-grid" :class="{ 'is-expanded': isExpanded }">

      <!-- Баланс -->
      <div class="stat-card stat-card-balance">
        <div class="stat-header">
          <i class="fas fa-wallet"></i>
          <div class="stat-title">Свободные средства</div>
        </div>
        <div class="stat-value">{{ formatCurrency(balance) }}</div>
      </div>

      <!-- Расходы -->
      <div class="stat-card stat-card-expense">
        <div class="stat-header">
          <i class="fas fa-arrow-down"></i>
          <div class="stat-title">Расходы (месяц)</div>
        </div>
        <div class="stat-value">{{ formatCurrency(expense) }}</div>
      </div>

      <!-- Доходы -->
      <div class="stat-card stat-card-income">
        <div class="stat-header">
          <i class="fas fa-arrow-up"></i>
          <div class="stat-title">Доходы (месяц)</div>
        </div>
        <div class="stat-value">{{ formatCurrency(income) }}</div>
      </div>

    </div>

    <!-- Кнопка-аккордеон (видна только на мобильных) -->
    <button
      class="toggle-btn"
      @click="isExpanded = !isExpanded"
      :aria-expanded="isExpanded"
    >
      <span>{{ isExpanded ? 'Скрыть' : 'Показать все' }}</span>
      <i class="fas fa-chevron-down" :class="{ 'rotated': isExpanded }"></i>
    </button>
  </div>
</template>

<style scoped>
/* --- База --- */
.stats-widget {
  margin-bottom: 1.5rem;
  width: 100%;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1rem;
}

.stat-card {
  border-radius: 12px;
  padding: 1.25rem;
  box-shadow: var(--shadow);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 110px;
  user-select: none;
  -webkit-tap-highlight-color: transparent;
}

.stat-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.stat-header i {
  font-size: 1rem;
}

.stat-title {
  font-size: 0.85rem;
  font-weight: 500;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: 700;
  line-height: 1.2;
  overflow-wrap: break-word;
  word-break: break-word;
  font-variant-numeric: tabular-nums;
}

/* --- Белая карточка (Свободные средства) --- */
.stat-card-balance {
  background: var(--white);
  border: 1px solid var(--light-color);
}
.stat-card-balance .stat-header,
.stat-card-balance .stat-value {
  color: var(--dark-color);
}
.stat-card-balance .stat-header {
  color: var(--gray-color);
}

/* --- Красная карточка (Расходы) --- */
.stat-card-expense {
  background: linear-gradient(135deg, #ef4444, #dc2626);
}
/* Принудительно делаем текст белым */
.stat-card-expense .stat-header,
.stat-card-expense .stat-value,
.stat-card-expense .stat-title {
  color: #ffffff;
}
.stat-card-expense .stat-header {
  opacity: 0.95; /* Легкая прозрачность для заголовка */
}

/* --- Синяя карточка (Доходы) --- */
.stat-card-income {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
}
/* Принудительно делаем текст белым */
.stat-card-income .stat-header,
.stat-card-income .stat-value,
.stat-card-income .stat-title {
  color: #ffffff;
}
.stat-card-income .stat-header {
  opacity: 0.95; /* Легкая прозрачность для заголовка */
}

/* Кнопка скрыта по умолчанию (на десктопе) */
.toggle-btn {
  display: none;
}

/* --- Мобильная адаптация (Аккордеон) --- */
@media (max-width: 768px) {
  .stats-grid {
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
  }

  .stat-card:not(:first-child) {
    display: none;
  }

  .stats-grid.is-expanded .stat-card {
    display: flex;
    animation: slideDown 0.3s ease forwards;
  }

  .toggle-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    width: 100%;
    padding: 0.75rem;
    margin-top: 0.75rem;
    background: var(--light-color);
    border: none;
    border-radius: 8px;
    color: var(--gray-color);
    font-size: 0.85rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
  }

  .toggle-btn:active {
    background: var(--gray-color);
    color: var(--white);
  }

  .toggle-btn i {
    transition: transform 0.3s ease;
  }

  .toggle-btn i.rotated {
    transform: rotate(180deg);
  }

  .stat-value {
    font-size: 1.3rem;
  }
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>