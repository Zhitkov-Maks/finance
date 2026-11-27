<template>
  <div class="dashboard-container">
    <div class="dashboard-header">
      <h1 class="dashboard-title">Дашборд</h1>
      <ExchangeRates />
    </div>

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

    <InsightsWidget ref="insightsWidgetRef" />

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

const isMobile = ref(window.innerWidth <= 1024)
const updateViewport = () => { isMobile.value = window.innerWidth <= 1024 }

// --- Вычисляемые свойства ---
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

// --- Вычисление прогресса цели ---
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
      current: currentSpent,
      projected: projectedSpent,
      percent,
      is_completed: !isOverLimit,
      status_text: isOverLimit
        ? `⚠️ Риск перерасхода! Прогноз: ${formatCurrency(projectedSpent)}`
        : currentSpent > amount
          ? '⚠️ Лимит превышен!'
          : `Потрачено ${percent.toFixed(1)}% от лимита`,
      is_negative: currentSpent > amount
    }
  }

  // Для goal_type === 'save'
  let projectedSavings = 0
  if (forecastData.value) {
    const totalIncome = monthlyIncome.value + forecastData.value.expected_income
    const totalExpense =
      monthlyExpense.value +
      forecastData.value.obligatory_expenses +
      forecastData.value.variable_expenses
    projectedSavings = totalIncome - totalExpense
  } else {
    const avgDailyExpense = daysPassed.value > 0 ? monthlyExpense.value / daysPassed.value : 0
    const projectedExpense = avgDailyExpense * daysInMonth.value
    projectedSavings = monthlyIncome.value - projectedExpense
  }

  const percent = amount > 0
    ? Math.min(100, Math.max(0, (projectedSavings / amount) * 100))
    : 0
  const isCompleted = projectedSavings >= amount

  return {
    current: projectedSavings,
    percent,
    is_completed: isCompleted,
    status_text: projectedSavings < 0
      ? '⚠️ При текущем темпе трат вы уйдёте в минус'
      : isCompleted
        ? '🎉 По прогнозу цель будет достигнута!'
        : `Выполнено на ${percent.toFixed(1)}%`,
    is_negative: projectedSavings < 0
  }
})

// --- Загрузка данных ---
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
    previousMonthData.value = {
      expense: parseFloat(prevExp.total_amount) || 0,
      income: parseFloat(prevInc.total_amount) || 0
    }
  } catch (error) {
    console.error('Error loading data:', error)
  }
}

const loadGamification = async () => {
  try {
    gamification.value = await apiService.getGamificationDashboard()
  } catch (e) {
    console.error('Gamification load error', e)
  }
}

const onTransactionCreated = async () => {
  await loadData()
  await loadGamification()
  insightsWidgetRef.value?.loadInsights?.()
}

onMounted(() => {
  loadData()
  loadGamification()
  window.addEventListener('resize', updateViewport)
  window.addEventListener('transaction-created', onTransactionCreated)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', updateViewport)
  window.removeEventListener('transaction-created', onTransactionCreated)
})
</script>

<style scoped>
.dashboard-container {
  padding: 1.5rem;
  max-width: 1400px;
  margin: 0 auto;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.dashboard-title {
  font-size: 1.75rem;
  color: var(--dark-color);
  margin: 0;
}

.insights-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
  margin-bottom: 1.5rem;
}

.mobile-accordion {
  background: var(--white);
  border-radius: var(--radius);
  margin-bottom: 1.5rem;
  box-shadow: var(--shadow);
  overflow: hidden;
}

.card-header-accordion {
  padding: 1rem 1.25rem;
  font-weight: 600;
  font-size: 1.1rem;
  color: var(--dark-color);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  list-style: none;
}

.card-header-accordion::-webkit-details-marker { display: none; }
.accordion-arrow { margin-left: auto; transition: transform 0.3s ease; }
details[open] .accordion-arrow { transform: rotate(180deg); }

@media (max-width: 1024px) {
  .insights-grid { grid-template-columns: 1fr; }
}

@media (max-width: 768px) {
  .dashboard-container {
    padding: calc(90px + env(safe-area-inset-top)) 1rem calc(120px + env(safe-area-inset-bottom)) 1rem;
  }

  .dashboard-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.75rem;
    margin-bottom: 1.25rem;
  }

  .dashboard-title {
    font-size: 1.5rem;
  }
}
</style>