<template>
  <div class="statistics-page" :class="{ 'is-loading': loading }">
    <div class="page-header">
      <h1 class="page-title">Аналитика</h1>
    </div>

    <!-- Навигация по месяцам -->
    <div class="card period-nav-card" v-if="selectedPeriod === 'month'">
      <div class="period-nav">
        <button class="nav-arrow" @click="shiftMonth(-1)" aria-label="Предыдущий месяц">
          <i class="fas fa-chevron-left"></i>
        </button>
        <div class="period-label">
          <strong>{{ months[selectedMonth - 1] }} {{ selectedYear }}</strong>
          <span class="period-hint">{{ periodHint }}</span>
        </div>
        <button class="nav-arrow" :disabled="isCurrentMonth" @click="shiftMonth(1)" aria-label="Следующий месяц">
          <i class="fas fa-chevron-right"></i>
        </button>
      </div>
    </div>

    <!-- Фильтры -->
    <div class="card filters-card">
      <div class="filters-header" @click="showFilters = !showFilters">
        <h3 class="filters-title"><i class="fas fa-sliders-h"></i> Фильтры</h3>
        <i :class="showFilters ? 'fas fa-chevron-up' : 'fas fa-chevron-down'"></i>
      </div>
      <div class="filters-body" :class="{ 'filters-hidden': !showFilters }">
        <div class="filters-grid">
          <div class="filter-field">
            <label class="filter-label">Тип:</label>
            <select v-model="currentType" class="form-control">
              <option value="income">Доходы</option>
              <option value="expense">Расходы</option>
            </select>
          </div>
          <div class="filter-field">
            <label class="filter-label">Период:</label>
            <select v-model="selectedPeriod" class="form-control">
              <option value="month">За месяц</option>
              <option value="year">За год</option>
            </select>
          </div>
          <div class="filter-field" v-if="selectedPeriod === 'month'">
            <label class="filter-label">Год:</label>
            <select v-model="selectedYear" class="form-control">
              <option v-for="year in years" :key="year" :value="year">{{ year }}</option>
            </select>
          </div>
          <div class="filter-field" v-if="selectedPeriod === 'month'">
            <label class="filter-label">Месяц:</label>
            <select v-model="selectedMonth" class="form-control">
              <option v-for="(name, index) in months" :key="index" :value="index + 1">{{ name }}</option>
            </select>
          </div>
          <div class="filter-field" v-if="selectedPeriod === 'year'">
            <label class="filter-label">Год:</label>
            <select v-model="selectedYear" class="form-control">
              <option v-for="year in years" :key="year" :value="year">{{ year }}</option>
            </select>
          </div>
        </div>
      </div>
    </div>

    <!-- Статистика (Месяц) -->
    <div class="stats-grid" v-if="selectedPeriod === 'month'">
      <div class="stat-card stat-main hover-lift">
        <div class="stat-card-title">Общая сумма</div>
        <div class="stat-card-value" :class="currentType === 'income' ? 'text-success' : 'text-danger'">
          {{ formatCurrency(totalAmount) }}
        </div>
      </div>
      <div class="stat-card hover-lift">
        <div class="stat-card-title">Транзакций</div>
        <div class="stat-card-value">{{ transactionCount }}</div>
      </div>
      <div class="stat-card hover-lift">
        <div class="stat-card-title">Средний чек</div>
        <div class="stat-card-value">{{ formatCurrency(averageAmount) }}</div>
      </div>
      <div class="stat-card stat-compare hover-lift" v-if="previousMonthStats">
        <div class="stat-card-title">vs прошлый месяц</div>
        <div class="stat-card-value" :class="getDeltaClass(monthComparison.percent)">
          {{ formatDelta(monthComparison.percent) }}
        </div>
        <div class="stat-card-subtitle">
          {{ formatDeltaAbs(monthComparison.absolute) }} к {{ formatCurrency(monthComparison.previous) }}
        </div>
      </div>
    </div>

    <!-- Статистика (Год) -->
    <div class="stats-grid" v-else>
      <div class="stat-card hover-lift">
        <div class="stat-card-title">Общая сумма</div>
        <div class="stat-card-value" :class="currentType === 'income' ? 'text-success' : 'text-danger'">
          {{ formatCurrency(totalAmount) }}
        </div>
      </div>
      <div class="stat-card hover-lift">
        <div class="stat-card-title">Транзакций</div>
        <div class="stat-card-value">{{ transactionCount }}</div>
      </div>
      <div class="stat-card hover-lift">
        <div class="stat-card-title">Средняя сумма</div>
        <div class="stat-card-value">{{ formatCurrency(averageAmount) }}</div>
      </div>
      <div class="stat-card hover-lift" v-if="monthlyAnalytics.length > 0">
        <div class="stat-card-title">Максимум</div>
        <div class="stat-card-value text-success">{{ formatCurrency(maxMonthAmount) }}</div>
        <div class="stat-card-subtitle">{{ maxMonthName }}</div>
      </div>
      <div class="stat-card hover-lift" v-if="monthlyAnalytics.length > 0">
        <div class="stat-card-title">Минимум</div>
        <div class="stat-card-value text-danger">{{ formatCurrency(minMonthAmount) }}</div>
        <div class="stat-card-subtitle">{{ minMonthName }}</div>
      </div>
    </div>

    <!-- Категории и расходы (Месяц) -->
    <div class="card full-width-card" v-if="selectedPeriod === 'month' && statistics.length > 0">
      <div class="card-header">
        <h3 class="card-title">Категории и траты</h3>
        <div class="sort-buttons">
          <button @click="sortCategories('desc')" class="btn-sort" :class="{ active: sortOrder === 'desc' }">
            <i class="fas fa-sort-amount-down"></i> Убыв.
          </button>
          <button @click="sortCategories('asc')" class="btn-sort" :class="{ active: sortOrder === 'asc' }">
            <i class="fas fa-sort-amount-up-alt"></i> Возр.
          </button>
        </div>
      </div>

      <div class="categories-list">
        <div
          v-for="category in sortedStatistics"
          :key="category.id"
          class="category-item hover-lift"
          :class="{ 'is-expanded': expandedCategories[category.id] }"
        >
          <!-- Убрали @click со всего header, чтобы не мешать кликам -->
          <div class="category-header">
            <div class="category-left">
              <!-- Кнопка-стрелочка ТОЛЬКО разворачивает -->
              <button
                v-if="category.children?.length"
                class="expand-icon-btn"
                :aria-expanded="!!expandedCategories[category.id]"
                @click.stop="toggleCategory(category.id)"
                title="Развернуть подкатегории"
              >
                <i :class="expandedCategories[category.id] ? 'fas fa-chevron-down' : 'fas fa-chevron-right'"></i>
              </button>
              <div v-else class="expand-icon-placeholder"></div>

              <span class="category-dot" :style="{ backgroundColor: getCategoryColor(category.id) }"></span>

              <!-- Клик по названию ОТКРЫВАЕТ транзакции -->
              <span
                class="category-name-text"
                :title="'Показать транзакции: ' + category.name"
                @click="openCategoryTransactions(category)"
              >
                {{ category.name }}
              </span>

              <span v-if="category.trend !== undefined && category.trend !== 0" class="trend-badge small" :class="getTrendBadgeClass({ change_vs_prev_percent: category.trend })">
                <i :class="category.trend > 0 ? 'fas fa-arrow-trend-up' : 'fas fa-arrow-trend-down'"></i>
                {{ Math.abs(category.trend).toFixed(0) }}%
              </span>
            </div>

            <div class="category-right">
              <!-- Клик по сумме ОТКРЫВАЕТ транзакции -->
              <span class="category-total" :title="'Показать транзакции'" @click="openCategoryTransactions(category)">
                {{ formatCurrency(category.total) }}
                <i class="fas fa-external-link-alt" style="font-size: 0.7em; opacity: 0.5; margin-left: 4px;"></i>
              </span>
              <span class="category-percent">{{ getPercentage(category.total) }}%</span>
            </div>
          </div>

          <div class="progress-wrapper">
            <div class="progress-bar">
              <div class="progress-fill" :style="{ width: getPercentage(category.total) + '%' }" :class="currentType === 'income' ? 'progress-income' : 'progress-expense'"></div>
            </div>
          </div>

          <!-- Подкатегории -->
          <transition name="slide-fade">
            <div v-if="category.children?.length && expandedCategories[category.id]" class="subcategories">
              <div v-for="child in sortedChildren(category.children)" :key="child.id" class="subcategory-item">
                <div class="subcategory-header" @click="openCategoryTransactions(child, category.name)">
                  <div class="subcategory-left">
                    <i class="fas fa-level-up-alt fa-rotate-90 subcategory-icon"></i>
                    <span class="subcategory-name">{{ child.name }}</span>
                  </div>
                  <div class="subcategory-right">
                    <span class="subcategory-total">{{ formatCurrency(child.total) }}</span>
                    <span class="subcategory-percent">{{ getSubPercentage(category.total, child.total) }}%</span>
                  </div>
                </div>
                <div class="progress-bar subcategory-progress">
                  <div class="progress-fill progress-subcategory" :style="{ width: getSubPercentage(category.total, child.total) + '%' }"></div>
                </div>
              </div>
            </div>
          </transition>
        </div>
      </div>
    </div>

    <!-- График по дням месяца -->
    <div class="card full-width-card" v-if="selectedPeriod === 'month'">
      <div class="card-header">
        <h3 class="card-title">По дням месяца</h3>
        <span class="chart-mini-note">сумма транзакций в день</span>
      </div>
      <div class="daily-chart-section">
        <canvas v-show="hasDailyData" id="dailyChartCanvas" class="daily-chart-canvas"></canvas>
        <div v-if="!hasDailyData" class="empty-state" style="padding: 1.5rem 0;">
          <i class="fas fa-chart-bar"></i>
          <p>Нет данных за этот месяц</p>
        </div>
      </div>
    </div>

    <!-- Сравнение с тем же месяцем прошлого года -->
    <div class="card full-width-card" v-if="selectedPeriod === 'month' && sameMonthLastYearStats">
      <div class="card-header">
        <h3 class="card-title"><i class="fas fa-history"></i> Сравнение с {{ months[selectedMonth - 1] }} {{ selectedYear - 1 }}</h3>
      </div>
      <div class="comparison-section">
        <div class="comparison-item hover-lift">
          <div class="comparison-label">{{ months[selectedMonth - 1] }} {{ selectedYear - 1 }}</div>
          <div class="comparison-value">{{ formatCurrency(sameMonthLastYearStats.total_amount) }}</div>
        </div>
        <div class="comparison-arrow">
          <i :class="yearComparison.percent >= 0 ? 'fas fa-arrow-trend-up' : 'fas fa-arrow-trend-down'" :style="{ color: getDeltaColor(yearComparison.percent) }"></i>
        </div>
        <div class="comparison-item hover-lift">
          <div class="comparison-label">{{ months[selectedMonth - 1] }} {{ selectedYear }}</div>
          <div class="comparison-value">{{ formatCurrency(totalAmount) }}</div>
        </div>
        <div class="comparison-change hover-lift" :class="getDeltaClass(yearComparison.percent)">
          <div class="comparison-change-percent">{{ formatDelta(yearComparison.percent) }}</div>
          <div class="comparison-change-abs">{{ formatDeltaAbs(yearComparison.absolute) }}</div>
        </div>
      </div>
    </div>

    <!-- Годовая статистика -->
    <div class="card full-width-card" v-if="selectedPeriod === 'year'">
      <div class="card-header">
        <h3 class="card-title">Аналитика по месяцам</h3>
      </div>

      <div class="mobile-months-grid">
        <div v-for="item in monthlyAnalytics" :key="item.period" class="mobile-month-card hover-lift">
          <div class="mobile-month-header">
            <div class="mobile-month-name">
              <span class="month-name-text">{{ item.month_name }} {{ item.year }}</span>
              <span class="trend-badge" :class="getTrendBadgeClass(item)">{{ item.trend_vs_prev }}</span>
            </div>
            <div class="mobile-month-amount" :class="currentType === 'income' ? 'text-success' : 'text-danger'">
              {{ formatCurrency(item.total_amount) }}
            </div>
          </div>
          <div class="mobile-stats-grid">
            <div class="mobile-stat">
              <div class="mobile-stat-label">Транзакции</div>
              <div class="mobile-stat-value">{{ item.transaction_count }}</div>
            </div>
            <div class="mobile-stat">
              <div class="mobile-stat-label">Средняя</div>
              <div class="mobile-stat-value">{{ formatCurrency(item.avg_amount) }}</div>
            </div>
            <div class="mobile-stat">
              <div class="mobile-stat-label">Изменение</div>
              <div class="mobile-stat-value" :class="getTrendClass(item)">
                {{ item.change_vs_prev_percent !== 0 ? (item.change_vs_prev_percent > 0 ? '+' : '') + item.change_vs_prev_percent.toFixed(1) + '%' : '—' }}
              </div>
            </div>
            <div class="mobile-stat">
              <div class="mobile-stat-label">Абс. изм.</div>
              <div class="mobile-stat-value" :class="getTrendClass(item)">
                {{ item.absolute_change_vs_prev !== 0 ? (item.absolute_change_vs_prev > 0 ? '+' : '') + formatCurrency(Math.abs(item.absolute_change_vs_prev)) : '—' }}
              </div>
            </div>
          </div>
          <div class="mobile-progress">
            <div class="progress-label">
              <span>Доля от максимума</span>
              <span class="mobile-progress-percent">{{ getMonthPercentOfMax(item.total_amount) }}%</span>
            </div>
            <div class="progress-bar small">
              <div class="progress-fill" :style="{ width: getMonthPercentOfMax(item.total_amount) + '%' }" :class="currentType === 'income' ? 'progress-income' : 'progress-expense'"></div>
            </div>
          </div>
        </div>
      </div>

      <div class="desktop-table-wrapper">
        <table class="analytics-table">
          <thead>
            <tr>
              <th>Месяц</th><th>Сумма</th><th>Транзакции</th><th>Средняя</th><th>Изменение</th><th>Абс. изменение</th><th>Доля от макс.</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in monthlyAnalytics" :key="item.period">
              <td class="table-month-cell">
                <strong>{{ item.month_name }} {{ item.year }}</strong>
                <span class="trend-badge small" :class="getTrendBadgeClass(item)">{{ item.trend_vs_prev }}</span>
              </td>
              <td :class="currentType === 'income' ? 'text-success' : 'text-danger'"><strong>{{ formatCurrency(item.total_amount) }}</strong></td>
              <td>{{ item.transaction_count }}</td>
              <td>{{ formatCurrency(item.avg_amount) }}</td>
              <td :class="getTrendClass(item)">{{ item.change_vs_prev_percent !== 0 ? (item.change_vs_prev_percent > 0 ? '+' : '') + item.change_vs_prev_percent.toFixed(1) + '%' : '—' }}</td>
              <td :class="getTrendClass(item)">{{ item.absolute_change_vs_prev !== 0 ? (item.absolute_change_vs_prev > 0 ? '+' : '') + formatCurrency(Math.abs(item.absolute_change_vs_prev)) : '—' }}</td>
              <td>
                <div class="table-progress">
                  <div class="progress-bar small">
                    <div class="progress-fill" :style="{ width: getMonthPercentOfMax(item.total_amount) + '%' }" :class="currentType === 'income' ? 'progress-income' : 'progress-expense'"></div>
                  </div>
                  <span class="table-progress-value">{{ getMonthPercentOfMax(item.total_amount) }}%</span>
                </div>
              </td>
            </tr>
            <tr v-if="monthlyAnalytics.length === 0">
              <td colspan="7" class="text-center">Нет данных за выбранный год</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="year-summary" v-if="monthlyAnalytics.length > 0">
        <div class="summary-card hover-lift"><div class="summary-label">Среднее за месяц</div><div class="summary-value">{{ formatCurrency(averageMonthlyAmount) }}</div></div>
        <div class="summary-card hover-lift"><div class="summary-label">Медиана</div><div class="summary-value">{{ formatCurrency(medianMonthlyAmount) }}</div></div>
        <div class="summary-card hover-lift"><div class="summary-label">Стандартное отклонение</div><div class="summary-value">{{ formatCurrency(standardDeviation) }}</div></div>
        <div class="summary-card hover-lift"><div class="summary-label">Коэф. вариации</div><div class="summary-value">{{ coefficientOfVariation.toFixed(1) }}%</div></div>
      </div>
    </div>

    <!-- График (год) -->
    <div class="card full-width-card" v-if="selectedPeriod === 'year' && monthlyAnalytics.length > 0">
      <div class="card-header">
        <h3 class="card-title">Визуализация</h3>
      </div>
      <div class="chart-section">
        <canvas id="chartCanvas" width="800" height="400" class="chart-canvas"></canvas>
      </div>
      <div class="chart-note" v-if="isMobile"><i class="fas fa-chart-simple"></i> Поверните устройство для детального просмотра</div>
    </div>

    <!-- Модалка категорий -->
    <div v-if="showCategoryModal" class="modal" @click.self="closeCategoryModal">
      <div class="modal-content modal-wide">
        <div class="modal-header">
          <div>
            <h3>Транзакции: {{ modalCategory?.name }}</h3>
            <p class="modal-subtitle">
              {{ months[selectedMonth - 1] }} {{ selectedYear }}
              <template v-if="modalParentCategoryName"> • {{ modalParentCategoryName }}</template>
              • {{ currentType === 'income' ? 'Доходы' : 'Расходы' }}
            </p>
          </div>
          <button class="modal-close" @click="closeCategoryModal">&times;</button>
        </div>

        <div v-if="modalLoading" class="modal-loading"><i class="fas fa-spinner fa-spin"></i><p>Загрузка...</p></div>
        <div v-else-if="modalError" class="modal-error"><i class="fas fa-exclamation-triangle"></i><p>{{ modalError }}</p></div>

        <template v-else>
          <div class="modal-summary">
            <span>Найдено: <strong>{{ modalTotalItems }}</strong></span>
            <span>Итого: <strong :class="currentType === 'income' ? 'text-success' : 'text-danger'">{{ formatCurrency(modalTotalSum) }}</strong></span>
          </div>

          <div class="modal-transactions-list">
            <div v-for="t in modalTransactions" :key="t.id" class="modal-transaction-item">
              <div class="modal-transaction-left">
                <div class="modal-transaction-date"><i class="fas fa-calendar-day"></i> {{ formatModalDate(t.create_at) }}</div>
                <div class="modal-transaction-meta">
                  <span v-if="t.account?.name" class="modal-transaction-account"><i class="fas fa-credit-card"></i> {{ t.account.name }}</span>
                  <span v-if="t.comment" class="modal-transaction-comment">— {{ t.comment }}</span>
                </div>
              </div>
              <div class="modal-transaction-amount" :class="currentType === 'income' ? 'text-success' : 'text-danger'">{{ formatCurrency(t.amount) }}</div>
            </div>
            <div v-if="modalTransactions.length === 0" class="empty-state"><i class="fas fa-receipt"></i><p>Нет транзакций за этот период</p></div>
          </div>

          <div v-if="modalTotalPages > 1" class="modal-pagination">
            <button class="btn btn-secondary modal-page-btn hover-lift" :disabled="modalCurrentPage === 1" @click="modalPrevPage">
              <i class="fas fa-chevron-left"></i><span class="modal-page-label">Назад</span>
            </button>
            <span class="modal-pagination-info">
              <span class="modal-page-info-full">Страница </span><strong>{{ modalCurrentPage }}</strong><span class="modal-page-info-full"> из </span><span class="modal-page-info-short"> / </span><span>{{ modalTotalPages }}</span>
            </span>
            <button class="btn btn-secondary modal-page-btn hover-lift" :disabled="modalCurrentPage === modalTotalPages" @click="modalNextPage">
              <span class="modal-page-label">Вперед</span><i class="fas fa-chevron-right"></i>
            </button>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script>
