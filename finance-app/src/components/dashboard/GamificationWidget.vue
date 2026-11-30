<template>
  <div class="gamification-grid">
    <!-- Цель месяца -->
    <div class="card goal-card hoverable-card">
      <div class="card-header">
        <h3 class="card-title">🎯 Цель месяца</h3>
        <button
          v-if="gamification.goal"
          @click="$emit('editGoal')"
          class="btn-icon"
          title="Редактировать"
          aria-label="Редактировать цель"
        >
          <i class="fas fa-edit"></i>
        </button>
      </div>

      <div v-if="gamification.goal" class="goal-content">
        <div class="goal-amounts">
          <span class="goal-current" :class="goalProgress?.is_negative ? 'text-danger' : ''">
            {{ formatCurrency(goalProgress?.current ?? gamification.goal.spent_on_backend ?? 0) }}
          </span>
          <span class="goal-separator">из</span>
          <span class="goal-target">{{ formatCurrency(gamification.goal.amount) }}</span>
        </div>

        <div class="goal-subtitle">
          {{ gamification.goal.goal_type === 'save' ? 'прогноз экономии на конец месяца' : 'потрачено из лимита' }}
        </div>

        <div class="progress-bar">
          <div
            class="progress-fill"
            :class="goalProgress?.is_completed ? 'progress-success' : 'progress-warning'"
            :style="{ width: Math.min(goalProgress?.percent || 0, 100) + '%' }"
          ></div>
        </div>

        <div v-if="gamification.goal.goal_type === 'limit' && goalProgress?.projected" class="goal-projection">
          <i class="fas fa-chart-line"></i> Прогноз трат:
          <strong :class="(goalProgress?.projected || 0) > gamification.goal.amount ? 'text-danger' : 'text-success'">
            {{ formatCurrency(goalProgress?.projected) }}
          </strong>
        </div>

        <p class="goal-status" :class="goalProgress?.is_negative ? 'text-danger' : ''">
          {{ goalProgress?.status_text || 'Загрузка...' }}
        </p>

        <button class="btn btn-outline-danger" @click="$emit('delete-goal')">
          Удалить цель
        </button>
      </div>

      <div v-else class="goal-empty">
        <p>У вас нет цели на этот месяц.</p>
        <button class="btn btn-primary" @click="$emit('editGoal')">Установить цель</button>
      </div>
    </div>

    <!-- Уровень -->
    <div class="card literacy-card hoverable-card">
      <div class="card-header">
        <h3 class="card-title">🏆 Уровень {{ gamification.level.score }} / 10</h3>
        <button
          @click="showBreakdown = !showBreakdown"
          class="btn-icon"
          title="За что начислены баллы?"
          aria-label="Показать разбивку баллов"
        >
          <i class="fas" :class="showBreakdown ? 'fa-chevron-up' : 'fa-info-circle'"></i>
        </button>
      </div>

      <div class="literacy-content">
        <div class="literacy-stars">
          <i
            v-for="i in 10"
            :key="i"
            class="fas fa-star"
            :class="{ active: i <= gamification.level.score }"
          ></i>
        </div>

        <div class="literacy-hint" :class="gamification.level.raw_score < 0 ? 'hint-danger' : ''">
          <i class="fas fa-lightbulb"></i>
          <span>{{ gamification.level.hint }}</span>
        </div>

        <div v-if="showBreakdown" class="literacy-breakdown">
          <div
            v-for="item in gamification.level.breakdown"
            :key="item.action"
            class="breakdown-item"
            :class="item.type"
          >
            <span class="breakdown-action">{{ item.action }}</span>
            <span class="breakdown-points">{{ item.points > 0 ? '+' : '' }}{{ item.points }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  gamification: { type: Object, required: true },
  goalProgress: { type: Object, default: null }
})

defineEmits(['editGoal', 'delete-goal'])

const showBreakdown = ref(false)

const formatCurrency = (val) => new Intl.NumberFormat('ru-RU', {
  style: 'currency',
  currency: 'RUB',
  maximumFractionDigits: 0
}).format(val || 0)
</script>

<style scoped>
.gamification-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1.5rem;
  margin-bottom: 1.5rem;
}

.card {
  display: flex;
  flex-direction: column;
  height: 100%;
  user-select: none;
  -webkit-tap-highlight-color: transparent;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid var(--light-color);
}

