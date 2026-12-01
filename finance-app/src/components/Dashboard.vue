<template>
  <div class="dashboard-container">
    <div class="dashboard-header">
      <h1 class="dashboard-title">Дашборд</h1>
      <ExchangeRates />
    </div>

    <!-- Используем v-show и слушаем событие от виджета -->
    <InsightsWidget
      v-show="hasInsights"
      ref="insightsWidgetRef"
      @has-insights="hasInsights = $event"
    />

    <!-- Самое важное -->
    <SafeToSpend v-if="forecastData" :forecast="forecastData" />

    <StatsCarousel
      :balance="totalBalance"
      :income="monthlyIncome"
      :expense="monthlyExpense"
    />

    <BudgetWidget
      v-if="budgetSummary"
      :summary="budgetSummary"
      @click="$router.push('/budgets')"
    />

    <div class="insights-grid">
      <SmartForecast
        v-if="forecastData"
        :forecast="forecastData"
        :daily-progress="dailyProgress"
        :progress-class="progressClass"
      />
      <MonthComparison
        :data="previousMonthData"
        :current-income="monthlyIncome"
        :current-expense="monthlyExpense"
        :period="previousMonth"
      />
    </div>

    <GamificationWidget
      v-if="gamification"
      :gamification="gamification"
      :goal-progress="goalProgress"
      :forecast="forecastData"
      @edit-goal="showGoalModal = true"
      @delete-goal="deleteGoal"
    />

    <details class="mobile-accordion" :open="!isMobile">
      <summary class="card-header-accordion">
        <i class="fas fa-chart-line"></i> Динамика баланса
        <i class="fas fa-chevron-down accordion-arrow"></i>
      </summary>
      <BalanceHistory />
    </details>

    <SubscriptionWidget class="hoverable-card" />

    <GoalModal
      v-if="showGoalModal"
      :existingGoal="gamification?.goal"
      @close="showGoalModal = false"
      @saved="loadGamification"
    />
    <QuickAddTransaction />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, defineAsyncComponent } from 'vue'
import apiService from '../services/api.js'

import SafeToSpend from './dashboard/SafeToSpend.vue'
import StatsCarousel from './dashboard/StatsCarousel.vue'
import BudgetWidget from './dashboard/BudgetWidget.vue'
import SmartForecast from './dashboard/SmartForecast.vue'
import MonthComparison from './dashboard/MonthComparison.vue'
import ExchangeRates from './dashboard/ExchangeRates.vue'
import InsightsWidget from './InsightsWidget.vue'
import SubscriptionWidget from './SubscriptionWidget.vue'
import QuickAddTransaction from './QuickAddTransaction.vue'

const GamificationWidget = defineAsyncComponent(() => import('./dashboard/GamificationWidget.vue'))
const BalanceHistory = defineAsyncComponent(() => import('./dashboard/BalanceHistory.vue'))
const GoalModal = defineAsyncComponent(() => import('./GoalModal.vue'))

const accounts = ref([])
const monthlyIncome = ref(0)
const monthlyExpense = ref(0)
const previousMonthData = ref({ income: 0, expense: 0 })
const forecastData = ref(null)
const budgetSummary = ref(null)
const gamification = ref(null)
const showGoalModal = ref(false)
const insightsWidgetRef = ref(null)

// Переменная для контроля видимости инсайтов (по умолчанию true, чтобы показать загрузку)
const hasInsights = ref(true)

const isMobile = ref(window.innerWidth <= 1100)
const updateViewport = () => { isMobile.value = window.innerWidth <= 1100 }

const totalBalance = computed(() => {
  return accounts.value
    .filter((acc) => acc.is_active && acc.account_type !== 'credit_card' && !acc.deleted_at)
    .reduce((sum, acc) => sum + parseFloat(acc.balance || 0), 0)
})

const previousMonth = computed(() => {
  const nowDate = new Date()
  let prevMonth = nowDate.getMonth()
  let prevYear = nowDate.getFullYear()
  if (prevMonth === 0) { prevMonth = 12; prevYear -= 1 }
  return { month: prevMonth, year: prevYear }
})

const daysInMonth = computed(() => new Date(new Date().getFullYear(), new Date().getMonth() + 1, 0).getDate())
const daysPassed = computed(() => new Date().getDate())
const dailyProgress = computed(() => Math.min(100, Math.round((daysPassed.value / daysInMonth.value) * 100)))

const progressClass = computed(() => {
  if (dailyProgress.value < 30) return 'progress-low'
  if (dailyProgress.value < 70) return 'progress-medium'
  return 'progress-high'
})

const formatCurrency = (val) => {
  return new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB', maximumFractionDigits: 0 }).format(val || 0)
}