// ... (Скрипт остается без изменений)
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import apiService from '../services/api.js'

export default {
  name: 'Statistics',
  setup() {
    const statistics = ref([])
    const sortedStatistics = ref([])
    const monthlyAnalytics = ref([])
    const totalAmount = ref(0)
    const transactionCount = ref(0)
    const currentType = ref('expense')
    const selectedPeriod = ref('month')
    const selectedYear = ref(new Date().getFullYear())
    const selectedMonth = ref(new Date().getMonth() + 1)
    const showFilters = ref(false)
    const isMobile = ref(false)
    const expandedCategories = ref({})
    const sortOrder = ref('desc')
    const categoryColors = ref({})
    const loading = ref(false)

    let loadRequestId = 0

    const previousMonthStats = ref(null)
    const sameMonthLastYearStats = ref(null)
    const dailyStatistics = ref([])

    const isDarkTheme = ref(document.documentElement.getAttribute('data-theme') === 'dark')

    // Модалка
    const showCategoryModal = ref(false)
    const modalCategory = ref(null)
    const modalParentCategoryName = ref('')
    const modalTransactions = ref([])
    const modalLoading = ref(false)
    const modalError = ref('')
    const modalCurrentPage = ref(1)
    const modalPageSize = ref(20)
    const modalTotalPages = ref(1)
    const modalTotalItems = ref(0)

    const modalTotalSum = computed(() => modalTransactions.value.reduce((sum, t) => sum + (parseFloat(t.amount) || 0), 0))

    const years = computed(() => {
      const currentYear = new Date().getFullYear()
      return Array.from({ length: 5 }, (_, i) => currentYear - i)
    })
    const months = ['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']
    const colorPalette = ['#10b981', '#ef4444', '#3b82f6', '#f59e0b', '#8b5cf6', '#ec4899', '#06b6d4', '#84cc16', '#f97316', '#6366f1']

    const isCurrentMonth = computed(() => {
      const now = new Date()
      return selectedYear.value === now.getFullYear() && selectedMonth.value === now.getMonth() + 1
    })

    const periodHint = computed(() => {
      const now = new Date()
      const diff = (now.getFullYear() - selectedYear.value) * 12 + (now.getMonth() + 1 - selectedMonth.value)
      if (diff === 0) return 'текущий месяц'
      if (diff === 1) return 'прошлый месяц'
      if (diff < 12) return `${diff} мес. назад`
      const y = Math.floor(diff / 12)
      const m = diff % 12
      return m > 0 ? `${y} г. ${m} мес. назад` : `${y} г. назад`
    })

    const shiftMonth = (delta) => {
      let m = selectedMonth.value + delta
      let y = selectedYear.value
      if (m < 1)  { m = 12; y-- }
      if (m > 12) { m = 1;  y++ }
      selectedMonth.value = m
      selectedYear.value = y
    }

    const averageAmount = computed(() => transactionCount.value === 0 ? 0 : totalAmount.value / transactionCount.value)

    const maxMonthAmount = computed(() => monthlyAnalytics.value.length === 0 ? 0 : Math.max(...monthlyAnalytics.value.map(item => parseFloat(item.total_amount))))
    const maxMonthName = computed(() => {
      if (monthlyAnalytics.value.length === 0) return ''
      const maxItem = monthlyAnalytics.value.reduce((max, item) => parseFloat(item.total_amount) > parseFloat(max.total_amount) ? item : max, monthlyAnalytics.value[0])
      return `${maxItem.month_name} ${maxItem.year}`
    })
    const minMonthAmount = computed(() => monthlyAnalytics.value.length === 0 ? 0 : Math.min(...monthlyAnalytics.value.map(item => parseFloat(item.total_amount))))
    const minMonthName = computed(() => {
      if (monthlyAnalytics.value.length === 0) return ''
      const minItem = monthlyAnalytics.value.reduce((min, item) => parseFloat(item.total_amount) < parseFloat(min.total_amount) ? item : min, monthlyAnalytics.value[0])
      return `${minItem.month_name} ${minItem.year}`
    })

    const averageMonthlyAmount = computed(() => {
      if (monthlyAnalytics.value.length === 0) return 0
      const sum = monthlyAnalytics.value.reduce((s, item) => s + parseFloat(item.total_amount), 0)
      return sum / monthlyAnalytics.value.length
    })
    const medianMonthlyAmount = computed(() => {
      if (monthlyAnalytics.value.length === 0) return 0
      const amounts = [...monthlyAnalytics.value].map(item => parseFloat(item.total_amount)).sort((a, b) => a - b)
      const mid = Math.floor(amounts.length / 2)
      return amounts.length % 2 === 0 ? (amounts[mid - 1] + amounts[mid]) / 2 : amounts[mid]
    })
    const standardDeviation = computed(() => {
      if (monthlyAnalytics.value.length < 2) return 0
      const mean = averageMonthlyAmount.value
      const squaredDiffs = monthlyAnalytics.value.map(item => Math.pow(parseFloat(item.total_amount) - mean, 2))
      const variance = squaredDiffs.reduce((sum, val) => sum + val, 0) / monthlyAnalytics.value.length
      return Math.sqrt(variance)
    })
    const coefficientOfVariation = computed(() => averageMonthlyAmount.value === 0 ? 0 : (standardDeviation.value / averageMonthlyAmount.value) * 100)

    const monthComparison = computed(() => {
      const cur = totalAmount.value
      if (!previousMonthStats.value) return { absolute: 0, percent: 0, previous: 0 }
      const prev = parseFloat(previousMonthStats.value.total_amount) || 0
      return { absolute: cur - prev, percent: prev === 0 ? (cur > 0 ? 100 : 0) : ((cur - prev) / prev) * 100, previous: prev }
    })

    const yearComparison = computed(() => {
      const cur = totalAmount.value
      if (!sameMonthLastYearStats.value) return { absolute: 0, percent: 0, previous: 0 }
      const prev = parseFloat(sameMonthLastYearStats.value.total_amount) || 0
      return { absolute: cur - prev, percent: prev === 0 ? (cur > 0 ? 100 : 0) : ((cur - prev) / prev) * 100, previous: prev }
    })

    const hasDailyData = computed(() => {
      if (!Array.isArray(dailyStatistics.value) || dailyStatistics.value.length === 0) return false
      return dailyStatistics.value.some(d => {
        const val = parseFloat(d.total_amount)
        return !isNaN(val) && val > 0
      })
    })

    const getCategoryColor = (categoryId) => categoryColors.value[categoryId] || '#ccc'

    const assignColorsToCategories = () => {
      statistics.value.forEach((category, index) => {
        categoryColors.value[category.id] = colorPalette[index % colorPalette.length]
      })
    }

    const enrichWithTrends = () => {
      const prevMap = {}
      if (previousMonthStats.value?.statistics) {
        previousMonthStats.value.statistics.forEach(c => {
          const total = parseFloat(c.total) || 0
          if (total > 0) prevMap[c.id] = total
        })
      }
      statistics.value.forEach(cat => {
        const prev = prevMap[cat.id]
        const cur = parseFloat(cat.total) || 0
        cat.trend = (prev !== undefined && prev > 0) ? ((cur - prev) / prev) * 100 : undefined
      })
    }

    const getMonthPercentOfMax = (amount) => maxMonthAmount.value === 0 ? 0 : ((parseFloat(amount) / maxMonthAmount.value) * 100).toFixed(1)
    const getPercentage = (total) => totalAmount.value === 0 ? 0 : ((parseFloat(total) / totalAmount.value) * 100).toFixed(1)
    const getSubPercentage = (parentTotal, childTotal) => parseFloat(parentTotal) === 0 ? 0 : ((parseFloat(childTotal) / parseFloat(parentTotal)) * 100).toFixed(1)

    const getTrendClass = (item) => {
      if (item.change_vs_prev_percent > 0) return currentType.value === 'income' ? 'text-success' : 'text-danger'
      if (item.change_vs_prev_percent < 0) return currentType.value === 'income' ? 'text-danger' : 'text-success'
      return ''
    }

    const getTrendBadgeClass = (item) => {
      if (item.change_vs_prev_percent > 0) return 'trend-up'
      if (item.change_vs_prev_percent < 0) return 'trend-down'
      return 'trend-neutral'
    }

    const getDeltaClass = (percent) => {
      if (percent > 0) return currentType.value === 'income' ? 'text-success' : 'text-danger'
      if (percent < 0) return currentType.value === 'income' ? 'text-danger' : 'text-success'
      return ''
    }

    const getDeltaColor = (percent) => {
      if (percent > 0) return currentType.value === 'income' ? 'var(--secondary-color)' : 'var(--danger-color)'
      if (percent < 0) return currentType.value === 'income' ? 'var(--danger-color)' : 'var(--secondary-color)'
      return 'var(--gray-color)'
    }

    const formatDelta = (percent) => (!percent || percent === 0) ? '—' : (percent > 0 ? '+' : '') + percent.toFixed(1) + '%'
    const formatDeltaAbs = (value) => (!value || value === 0) ? '—' : (value > 0 ? '+' : '−') + formatCurrency(Math.abs(value))

    const formatCurrency = (value) => {
      if (!value && value !== 0) return '0 ₽'
      const numValue = parseFloat(value)
      if (isNaN(numValue)) return '0 ₽'
      return new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB', minimumFractionDigits: 0, maximumFractionDigits: 0 }).format(numValue)
    }

    const formatShortCurrency = (value) => {
      const v = parseFloat(value) || 0
      if (Math.abs(v) >= 1000000) return (v / 1000000).toFixed(1) + 'M'
      if (Math.abs(v) >= 1000) return Math.round(v / 1000) + 'k'
      return Math.round(v).toString()
    }

    const formatDateOnly = (date) => {
      const year = date.getFullYear()
      const month = String(date.getMonth() + 1).padStart(2, '0')
      const day = String(date.getDate()).padStart(2, '0')
      return `${year}-${month}-${day}`
    }

    const formatModalDate = (dateString) => {
      if (!dateString) return ''
      const d = new Date(dateString)
      if (isNaN(d.getTime())) return ''
      return d.toLocaleString('ru-RU', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' })
    }

    const sortCategories = (order) => {
      sortOrder.value = order
      const sorted = [...statistics.value]
      sorted.sort((a, b) => sortOrder.value === 'desc' ? parseFloat(b.total) - parseFloat(a.total) : parseFloat(a.total) - parseFloat(b.total))
      sortedStatistics.value = sorted
    }

    const sortedChildren = (children) => [...children].sort((a, b) => parseFloat(b.total) - parseFloat(a.total))

    const toggleCategory = (categoryId) => {
      expandedCategories.value[categoryId] = !expandedCategories.value[categoryId]
      expandedCategories.value = { ...expandedCategories.value }
    }

    const getCanvasColors = () => ({
      stroke: isDarkTheme.value ? '#252936' : '#ffffff',
      text: isDarkTheme.value ? '#9ca3af' : '#666666',
      grid: isDarkTheme.value ? '#374151' : '#ccc'
    })

    const drawDailyChart = () => {
      const canvas = document.getElementById('dailyChartCanvas')
      if (!canvas) return
      const ctx = canvas.getContext('2d')
      const container = canvas.parentElement
      const width = container ? container.clientWidth : 600
      if (width < 50) return

      const height = 200
      const dpr = window.devicePixelRatio || 1
      canvas.width = width * dpr
      canvas.height = height * dpr
      canvas.style.width = `${width}px`
      canvas.style.height = `${height}px`
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
      ctx.clearRect(0, 0, width, height)

      const daysInMonth = new Date(selectedYear.value, selectedMonth.value, 0).getDate()
      const dailyMap = {}
      dailyStatistics.value.forEach(d => { if (d.day) dailyMap[d.day] = parseFloat(d.total_amount) || 0 })

      const data = []
      for (let day = 1; day <= daysInMonth; day++) data.push(dailyMap[day] || 0)

      const maxValue = Math.max(...data, 1)
      const padding = { top: 16, right: 12, bottom: 28, left: 44 }
      const chartWidth = width - padding.left - padding.right
      const chartHeight = height - padding.top - padding.bottom
      const colors = getCanvasColors()

      ctx.strokeStyle = isDarkTheme.value ? '#374151' : '#e5e7eb'
      ctx.lineWidth = 1
      ctx.beginPath()
      ctx.moveTo(padding.left, padding.top)
      ctx.lineTo(padding.left, height - padding.bottom)
      ctx.lineTo(width - padding.right, height - padding.bottom)
      ctx.stroke()

      ctx.fillStyle = colors.text
      ctx.font = '10px Arial'
      ctx.textAlign = 'right'
      for (let i = 0; i <= 3; i++) {
        const value = (maxValue / 3) * i
        const y = height - padding.bottom - (i / 3) * chartHeight
        ctx.fillText(formatShortCurrency(value), padding.left - 6, y + 3)
      }

      const barWidth = chartWidth / daysInMonth
      const gap = Math.max(1, barWidth * 0.3)
      data.forEach((value, i) => {
        const barHeight = (value / maxValue) * chartHeight
        const x = padding.left + i * barWidth + gap / 2
        const y = height - padding.bottom - barHeight
        const w = Math.max(1, barWidth - gap)

        if (value > 0) {
          ctx.fillStyle = currentType.value === 'income' ? '#10b981' : '#ef4444'
          const radius = Math.min(3, w / 2)
          ctx.beginPath()
          ctx.moveTo(x, y + barHeight)
          ctx.lineTo(x, y + radius)
          ctx.quadraticCurveTo(x, y, x + radius, y)
          ctx.lineTo(x + w - radius, y)
          ctx.quadraticCurveTo(x + w, y, x + w, y + radius)
          ctx.lineTo(x + w, y + barHeight)
          ctx.fill()
        } else {
          ctx.fillStyle = isDarkTheme.value ? '#374151' : '#e5e7eb'
          ctx.fillRect(x, height - padding.bottom - 2, w, 2)
        }
      })

      ctx.fillStyle = colors.text
      ctx.font = '10px Arial'
      ctx.textAlign = 'center'
      const step = daysInMonth <= 10 ? 1 : 5
      for (let day = 1; day <= daysInMonth; day += step) {
        const x = padding.left + (day - 0.5) * barWidth
        ctx.fillText(day, x, height - padding.bottom + 14)
      }
    }

    const drawYearChart = () => {
      const canvas = document.getElementById('chartCanvas')
      if (!canvas) return
      const ctx = canvas.getContext('2d')
      ctx.clearRect(0, 0, canvas.width, canvas.height)
      if (monthlyAnalytics.value.length === 0) return

      const width = canvas.width
      const height = canvas.height
      const padding = isMobile.value ? 50 : 60
      const chartWidth = width - 2 * padding
      const chartHeight = height - 2 * padding
      const maxValue = Math.max(...monthlyAnalytics.value.map(item => parseFloat(item.total_amount)), 0)
      const colors = getCanvasColors()

      ctx.beginPath()
      ctx.strokeStyle = colors.grid
      ctx.lineWidth = 1
      ctx.moveTo(padding, padding)
      ctx.lineTo(padding, height - padding)
      ctx.moveTo(padding, height - padding)
      ctx.lineTo(width - padding, height - padding)
      ctx.stroke()

      ctx.fillStyle = colors.text
      ctx.font = isMobile.value ? '10px Arial' : '12px Arial'
      for (let i = 0; i <= 5; i++) {
        const value = (maxValue / 5) * i
        const y = height - padding - (i / 5) * chartHeight
        ctx.fillText(formatCurrency(value), 10, y + 4)
      }

      const step = chartWidth / (monthlyAnalytics.value.length - 1)
      ctx.beginPath()
      ctx.strokeStyle = currentType.value === 'income' ? '#10b981' : '#ef4444'
      ctx.lineWidth = isMobile.value ? 2 : 3

      monthlyAnalytics.value.forEach((item, index) => {
        const x = padding + index * step
        const y = height - padding - (parseFloat(item.total_amount) / maxValue) * chartHeight
        if (index === 0) ctx.moveTo(x, y)
        else ctx.lineTo(x, y)
      })
      ctx.stroke()

      monthlyAnalytics.value.forEach((item, index) => {
        const x = padding + index * step
        const y = height - padding - (parseFloat(item.total_amount) / maxValue) * chartHeight
        ctx.beginPath()
        ctx.fillStyle = currentType.value === 'income' ? '#10b981' : '#ef4444'
        ctx.arc(x, y, isMobile.value ? 4 : 6, 0, 2 * Math.PI)
        ctx.fill()

        ctx.beginPath()
        ctx.fillStyle = isDarkTheme.value ? '#252936' : '#ffffff'
        ctx.arc(x, y, isMobile.value ? 2 : 3, 0, 2 * Math.PI)
        ctx.fill()

        ctx.fillStyle = colors.text
        ctx.font = isMobile.value ? '10px Arial' : '12px Arial'
        ctx.fillText(item.month_name.substring(0, 3), x - (isMobile.value ? 10 : 15), height - padding + (isMobile.value ? 15 : 20))
      })
    }

    const redrawAllCharts = () => {
      setTimeout(() => {
        if (selectedPeriod.value === 'month') {
          if (hasDailyData.value) drawDailyChart()
        } else {
          if (monthlyAnalytics.value.length > 0) drawYearChart()
        }
      }, 100)
    }

    const resetMonthState = () => {
      totalAmount.value = 0
      statistics.value = []
      sortedStatistics.value = []
      transactionCount.value = 0
      previousMonthStats.value = null
      sameMonthLastYearStats.value = null
      dailyStatistics.value = []
    }

    const loadMonthData = async (myId) => {
      const curMonth = selectedMonth.value
      const curYear = selectedYear.value
      const curType = currentType.value
      const prevMonth = curMonth === 1 ? 12 : curMonth - 1
      const prevYear = curMonth === 1 ? curYear - 1 : curYear

      let current
      try {
        current = await apiService.getMonthStatistics(curMonth, curYear, curType)
      } catch (err) {
        if (myId === loadRequestId) { resetMonthState(); await nextTick(); redrawAllCharts(); }
        return
      }

      if (myId !== loadRequestId) return

      const [previous, lastYear, dailyRaw] = await Promise.all([
        apiService.getMonthStatistics(prevMonth, prevYear, curType).catch(() => null),
        apiService.getMonthStatistics(curMonth, curYear - 1, curType).catch(() => null),
        apiService.getDailyStatistics(curMonth, curYear, curType).catch(() => null)
      ])

      if (myId !== loadRequestId) return

      totalAmount.value = parseFloat(current.total_amount) || 0
      statistics.value = current.statistics || []
      previousMonthStats.value = previous
      sameMonthLastYearStats.value = lastYear

      dailyStatistics.value = dailyRaw?.results || (Array.isArray(dailyRaw) ? dailyRaw : [])

      let count = 0
      if (typeof current.transaction_count === 'number') count = current.transaction_count
      else if (typeof current.count === 'number') count = current.count
      if (!count) count = statistics.value.reduce((s, c) => s + (c.transaction_count || 0), 0)
      if (!count && dailyStatistics.value.length) count = dailyStatistics.value.reduce((s, d) => s + (d.transaction_count || 0), 0)

      if (!count && totalAmount.value > 0) {
        try {
          const firstDay = new Date(curYear, curMonth - 1, 1)
          const lastDay = new Date(curYear, curMonth, 0)
          const resp = await apiService.getTransactions({
            page: 1, page_size: 1, type: curType,
            create_at_after: formatDateOnly(firstDay),
            create_at_before: formatDateOnly(lastDay)
          })
          count = resp.count || 0
        } catch (e) { /* ignore */ }
      }

      if (myId === loadRequestId) transactionCount.value = count

      assignColorsToCategories()
      enrichWithTrends()
      sortCategories(sortOrder.value)

      const newExpanded = {}
      statistics.value.forEach(cat => { newExpanded[cat.id] = false })
      expandedCategories.value = newExpanded

      if (myId !== loadRequestId) return
      await nextTick()
      redrawAllCharts()
    }

    const loadYearData = async (myId) => {
      let yearlyData
      try {
        yearlyData = await apiService.getMonthlyAnalytics(selectedYear.value, currentType.value)
      } catch (err) {
        if (myId === loadRequestId) {
          monthlyAnalytics.value = []
          totalAmount.value = 0
          transactionCount.value = 0
        }
        return
      }
      if (myId !== loadRequestId) return

      monthlyAnalytics.value = yearlyData.results || []
      totalAmount.value = monthlyAnalytics.value.reduce((sum, item) => sum + parseFloat(item.total_amount), 0)
      transactionCount.value = monthlyAnalytics.value.reduce((sum, item) => sum + item.transaction_count, 0)
      statistics.value = []
      sortedStatistics.value = []
      previousMonthStats.value = null
      sameMonthLastYearStats.value = null
      dailyStatistics.value = []

      await nextTick()
      redrawAllCharts()
    }

    const loadStatistics = async () => {
      const myId = ++loadRequestId
      loading.value = true
      try {
        if (selectedPeriod.value === 'month') await loadMonthData(myId)
        else await loadYearData(myId)
      } catch (error) {
        console.error('[stats] load error', error)
      } finally {
        if (myId === loadRequestId) loading.value = false
      }
    }

    // Модалка
    const openCategoryTransactions = async (category, parentName = '') => {
      if (!category) return
      modalCategory.value = category
      modalParentCategoryName.value = parentName
      modalCurrentPage.value = 1
      showCategoryModal.value = true
      await loadCategoryTransactions()
    }

    const loadCategoryTransactions = async () => {
      if (!modalCategory.value) return
      modalLoading.value = true
      modalError.value = ''

      try {
        const year = selectedYear.value
        const month = selectedMonth.value
        const firstDay = new Date(year, month - 1, 1)
        const lastDay = new Date(year, month, 0)

        const params = {
          page: modalCurrentPage.value,
          page_size: modalPageSize.value,
          type: currentType.value,
          create_at_after: formatDateOnly(firstDay),
          create_at_before: formatDateOnly(lastDay)
        }

        if (modalCategory.value.id === 0) params.category_isnull = 'true'
        else params.category_id = modalCategory.value.id

        const response = await apiService.getTransactions(params)
        modalTransactions.value = response.results || []
        modalTotalItems.value = response.count || 0
        modalTotalPages.value = Math.max(1, Math.ceil(modalTotalItems.value / modalPageSize.value))
      } catch (error) {
        modalError.value = 'Не удалось загрузить транзакции. Проверьте соединение.'
        modalTransactions.value = []
        modalTotalItems.value = 0
        modalTotalPages.value = 1
      } finally {
        modalLoading.value = false
      }
    }

    const closeCategoryModal = () => {
      showCategoryModal.value = false
      modalCategory.value = null
      modalParentCategoryName.value = ''
      modalTransactions.value = []
      modalCurrentPage.value = 1
      modalTotalPages.value = 1
      modalTotalItems.value = 0
      modalError.value = ''
    }

    const modalPrevPage = () => {
      if (modalCurrentPage.value > 1) { modalCurrentPage.value--; loadCategoryTransactions() }
    }

    const modalNextPage = () => {
      if (modalCurrentPage.value < modalTotalPages.value) { modalCurrentPage.value++; loadCategoryTransactions() }
    }

    const checkScreenSize = () => {
      isMobile.value = window.innerWidth <= 768
    }

    const handleResize = () => {
      checkScreenSize()
      redrawAllCharts()
    }

    const themeObserver = new MutationObserver((mutations) => {
      mutations.forEach((mutation) => {
        if (mutation.attributeName === 'data-theme') {
          isDarkTheme.value = document.documentElement.getAttribute('data-theme') === 'dark'
          redrawAllCharts()
        }
      })
    })

    onMounted(() => {
      checkScreenSize()
      loadStatistics()
      window.addEventListener('resize', handleResize)
      themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] })
    })

    onUnmounted(() => {
      window.removeEventListener('resize', handleResize)
      themeObserver.disconnect()
    })

    watch([currentType, selectedPeriod, selectedYear, selectedMonth], () => loadStatistics())

    return {
      statistics, sortedStatistics, monthlyAnalytics, totalAmount, transactionCount, currentType,
      selectedPeriod, selectedYear, selectedMonth, years, months, averageAmount, showFilters, isMobile,
      expandedCategories, sortOrder, maxMonthAmount, maxMonthName, minMonthAmount, minMonthName,
      averageMonthlyAmount, medianMonthlyAmount, standardDeviation, coefficientOfVariation, loading,
      previousMonthStats, sameMonthLastYearStats, dailyStatistics, monthComparison, yearComparison, hasDailyData,
      isCurrentMonth, periodHint, shiftMonth, loadStatistics, toggleCategory, sortCategories, sortedChildren,
      getPercentage, getSubPercentage, getMonthPercentOfMax, getTrendClass, getTrendBadgeClass, getDeltaClass, getDeltaColor,
      formatCurrency, formatDelta, formatDeltaAbs, getCategoryColor,
      showCategoryModal, modalCategory, modalParentCategoryName, modalTransactions, modalLoading, modalError, modalTotalSum,
      modalCurrentPage, modalTotalPages, modalTotalItems, openCategoryTransactions, closeCategoryModal, modalPrevPage, modalNextPage,
      formatModalDate
    }
  }
}
</script>