.card-title {
  font-size: 1.15rem;
  font-weight: 600;
  margin: 0;
}

/* Увеличенная тач-зона для кнопок */
.btn-icon {
  background: var(--light-color);
  border: none;
  color: var(--gray-color);
  cursor: pointer;
  font-size: 1rem;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}
.btn-icon:hover { color: var(--primary-color); background: var(--white); }
.btn-icon:active { transform: scale(0.95); }

/* --- Блок цели --- */
.goal-content { flex: 1; display: flex; flex-direction: column; }
.goal-amounts { display: flex; align-items: baseline; gap: 0.5rem; margin-bottom: 0.5rem; flex-wrap: wrap; }
.goal-current { font-size: 1.5rem; font-weight: 700; color: var(--dark-color); line-height: 1.2; }
.goal-target, .goal-separator { color: var(--gray-color); }
.goal-subtitle { font-size: 0.75rem; color: var(--gray-color); margin-bottom: 0.5rem; }

.progress-bar { height: 8px; background: var(--light-color); border-radius: 99px; overflow: hidden; margin-bottom: 0.75rem; }
.progress-fill { height: 100%; border-radius: 99px; transition: width 0.4s ease; }
.progress-success { background: var(--secondary-color); }
.progress-warning { background: var(--warning-color); }

.goal-projection { margin-bottom: 0.75rem; font-size: 0.8rem; background: var(--light-color); padding: 0.5rem; border-radius: 6px; color: var(--gray-color); }
.goal-status { font-size: 0.85rem; margin-top: auto; margin-bottom: 1rem; color: var(--gray-color); line-height: 1.4; }
.goal-empty { text-align: center; padding: 1rem 0; color: var(--gray-color); display: flex; flex-direction: column; flex: 1; justify-content: center; align-items: center; gap: 1rem; }

/* --- Блок грамотности --- */
.literacy-content { flex: 1; display: flex; flex-direction: column; }
.literacy-stars { display: flex; flex-wrap: wrap; gap: 0.25rem; font-size: 1.1rem; color: #d1d5db; margin-bottom: 1rem; }
.literacy-stars .active { color: #fbbf24; transition: color 0.3s ease; }
.literacy-hint { background: rgba(59, 130, 246, 0.1); color: #3b82f6; padding: 0.75rem; border-radius: 8px; font-size: 0.85rem; display: flex; align-items: flex-start; gap: 0.5rem; line-height: 1.4; }
.literacy-hint i { margin-top: 0.15rem; }
.literacy-hint.hint-danger { background: rgba(239, 68, 68, 0.1); color: var(--danger-color); }

.literacy-breakdown { margin-top: 1rem; display: flex; flex-direction: column; gap: 0.4rem; font-size: 0.8rem; border-top: 1px dashed var(--light-color); padding-top: 0.75rem; }
.breakdown-item { display: flex; justify-content: space-between; padding: 0.35rem 0.5rem; border-radius: 4px; }
.breakdown-item.positive { background: rgba(16, 185, 129, 0.1); color: #059669; }
.breakdown-item.negative { background: rgba(239, 68, 68, 0.1); color: #dc2626; }
.breakdown-action { font-weight: 500; }

/* --- Кнопки действий --- */
.btn {
  padding: 0.6rem 1rem;
  border-radius: 8px;
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  width: 100%; /* Растягиваем на всю ширину для мобилок */
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 0.5rem;
}
.btn:active { transform: scale(0.98); }
.btn-primary { background: var(--primary-color); color: white; border: none; }
.btn-outline-danger { background: transparent; color: var(--danger-color); border: 1px solid var(--danger-color); }
.btn-outline-danger:hover { background: var(--danger-color); color: white; }

.text-success { color: var(--secondary-color); font-weight: 600; }
.text-danger { color: var(--danger-color); font-weight: 600; }

/* --- Адаптив --- */
@media (max-width: 1024px) {
  .gamification-grid { grid-template-columns: 1fr; gap: 1rem; }
}

@media (max-width: 480px) {
  .card { padding: 1rem; }
  .goal-current { font-size: 1.3rem; }
  .goal-amounts { gap: 0.25rem; }
  .btn-icon { width: 44px; height: 44px; } /* Увеличиваем для удобного тапа */
}
</style>