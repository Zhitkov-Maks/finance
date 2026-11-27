<template>
  <div class="history-widget">
    <div class="history-controls">
      <div class="range-buttons">
        <button
          v-for="r in ranges"
          :key="r.v"
          :class="{active: range === r.v}"
          @click="range = r.v"
        >
          {{ r.l }}
        </button>
      </div>
    </div>

    <div class="history-chart-wrapper" ref="wrapperRef">
      <canvas
        ref="canvasRef"
        @mousemove="onPointerMove"
        @mouseleave="onPointerLeave"
        @touchstart="onPointerMove"
        @touchmove="onPointerMove"
        @touchend="onPointerLeave"
      ></canvas>

      <!-- Подсказка (Тултип) -->
      <div
        v-if="tooltip.visible"
        class="history-tooltip"
        :style="{ left: tooltip.x + 'px', top: tooltip.y + 'px' }"
      >
        <div class="tooltip-date">{{ tooltip.date }}</div>
        <div class="tooltip-total">
          <span>Баланс:</span>
          <strong>{{ formatCurrency(tooltip.total) }}</strong>
        </div>
      </div>

      <!-- Заглушка при отсутствии данных -->
      <div v-if="!loading && (!chartData || chartData.length === 0)" class="history-empty">
        <i class="fas fa-chart-line"></i>
        <p>Нет данных за выбранный период</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch, nextTick } from 'vue'
import apiService from '../../services/api.js'

const canvasRef = ref(null)
const wrapperRef = ref(null)
const range = ref(30)
const loading = ref(false)
const ranges = [{ v: 7, l: '7д' }, { v: 30, l: '30д' }, { v: 90, l: '90д' }, { v: 180, l: '180д' }]
const tooltip = ref({ visible: false, x: 0, y: 0, date: '', total: 0 })

let chartData = [] // [{ date, total }]
let resizeObserver = null

const formatCurrency = (v) => new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB', maximumFractionDigits: 0 }).format(v || 0)
const formatCompact = (v) => {
  if (Math.abs(v) >= 1000000) return (v / 1000000).toFixed(1) + 'M'
  if (Math.abs(v) >= 1000) return (v / 1000).toFixed(0) + 'k'
  return v.toString()
}

const loadData = async () => {
  loading.value = true
  try {
    const to = new Date()
    const from = new Date()
    from.setDate(from.getDate() - range.value + 1)
    const dateStr = (d) => `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`

    const res = await apiService.getBalanceHistory(dateStr(from), dateStr(to))

    // Преобразуем данные в удобный формат, защищаясь от пустых значений
    chartData = (res.results || []).map(item => ({
      date: item.date,
      total: parseFloat(item.total) || 0
    }))

    nextTick(drawChart)
  } catch (e) {
    console.error('Ошибка загрузки графика:', e)
    chartData = []
  } finally {
    loading.value = false
  }
}

const drawChart = () => {
  const canvas = canvasRef.value
  const wrapper = wrapperRef.value
  if (!canvas || !wrapper) return

  // Берем реальные размеры контейнера (важно для мобилок при открытии аккордеона)
  const w = wrapper.clientWidth || 300
  const h = 260 // Высота графика
  const dpr = window.devicePixelRatio || 1

  canvas.width = w * dpr
  canvas.height = h * dpr
  canvas.style.width = `${w}px`
  canvas.style.height = `${h}px`

  const ctx = canvas.getContext('2d')
  ctx.scale(dpr, dpr)
  ctx.clearRect(0, 0, w, h)

  if (chartData.length === 0) return

  // Отступы графика
  const pl = 45 // Слева (для подписей Y)
  const pr = 15 // Справа
  const pt = 20 // Сверху
  const pb = 30 // Снизу (для подписей X)

  const chartW = w - pl - pr
  const chartH = h - pt - pb

  // Считаем Min/Max для масштабирования
  const values = chartData.map(d => d.total)
  let minV = Math.min(...values, 0)
  let maxV = Math.max(...values, 1000) // Если всё по нулям, чтобы не было деления на 0
  const rangeV = maxV - minV || 1

  // Чуть расширяем границы, чтобы линия не прилипала к краям
  minV -= rangeV * 0.1
  maxV += rangeV * 0.1

  // Отрисовка сетки и оси Y
  ctx.font = '10px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
  ctx.fillStyle = '#9ca3af'
  ctx.textAlign = 'right'
  ctx.textBaseline = 'middle'
  ctx.strokeStyle = '#e5e7eb'
  ctx.lineWidth = 1

  const ySteps = 4
  for (let i = 0; i <= ySteps; i++) {
    const val = minV + (rangeV * 1.2) * (i / ySteps)
    const y = pt + chartH - (chartH * (i / ySteps))

    // Линия сетки
    ctx.beginPath()
    ctx.moveTo(pl, y)
    ctx.lineTo(w - pr, y)
    ctx.stroke()

    // Подпись Y
    ctx.fillText(formatCompact(val), pl - 8, y)
  }

  // Отрисовка графика
  const xStep = chartW / (chartData.length - 1 || 1)

  // Градиент под линией
  const gradient = ctx.createLinearGradient(0, pt, 0, pt + chartH)
  gradient.addColorStop(0, 'rgba(59, 130, 246, 0.3)')
  gradient.addColorStop(1, 'rgba(59, 130, 246, 0)')

  ctx.beginPath()
  chartData.forEach((p, i) => {
    const x = pl + i * xStep
    const y = pt + chartH - ((p.total - minV) / (rangeV * 1.2) * chartH)
    if (i === 0) ctx.moveTo(x, y)
    else ctx.lineTo(x, y)
  })

  // Заливка градиентом
  ctx.lineTo(pl + chartW, pt + chartH)
  ctx.lineTo(pl, pt + chartH)
  ctx.closePath()
  ctx.fillStyle = gradient
  ctx.fill()

  // Сама линия
  ctx.beginPath()
  ctx.strokeStyle = '#3b82f6'
  ctx.lineWidth = 2.5
  ctx.lineJoin = 'round'
  chartData.forEach((p, i) => {
    const x = pl + i * xStep
    const y = pt + chartH - ((p.total - minV) / (rangeV * 1.2) * chartH)
    if (i === 0) ctx.moveTo(x, y)
    else ctx.lineTo(x, y)
  })
  ctx.stroke()

  // Точки (только если точек не слишком много, чтобы не замыливалось)
  if (chartData.length < 50) {
    chartData.forEach((p, i) => {
      const x = pl + i * xStep
      const y = pt + chartH - ((p.total - minV) / (rangeV * 1.2) * chartH)
      ctx.beginPath()
      ctx.arc(x, y, 3, 0, Math.PI * 2)
      ctx.fillStyle = '#3b82f6'
      ctx.fill()
      ctx.strokeStyle = '#fff'
      ctx.lineWidth = 1.5
      ctx.stroke()
    })
  }

  // Подписи оси X (даты)
  ctx.fillStyle = '#9ca3af'
  ctx.textAlign = 'center'
  ctx.textBaseline = 'top'
  const maxLabels = Math.floor(chartW / 40) // Подпись каждые 40px
  const step = Math.ceil(chartData.length / maxLabels)

  chartData.forEach((p, i) => {
    if (i % step !== 0 && i !== chartData.length - 1) return
    const x = pl + i * xStep
    const dateStr = new Date(p.date).toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit' })
    ctx.fillText(dateStr, x, pt + chartH + 8)
  })
}