<style scoped>
/* --- Базовые стили --- */
.statistics-page { max-width: 1400px; margin: 0 auto; padding: 1rem; padding-bottom: 90px; min-height: 100vh; overflow-x: hidden; box-sizing: border-box; width: 100%; }
.statistics-page.is-loading .stats-grid { opacity: 0.6; }
.page-header { padding: 0.5rem 0 1.5rem; text-align: center; }
.page-title { font-size: 1.75rem; font-weight: 800; margin: 0; color: var(--dark-color); letter-spacing: -0.5px; }

/* Эффекты */
.hover-lift { transition: transform 0.25s ease, box-shadow 0.25s ease; }
.hover-lift:hover { transform: translateY(-3px); box-shadow: 0 10px 25px rgba(0, 0, 0, 0.08); }
.hover-lift:active { transform: translateY(-1px) scale(0.99); }

/* Карточки */
.card { background: var(--white); border-radius: 16px; box-shadow: 0 4px 15px rgba(0, 0, 0, 0.03); margin-bottom: 1.5rem; overflow: hidden; border: 1px solid var(--light-color); box-sizing: border-box; }
.card-header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.75rem; padding: 1.25rem 1.5rem; border-bottom: 1px solid var(--light-color); background: var(--white); }
.card-title { font-size: 1.15rem; font-weight: 700; margin: 0; color: var(--dark-color); display: flex; align-items: center; gap: 0.5rem; }