const goalProgress = computed(() => {
  if (!gamification.value?.goal) return null
  const g = gamification.value.goal
  if (g.is_motivation_goal || g.goal_type === 'motivation') return null
  const amount = g.amount

  if (g.goal_type === 'limit') {
    const currentSpent = g.spent_on_backend || 0
    let projectedSpent = currentSpent
    if (forecastData.value) {
      projectedSpent += forecastData.value.obligatory_expenses + forecastData.value.variable_expenses
    }
    const percent = amount > 0 ? Math.min(100, (currentSpent / amount) * 100) : 0
    const isOverLimit = projectedSpent > amount
    return {
      current: currentSpent, projected: projectedSpent, percent, is_completed: !isOverLimit,
      status_text: isOverLimit ? `⚠️ Риск перерасхода! Прогноз: ${formatCurrency(projectedSpent)}` : currentSpent > amount ? '⚠️ Лимит превышен!' : `Потрачено ${percent.toFixed(1)}% от лимита`,
      is_negative: currentSpent > amount
    }
  }

  let projectedSavings = 0
  if (forecastData.value) {
    const totalIncome = monthlyIncome.value + forecastData.value.expected_income
    const totalExpense = monthlyExpense.value + forecastData.value.obligatory_expenses + forecastData.value.variable_expenses
    projectedSavings = totalIncome - totalExpense
  } else {
    const avgDailyExpense = daysPassed.value > 0 ? monthlyExpense.value / daysPassed.value : 0
    projectedSavings = monthlyIncome.value - (avgDailyExpense * daysInMonth.value)
  }

  const percent = amount > 0 ? Math.min(100, Math.max(0, (projectedSavings / amount) * 100)) : 0
  return {
    current: projectedSavings, percent, is_completed: projectedSavings >= amount,
    status_text: projectedSavings < 0 ? '⚠️ При текущем темпе трат вы уйдёте в минус' : projectedSavings >= amount ? '🎉 По прогнозу цель будет достигнута!' : `Выполнено на ${percent.toFixed(1)}%`,
    is_negative: projectedSavings < 0
  }
})

const loadData = async () => {
  try {
    const accountsData = await apiService.getAccounts(1, 100)
    accounts.value = accountsData.results?.[0]?.accounts || []

    const nowDate = new Date()
    const month = nowDate.getMonth() + 1
    const year = nowDate.getFullYear()

    const [expStats, incStats, forecast, budget] = await Promise.all([
      apiService.getMonthStatistics(month, year, 'expense'),
      apiService.getMonthStatistics(month, year, 'income'),
      apiService.getForecast(),
      apiService.getBudgetSummary('monthly', `${year}-${String(month).padStart(2, '0')}-01`)
    ])

    monthlyExpense.value = parseFloat(expStats.total_amount) || 0
    monthlyIncome.value = parseFloat(incStats.total_amount) || 0
    forecastData.value = forecast
    budgetSummary.value = budget

    const prevM = previousMonth.value
    const [prevExp, prevInc] = await Promise.all([
      apiService.getMonthStatistics(prevM.month, prevM.year, 'expense'),
      apiService.getMonthStatistics(prevM.month, prevM.year, 'income')
    ])
    previousMonthData.value = { expense: parseFloat(prevExp.total_amount) || 0, income: parseFloat(prevInc.total_amount) || 0 }
  } catch (error) { console.error('Error loading data:', error) }
}

const loadGamification = async () => {
  try { gamification.value = await apiService.getGamificationDashboard() }
  catch (e) { console.error('Gamification load error', e) }
}

const deleteGoal = async () => {
  if (!confirm('Вы уверены, что хотите удалить текущую цель?')) return
  const goalType = gamification.value?.goal?.goal_type
  if (!goalType) return
  try {
    await apiService.deleteGoalCurrent(goalType)
    loadGamification()
  } catch (e) { alert('Не удалось удалить цель') }
}

const onTransactionCreated = async () => {
  await loadData()
  await loadGamification()
  insightsWidgetRef.value?.loadInsights?.()
}

onMounted(() => {
  loadData(); loadGamification()
  window.addEventListener('resize', updateViewport)
  window.addEventListener('transaction-created', onTransactionCreated)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', updateViewport)
  window.removeEventListener('transaction-created', onTransactionCreated)
})
</script>

<style scoped>
/* Глобальные классы для эффектов наведения (Hover) */
:deep(.hoverable-card) {
  transition: transform 0.25s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.25s ease;
  will-change: transform;
}
:deep(.hoverable-card:hover) {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg), 0 8px 24px rgba(0, 0, 0, 0.08);
}

.dashboard-container { padding: 0; max-width: 1400px; margin: 0 auto; }
.dashboard-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; flex-wrap: wrap; gap: 1rem; }
.dashboard-title { font-size: 1.75rem; color: var(--dark-color); margin: 0; }

.insights-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin-bottom: 1.5rem; }

.mobile-accordion {
  background: var(--white); border-radius: var(--radius); margin-bottom: 1.5rem;
  box-shadow: var(--shadow); overflow: hidden;
}
.card-header-accordion {
  padding: 1rem 1.25rem; font-weight: 600; font-size: 1.1rem;
  color: var(--dark-color); cursor: pointer; display: flex;
  align-items: center; gap: 0.5rem; list-style: none;
}
.card-header-accordion::-webkit-details-marker { display: none; }
.accordion-arrow { margin-left: auto; transition: transform 0.3s ease; }
details[open] .accordion-arrow { transform: rotate(180deg); }

@media (max-width: 1100px) {
  .insights-grid { grid-template-columns: 1fr; }
  .dashboard-header { flex-direction: column; align-items: center; gap: 0.75rem; margin-bottom: 1.25rem; }
  .dashboard-title { font-size: 1.5rem; }
}
</style>