const onPointerMove = (e) => {
  if (!chartData || chartData.length === 0 || !canvasRef.value) return

  const canvas = canvasRef.value
  const rect = canvas.getBoundingClientRect()
  const clientX = e.touches ? e.touches[0].clientX : e.clientX
  const x = clientX - rect.left

  const pl = 45
  const pr = 15
  const chartW = rect.width - pl - pr
  const xStep = chartW / (chartData.length - 1 || 1)

  const idx = Math.round((x - pl) / xStep)

  if (idx >= 0 && idx < chartData.length) {
    const point = chartData[idx]

    // Позиция тултипа (чтобы не улетал за края экрана)
    let tipX = pl + idx * xStep
    const tipY = 20 // Привязываем тултип к верху

    // Ограничиваем X, чтобы тултип не вылезал за пределы контейнера
    if (tipX < 80) tipX = 80
    if (tipX > rect.width - 80) tipX = rect.width - 80

    tooltip.value = {
      visible: true,
      x: tipX,
      y: tipY,
      date: new Date(point.date).toLocaleDateString('ru-RU'),
      total: point.total
    }
  }
}

const onPointerLeave = () => {
  tooltip.value.visible = false
}

// Следим за изменением размера контейнера (для мобильного аккордеона)
onMounted(() => {
  loadData()

  if (window.ResizeObserver) {
    resizeObserver = new ResizeObserver(() => {
      // Небольшая задержка, чтобы DOM успел перестроиться
      setTimeout(drawChart, 50)
    })
    if (wrapperRef.value) resizeObserver.observe(wrapperRef.value)
  }
})

onBeforeUnmount(() => {
  if (resizeObserver) resizeObserver.disconnect()
})

watch(range, loadData)
</script>

<style scoped>
.history-widget {
  padding: 1.25rem;
}

.history-controls {
  overflow-x: auto;
  padding-bottom: 0.5rem;
  -webkit-overflow-scrolling: touch;
  scrollbar-width: none;
}
.history-controls::-webkit-scrollbar { display: none; }

.range-buttons {
  display: flex;
  gap: 0.5rem;
  background: var(--light-color);
  padding: 0.25rem;
  border-radius: 8px;
  width: fit-content;
  margin: 0 auto; /* Центрируем на мобилках */
}

.range-buttons button {
  border: none;
  background: transparent;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.85rem;
  color: var(--gray-color);
  white-space: nowrap;
  transition: all 0.2s;
  min-height: 36px;
}

.range-buttons button.active {
  background: var(--white);
  color: var(--primary-color);
  font-weight: 600;
  box-shadow: var(--shadow);
}

.history-chart-wrapper {
  position: relative;
  width: 100%;
  min-height: 260px;
}

canvas {
  display: block;
  cursor: crosshair;
  /* Разрешаем скролл страницы по вертикали, но перехватываем касания по графику */
  touch-action: pan-y;
}

/* Тултип */
.history-tooltip {
  position: absolute;
  background: rgba(17,24,39,0.95);
  color: white;
  padding: 0.5rem 0.75rem;
  border-radius: 8px;
  font-size: 0.75rem;
  transform: translate(-50%, 0);
  pointer-events: none;
  white-space: nowrap;
  box-shadow: 0 4px 12px rgba(0,0,0,0.2);
  z-index: 10;
}

.tooltip-date {
  color: #9ca3af;
  margin-bottom: 0.25rem;
  font-size: 0.7rem;
}

.tooltip-total {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}

/* Заглушка, если нет данных */
.history-empty {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: var(--gray-color);
  font-size: 0.9rem;
}
.history-empty i { font-size: 2rem; margin-bottom: 0.5rem; opacity: 0.5; }

@media (max-width: 768px) {
  .history-widget { padding: 1rem 0.5rem; }
  .history-chart-wrapper { min-height: 240px; }
  canvas { height: 240px !important; }
}
</style>