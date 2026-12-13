<script setup>
import { ref } from 'vue'

defineProps({
  balance: { type: Number, default: 0 },
  income: { type: Number, default: 0 },
  expense: { type: Number, default: 0 }
})

const isExpanded = ref(false)
const formatCurrency = (val) => new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB', maximumFractionDigits: 0 }).format(val || 0)
</script>

<template>
  <div class="stats-widget">
    <!-- 1. ГЛАВНАЯ КАРТОЧКА (БАЛАНС) -->
    <div class="stat-hero hoverable-card">
      <!-- Мягкое свечение на фоне -->
      <div class="hero-glow"></div>

      <div class="hero-content">
        <div class="hero-icon-wrapper">
          <i class="fas fa-wallet"></i>
        </div>
        <div class="hero-text">
          <div class="hero-label">Свободные средства</div>
          <div class="hero-value">{{ formatCurrency(balance) }}</div>
        </div>
      </div>
    </div>

    <!-- 2. ВТОРОСТЕПЕННЫЕ КАРТОЧКИ (ДОХОДЫ И РАСХОДЫ) -->
    <div class="stats-grid" :class="{ 'is-expanded': isExpanded }">
      <!-- Расходы -->
      <div class="stat-card hoverable-card">
        <div class="icon-box expense-icon">
          <i class="fas fa-arrow-down"></i>
        </div>
        <div class="stat-info">
          <div class="stat-title">Расходы</div>
          <div class="stat-value">{{ formatCurrency(expense) }}</div>
        </div>
      </div>

      <!-- Доходы -->
      <div class="stat-card hoverable-card">
        <div class="icon-box income-icon">
          <i class="fas fa-arrow-up"></i>
        </div>
        <div class="stat-info">
          <div class="stat-title">Доходы</div>
          <div class="stat-value">{{ formatCurrency(income) }}</div>
        </div>
      </div>
    </div>

    <!-- Кнопка аккордеона для мобилок -->
    <button class="toggle-btn" @click="isExpanded = !isExpanded" :aria-expanded="isExpanded">
      <span>{{ isExpanded ? 'Скрыть детали' : 'Показать детали' }}</span>
      <i class="fas fa-chevron-down" :class="{ 'rotated': isExpanded }"></i>
    </button>
  </div>
</template>

<style scoped>
.stats-widget { margin-bottom: 1.5rem; width: 100%; display: flex; flex-direction: column; gap: 1rem; }

/* ============================================================
   HERO-КАРТОЧКА (СВОБОДНЫЕ СРЕДСТВА) - В СТИЛЕ ОСТАЛЬНЫХ КАРТОЧЕК
   ============================================================ */
.stat-hero {
  position: relative;
  background: var(--white);
  border: 1px solid var(--light-color);
  border-radius: 16px;
  padding: 1.75rem 1.5rem;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.03);
  user-select: none;
  -webkit-tap-highlight-color: transparent;
}

/* Свечение на фоне (синий/фиолетовый ореол) */
.hero-glow {
  position: absolute;
  top: -50%;
  left: 50%;
  transform: translateX(-50%);
  width: 80%;
  height: 150%;
  background: radial-gradient(ellipse at center, rgba(59, 130, 246, 0.15) 0%, rgba(59, 130, 246, 0) 70%);
  pointer-events: none;
  z-index: 0;
}
:global(:root[data-theme="dark"]) .hero-glow {
  background: radial-gradient(ellipse at center, rgba(59, 130, 246, 0.25) 0%, rgba(59, 130, 246, 0) 70%);
}

.hero-content {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 1.25rem;
}

.hero-icon-wrapper {
  width: 56px;
  height: 56px;
  background: rgba(59, 130, 246, 0.15);
  color: var(--primary-color);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.75rem;
  flex-shrink: 0;
}

.hero-text {
  display: flex;
  flex-direction: column;
}

.hero-label {
  font-size: 0.9rem;
  color: var(--gray-color);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  font-weight: 700;
  margin-bottom: 0.25rem;
}

.hero-value {
  font-size: 2.5rem;
  font-weight: 800;
  line-height: 1.1;
  color: var(--dark-color);
  font-variant-numeric: tabular-nums;
  word-break: break-word;
}

/* ============================================================
   ВТОРОСТЕПЕННЫЕ КАРТОЧКИ (ДОХОДЫ И РАСХОДЫ)
   ============================================================ */
.stats-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.stat-card {
  background: var(--white);
  border: 1px solid var(--light-color);
  border-radius: 12px;
  padding: 1.25rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.02);
  user-select: none;
  -webkit-tap-highlight-color: transparent;
}

.icon-box {
  width: 42px;
  height: 42px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.1rem;
  flex-shrink: 0;
}

.expense-icon { background: rgba(239, 68, 68, 0.15); color: #ef4444; }
.income-icon { background: rgba(16, 185, 129, 0.15); color: #10b981; }

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-title {
  font-size: 0.8rem;
  color: var(--gray-color);
  font-weight: 600;
  margin-bottom: 0.2rem;
}

.stat-value {
  font-size: 1.3rem;
  font-weight: 800;
  color: var(--dark-color);
  font-variant-numeric: tabular-nums;
}

.toggle-btn { display: none; }

/* ============================================================
   МОБИЛЬНАЯ АДАПТАЦИЯ
   ============================================================ */
@media (max-width: 768px) {
  .stat-hero { padding: 1.25rem 1rem; }
  .hero-content { flex-direction: column; text-align: center; gap: 0.75rem; }
  .hero-icon-wrapper { width: 48px; height: 48px; font-size: 1.5rem; }
  .hero-value { font-size: 2.2rem; }

  .stats-grid {
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
  }

  /* Скрываем доходы и расходы, пока не нажата кнопка */
  .stat-card {
    padding: 1.5rem 1.25rem;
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
    margin-top: 0; /* Убираем лишний отступ сверху */
    background: var(--light-color);
    border: 1px solid transparent; /* Убираем резкую рамку */
    border-radius: 12px; /* Делаем скругление чуть больше */
    color: var(--gray-color);
    font-size: 0.85rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
    outline: none; /* Убираем синюю рамку фокуса при клике */
  }

  .toggle-btn:active,
  .toggle-btn:focus-visible {
    background: var(--gray-color);
    color: var(--white);
    outline: none;
  }

  .toggle-btn i {
    transition: transform 0.3s ease;
  }

  .toggle-btn i.rotated {
    transform: rotate(180deg);
  }
}

@keyframes slideDown {
  from { opacity: 0; transform: translateY(-10px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>