/* Навигация по месяцам */
.period-nav-card { padding: 1rem 1.5rem; }
.period-nav { display: flex; align-items: center; justify-content: space-between; gap: 1rem; }
.nav-arrow { background: var(--light-color); border: none; border-radius: 12px; color: var(--dark-color); width: 48px; height: 48px; display: flex; align-items: center; justify-content: center; cursor: pointer; transition: all 0.2s; flex-shrink: 0; font-size: 1.1rem; }
.nav-arrow:hover:not(:disabled) { background: var(--primary-color); color: #fff; }
.nav-arrow:disabled { opacity: 0.4; cursor: not-allowed; }
.period-label { display: flex; flex-direction: column; align-items: center; line-height: 1.3; text-align: center; }
.period-label strong { font-size: 1.25rem; color: var(--dark-color); }
.period-hint { font-size: 0.85rem; color: var(--gray-color); font-weight: 500; }

/* Фильтры */
.filters-header { display: flex; justify-content: space-between; align-items: center; padding: 1.25rem 1.5rem; cursor: pointer; background: var(--light-color); border-radius: 16px; }
.filters-title { font-size: 1.05rem; font-weight: 600; margin: 0; display: flex; align-items: center; gap: 0.5rem; }
.filters-body { padding: 1.5rem; background: var(--white); border-top: 1px solid var(--light-color); }
.filters-hidden { display: none; }
.filters-grid { display: grid; grid-template-columns: 1fr; gap: 1.25rem; }
.filter-label { font-size: 0.9rem; font-weight: 600; color: var(--gray-color); margin-bottom: 0.4rem; display: block; }
.form-control { padding: 0.75rem 1rem; border: 2px solid var(--light-color); border-radius: 12px; font-size: 1rem; background: var(--white); color: var(--dark-color); width: 100%; outline: none; box-sizing: border-box; }

/* СЕТКА СТАТИСТИКИ */
.stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1.5rem; margin-bottom: 1.5rem; }
.stat-card { background: var(--white); border-radius: 16px; padding: 1.5rem; text-align: center; border: 1px solid var(--light-color); box-shadow: 0 4px 15px rgba(0, 0, 0, 0.02); display: flex; flex-direction: column; justify-content: center; }
.stat-card.stat-main { grid-column: auto; }
.stat-card-title { font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px; color: var(--gray-color); margin-bottom: 0.75rem; font-weight: 700; }
.stat-card-value { font-size: 2rem; font-weight: 800; color: var(--dark-color); }
.stat-card-subtitle { font-size: 0.85rem; color: var(--gray-color); margin-top: 0.5rem; font-weight: 500; }
.stat-compare .stat-card-value { font-size: 1.75rem; }
.text-success { color: var(--secondary-color) !important; }
.text-danger { color: var(--danger-color) !important; }

/* СПИСОК КАТЕГОРИЙ */
.categories-list { display: flex; flex-direction: column; gap: 1rem; padding: 1.5rem; }
.category-item { background: var(--white); border-radius: 16px; padding: 1.25rem; border: 1px solid var(--light-color); display: flex; flex-direction: column; gap: 1rem; }
.category-item.is-expanded { border-color: var(--primary-color); box-shadow: 0 4px 15px rgba(99, 102, 241, 0.1); }
.category-header { display: flex; justify-content: space-between; align-items: center; gap: 1rem; width: 100%; }
.category-left { display: flex; align-items: center; gap: 0.75rem; flex: 1; min-width: 0; }
.category-right { display: flex; align-items: center; gap: 1rem; flex-shrink: 0; }
.expand-icon-btn { background: var(--light-color); border: none; cursor: pointer; width: 32px; height: 32px; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: var(--gray-color); font-size: 0.8rem; flex-shrink: 0; transition: all 0.2s; }
.expand-icon-btn:hover { background: var(--primary-color); color: white; }
.expand-icon-placeholder { width: 32px; height: 32px; flex-shrink: 0; }
.category-dot { width: 14px; height: 14px; border-radius: 50%; flex-shrink: 0; }
.category-name-text { font-weight: 700; font-size: 1.05rem; color: var(--dark-color); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: pointer; transition: color 0.2s; }
.category-name-text:hover { color: var(--primary-color); text-decoration: underline; }
.category-total { font-weight: 800; font-size: 1.15rem; color: var(--dark-color); white-space: nowrap; cursor: pointer; transition: color 0.2s; display: flex; align-items: center; gap: 4px; }
.category-total:hover { color: var(--primary-color); }
.category-percent { font-size: 0.9rem; font-weight: 700; color: var(--gray-color); background: var(--light-color); padding: 0.25rem 0.75rem; border-radius: 8px; white-space: nowrap; }

/* Прогресс-бары */
.progress-wrapper { width: 100%; margin-top: 0.5rem; }
.progress-bar { height: 8px; background: var(--light-color); border-radius: 99px; overflow: hidden; width: 100%; }
.progress-fill { height: 100%; border-radius: 99px; }
.progress-income { background: linear-gradient(90deg, #10b981, #34d399); }
.progress-expense { background: linear-gradient(90deg, #ef4444, #f87171); }
.progress-subcategory { background: linear-gradient(90deg, #60a5fa, #93c5fd); opacity: 0.9; }

/* Подкатегории */
.subcategories { display: flex; flex-direction: column; gap: 1rem; padding-left: 1.5rem; margin-left: 0.5rem; border-left: 2px solid var(--light-color); padding-top: 0.5rem; padding-bottom: 0.5rem; }
.subcategory-item { display: flex; flex-direction: column; gap: 0.5rem; cursor: pointer; transition: background 0.2s; border-radius: 8px; padding: 0.25rem; }
.subcategory-item:hover { background: var(--light-color); }
.subcategory-header { display: flex; justify-content: space-between; align-items: center; gap: 0.5rem; }
.subcategory-left { display: flex; align-items: center; gap: 0.5rem; font-size: 0.85rem; color: var(--gray-color); flex: 1; min-width: 0; }
.subcategory-name { font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.subcategory-right { display: flex; align-items: center; gap: 0.75rem; flex-shrink: 0; }
.subcategory-total { font-weight: 700; font-size: 0.9rem; color: var(--dark-color); white-space: nowrap; }
.subcategory-percent { font-size: 0.8rem; color: var(--gray-color); font-weight: 600; white-space: nowrap; }
.subcategory-progress { height: 6px; }

/* Сравнение */
.comparison-section { display: flex; align-items: stretch; flex-wrap: wrap; gap: 1rem; padding: 1.5rem; background: var(--light-color); }
.comparison-item { flex: 1; min-width: 140px; padding: 1.25rem; background: var(--white); border: 1px solid var(--light-color); border-radius: 12px; text-align: center; }
.comparison-label { font-size: 0.85rem; font-weight: 600; color: var(--gray-color); margin-bottom: 0.5rem; }
.comparison-value { font-weight: 800; font-size: 1.25rem; color: var(--dark-color); }
.comparison-arrow { display: flex; align-items: center; justify-content: center; font-size: 1.25rem; }
.comparison-change { flex: 1; min-width: 140px; padding: 1.25rem; background: var(--white); border: 1px solid var(--light-color); border-radius: 12px; text-align: center; font-weight: 800; display: flex; flex-direction: column; justify-content: center; }
.comparison-change-percent { font-size: 1.25rem; }
.comparison-change-abs { font-size: 0.85rem; color: var(--gray-color); margin-top: 0.5rem; }

/* ============================================================
   ВОССТАНОВЛЕННЫЕ СТИЛИ ДЛЯ ГОДОВОЙ ТАБЛИЦЫ И КАРТОЧЕК
   ============================================================ */
.desktop-table-wrapper { display: none; padding: 1.5rem; overflow-x: auto; }
.analytics-table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
.analytics-table th { text-align: left; padding: 1rem; background: var(--light-color); color: var(--gray-color); font-weight: 700; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.5px; }
.analytics-table th:first-child { border-top-left-radius: 12px; border-bottom-left-radius: 12px; }
.analytics-table th:last-child { border-top-right-radius: 12px; border-bottom-right-radius: 12px; }
.analytics-table td { padding: 1rem; border-bottom: 1px solid var(--light-color); color: var(--dark-color); }
.analytics-table tr:last-child td { border-bottom: none; }
.table-month-cell { display: flex; align-items: center; flex-wrap: wrap; gap: 0.5rem; }
.table-progress { display: flex; align-items: center; gap: 0.75rem; min-width: 120px; }
.table-progress .progress-bar { flex: 1; height: 24px; }
.table-progress-value { font-size: 0.75rem; font-weight: 700; color: var(--gray-color); min-width: 40px; text-align: right; }

.mobile-months-grid { display: grid; grid-template-columns: 1fr; gap: 1rem; padding: 1.5rem; }
.mobile-month-card { background: var(--white); border-radius: 16px; padding: 1.25rem; border: 1px solid var(--light-color); box-shadow: 0 4px 15px rgba(0,0,0,0.02); }
.mobile-month-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; padding-bottom: 0.75rem; border-bottom: 1px solid var(--light-color); }
.mobile-month-name { display: flex; align-items: center; gap: 0.5rem; }
.month-name-text { font-weight: 700; font-size: 1.05rem; color: var(--dark-color); }
.mobile-month-amount { font-size: 1.15rem; font-weight: 800; }
.mobile-stats-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem; margin-bottom: 1rem; }
.mobile-stat { background: var(--light-color); padding: 0.75rem; border-radius: 10px; text-align: center; }
.mobile-stat-label { font-size: 0.75rem; color: var(--gray-color); margin-bottom: 0.25rem; font-weight: 600; }
.mobile-stat-value { font-weight: 700; font-size: 0.95rem; color: var(--dark-color); }
.mobile-progress { margin-top: 0.5rem; }
.progress-label {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.75rem;
  color: var(--gray-color);
  margin-bottom: 0.4rem;
  font-weight: 600;
}

.mobile-progress-percent {
  color: var(--dark-color);
  font-weight: 800;
}

.progress-bar.small {
  height: 8px;
  background: var(--light-color);
  border-radius: 99px;
  overflow: hidden;
  width: 100%;
}
.progress-text-small {
  display: none;
}

.year-summary { display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem; padding: 1.5rem; border-top: 1px solid var(--light-color); background: var(--light-color); }
.summary-card { text-align: center; padding: 1rem; background: var(--white); border-radius: 12px; border: 1px solid var(--light-color); box-shadow: 0 2px 8px rgba(0,0,0,0.02); }
.summary-label { font-size: 0.75rem; font-weight: 600; color: var(--gray-color); margin-bottom: 0.35rem; }
.summary-value { font-size: 1rem; font-weight: 800; color: var(--dark-color); }

.chart-section { padding: 1.5rem; overflow-x: auto; background: var(--white); }
.chart-canvas { max-width: 100%; height: auto; }
.chart-note { text-align: center; padding: 1rem; font-size: 0.75rem; font-weight: 500; color: var(--gray-color); border-top: 1px solid var(--light-color); background: var(--light-color); }

/* ============================================================
   СТИЛИ ДЛЯ МОДАЛКИ
   ============================================================ */
.modal-content.modal-wide { max-width: 720px; }
.modal-header { display: flex; justify-content: space-between; align-items: flex-start; padding: 1.5rem; border-bottom: 1px solid var(--light-color); gap: 1rem; }
.modal-header h3 { margin: 0; font-size: 1.2rem; font-weight: 800; color: var(--dark-color); }
.modal-subtitle { margin: 0.35rem 0 0; font-size: 0.85rem; font-weight: 500; color: var(--gray-color); }
.modal-close { background: var(--light-color); border: none; font-size: 1.25rem; cursor: pointer; color: var(--gray-color); width: 36px; height: 36px; display: flex; align-items: center; justify-content: center; border-radius: 50%; transition: all 0.2s; }
.modal-close:hover { background: var(--danger-color); color: #fff; }
.modal-summary { display: flex; flex-wrap: wrap; gap: 1rem; justify-content: space-between; align-items: center; padding: 1rem 1.5rem; background: var(--light-color); border-bottom: 1px solid var(--light-color); font-size: 0.85rem; font-weight: 600; color: var(--gray-color); }
.modal-summary strong { color: var(--dark-color); font-weight: 800; }
.modal-transactions-list { padding: 0.5rem 0; max-height: 400px; overflow-y: auto; }
.modal-transaction-item { display: flex; justify-content: space-between; align-items: center; padding: 1rem 1.5rem; border-bottom: 1px solid var(--light-color); gap: 1rem; transition: background 0.2s; }
.modal-transaction-item:hover { background: var(--light-color); }
.modal-transaction-item:last-child { border-bottom: none; }
.modal-transaction-left { flex: 1; min-width: 0; }
.modal-transaction-date { font-size: 0.8rem; font-weight: 600; color: var(--gray-color); display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.35rem; }
.modal-transaction-meta { font-size: 0.85rem; font-weight: 500; color: var(--gray-color); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.modal-transaction-account { color: var(--gray-color); margin-right: 0.5rem; display: inline-flex; align-items: center; gap: 0.35rem; }
.modal-transaction-comment { color: var(--gray-color); font-style: italic; }
.modal-transaction-amount { font-size: 1.1rem; font-weight: 800; white-space: nowrap; flex-shrink: 0; }
.modal-pagination { display: flex; justify-content: center; align-items: center; gap: 1rem; padding: 1rem 1.5rem; border-top: 1px solid var(--light-color); flex-wrap: nowrap; background: var(--white); }
.modal-pagination .btn { padding: 0.5rem 1rem; font-size: 0.85rem; font-weight: 600; width: auto; border-radius: 10px; }
.modal-page-btn { display: inline-flex; align-items: center; justify-content: center; gap: 0.5rem; white-space: nowrap; }
.modal-pagination-info { font-size: 0.85rem; font-weight: 600; color: var(--gray-color); text-align: center; }
.modal-loading, .modal-error { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 3rem 1.5rem; color: var(--gray-color); gap: 1rem; }
.modal-loading i, .modal-error i { font-size: 2.5rem; }
.modal-error { color: var(--danger-color); }

@media (max-width: 1024px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr); /* Жестко 2 колонки */
    gap: 1rem;
  }
  .stat-card.stat-main {
    grid-column: auto;
  }
  .stat-card { padding: 1.25rem; }
  .stat-card-value { font-size: 1.8rem; }
  .filters-grid { grid-template-columns: repeat(2, 1fr); }

  .desktop-table-wrapper { display: none; }
  .mobile-months-grid { grid-template-columns: repeat(2, 1fr); }
}

/* Десктоп (от 1025px и выше) */
@media (min-width: 1025px) {
  /* Показываем таблицу, скрываем мобильные карточки */
  .desktop-table-wrapper { display: block; }
  .mobile-months-grid { display: none; }
}

/* Телефоны (до 767px) */
@media (max-width: 767px) {
  .statistics-page { padding: 0.75rem 0.75rem 90px; }
  .card { border-radius: 16px; margin-bottom: 1rem; }
  .card-header { padding: 1rem; flex-direction: column; align-items: flex-start; gap: 0.5rem; }

  .stats-grid { grid-template-columns: repeat(2, 1fr); gap: 0.75rem; }
  .stat-card { border-radius: 12px; padding: 1rem 0.5rem; }
  .stat-card-title { font-size: 0.7rem; margin-bottom: 0.5rem; }
  .stat-card-value { font-size: 1.4rem; }
  .stat-card-subtitle { font-size: 0.7rem; }
  .stat-compare .stat-card-value { font-size: 1.3rem; }

  .filters-grid { grid-template-columns: 1fr; }

  /* Категории */
  .categories-list { padding: 0.5rem; gap: 0.75rem; }
  .category-item { padding: 1rem; gap: 0.75rem; }
  .category-header { flex-direction: column; align-items: stretch; gap: 0.75rem; }
  .category-left { width: 100%; }
  .category-right { width: 100%; justify-content: space-between; padding-top: 0.5rem; border-top: 1px dashed var(--light-color); }

  .subcategories { padding-left: 0.75rem; margin-left: 0.25rem; gap: 0.75rem; }
  .subcategory-header { flex-direction: column; align-items: stretch; gap: 0.25rem; }
  .subcategory-right { justify-content: space-between; width: 100%; }

  /* Сравнение */
  .comparison-section { flex-direction: column; padding: 1rem; }
  .comparison-arrow { transform: rotate(90deg); padding: 0.5rem 0; }

  .mobile-months-grid { grid-template-columns: 1fr; padding: 0.5rem; }
  .year-summary { padding: 1rem; gap: 0.75rem; }

  /* Модалка на телефонах */
  .modal-transaction-item { flex-direction: column; align-items: stretch; gap: 0.5rem; padding: 1rem; }
  .modal-transaction-amount { align-self: flex-end; }
  .modal-header { padding: 1rem; }
  .modal-summary { padding: 1rem; }
}

@media (max-width: 480px) {
  .card { padding-left: 0.5rem; padding-right: 0.5rem; }
  .statistics-page { padding-left: 0; padding-right: 0; }
}
</style>
