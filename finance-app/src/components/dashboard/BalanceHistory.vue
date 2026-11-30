<script setup>
import { ref, onMounted, onBeforeUnmount, watch, nextTick } from 'vue'
import apiService from '../../services/api.js'

const canvasRef = ref(null)
const wrapperRef = ref(null)
const range = ref(30)
const loading = ref(false)
const ranges = [{ v: 7, l: '7д' }, { v: 30, l: '30д' }, { v: 90, l: '90д' }, { v: 180, l: '180д' }]
const historyMode = ref('all') // 'all' или 'total'
const visibleAccounts = ref(new Set())
const tooltip = ref({ visible: false, x: 0, y: 0, date: '', rows: [], total: 0 })

let chartData = null // { accounts: [], results: [] }
let resizeObserver = null

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4', '#ec4899', '#84cc16']

const formatCurrency = (val) => new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB', maximumFractionDigits: 0 }).format(val || 0)
const formatCompact = (val) => {
  if (Math.abs(val) >= 1000000) return (val / 1000000).toFixed(1) + 'M'
  if (Math.abs(val) >= 1000) return (val / 1000).toFixed(0) + 'k'
  return val.toString()
}

const loadData = async () => {
  loading.value = true
  try {
    const to = new Date()
    const from = new Date()
    from.setDate(from.getDate() - range.value + 1)
    const dateStr = (d) => `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`

    chartData = await apiService.getBalanceHistory(dateStr(from), dateStr(to))

    // По умолчанию делаем все карты видимыми
    if (chartData && chartData.accounts) {
      visibleAccounts.value = new Set(chartData.accounts.map(a => a.id))
    }
    nextTick(drawChart)
  } catch (e) {
    console.error('Ошибка загрузки графика:', e)
    chartData = null
  } finally {
    loading.value = false
  }
}

const toggleAccount = (id) => {
  const newSet = new Set(visibleAccounts.value)
  if (newSet.has(id)) newSet.delete(id)
  else newSet.add(id)
  visibleAccounts.value = newSet
  drawChart()
}

const drawChart = () => {
  const canvas = canvasRef.value
  const wrapper = wrapperRef.value
  if (!canvas || !wrapper || !chartData || !chartData.results) return

  const w = wrapper.clientWidth || 300
  const h = 300
  const dpr = window.devicePixelRatio || 1

  canvas.width = w * dpr
  canvas.height = h * dpr
  canvas.style.width = `${w}px`
  canvas.style.height = `${h}px`

  const ctx = canvas.getContext('2d')
  ctx.scale(dpr, dpr)
  ctx.clearRect(0, 0, w, h)

  const pl = 45, pr = 15, pt = 20, pb = 30
  const chartW = w - pl - pr
  const chartH = h - pt - pb

  // Собираем данные для отрисовки в зависимости от режима
  const series = []
  if (historyMode.value === 'total') {
    series.push({
      name: 'Итого',
      color: '#111827',
      data: chartData.results.map(r => parseFloat(r.total) || 0),
      isTotal: true
    })
  } else {
    chartData.accounts.forEach((acc, i) => {
      if (!visibleAccounts.value.has(acc.id)) return
      series.push({
        name: acc.name,
        color: COLORS[i % COLORS.length],
        data: chartData.results.map(r => parseFloat(r.accounts[String(acc.id)]) || 0),
        isTotal: false
      })
    })
    series.push({
      name: 'Итого',
      color: '#111827',
      data: chartData.results.map(r => parseFloat(r.total) || 0),
      isTotal: true
    })
  }

  // Считаем Min/Max
  let allValues = series.flatMap(s => s.data)
  let minV = Math.min(...allValues, 0)
  let maxV = Math.max(...allValues, 1000)
  const rangeV = maxV - minV || 1
  minV -= rangeV * 0.1
  maxV += rangeV * 0.1

  // Сетка и ось Y
  ctx.font = '10px sans-serif'
  ctx.fillStyle = '#9ca3af'
  ctx.textAlign = 'right'
  ctx.textBaseline = 'middle'
  ctx.strokeStyle = '#e5e7eb'
  ctx.lineWidth = 1

  for (let i = 0; i <= 4; i++) {
    const val = minV + (rangeV * 1.2) * (i / 4)
    const y = pt + chartH - (chartH * (i / 4))
    ctx.beginPath(); ctx.moveTo(pl, y); ctx.lineTo(w - pr, y); ctx.stroke()
    ctx.fillText(formatCompact(val), pl - 8, y)
  }

  // Рисуем линии
  const xStep = chartW / (chartData.results.length - 1 || 1)

  series.forEach(s => {
    ctx.beginPath()
    ctx.strokeStyle = s.color
    ctx.lineWidth = s.isTotal ? 3 : 2
    ctx.lineJoin = 'round'

    s.data.forEach((val, i) => {
      const x = pl + i * xStep
      const y = pt + chartH - ((val - minV) / (rangeV * 1.2) * chartH)
      if (i === 0) ctx.moveTo(x, y)
      else ctx.lineTo(x, y)
    })
    ctx.stroke()
  })

  // Ось X
  ctx.fillStyle = '#9ca3af'
  ctx.textAlign = 'center'
  ctx.textBaseline = 'top'
  const step = Math.ceil(chartData.results.length / (chartW / 40))
  chartData.results.forEach((p, i) => {
    if (i % step !== 0 && i !== chartData.results.length - 1) return
    const x = pl + i * xStep
    ctx.fillText(new Date(p.date).toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit' }), x, pt + chartH + 8)
  })
}

// Обработка наведения мыши/пальца
const onPointerMove = (e) => {
  if (!chartData || !chartData.results || !canvasRef.value) return
  const canvas = canvasRef.value
  const rect = canvas.getBoundingClientRect()
  const clientX = e.touches ? e.touches[0].clientX : e.clientX
  const x = clientX - rect.left

  const pl = 45, pr = 15
  const chartW = rect.width - pl - pr
  const xStep = chartW / (chartData.results.length - 1 || 1)

  const idx = Math.round((x - pl) / xStep)
  if (idx >= 0 && idx < chartData.results.length) {
    const point = chartData.results[idx]

    // Формируем строки для тултипа
    const rows = []
    if (historyMode.value === 'all') {
      chartData.accounts.forEach((acc, i) => {
        if (!visibleAccounts.value.has(acc.id)) return
        rows.push({
          name: acc.name,
          color: COLORS[i % COLORS.length],
          value: parseFloat(point.accounts[String(acc.id)]) || 0
        })
      })
    }
    rows.push({
      name: 'Итого',
      color: '#111827',
      value: parseFloat(point.total) || 0
    })

    // Позиция тултипа
    let tipX = pl + idx * xStep
    if (tipX < 100) tipX = 100
    if (tipX > rect.width - 100) tipX = rect.width - 100

    tooltip.value = {
      visible: true, x: tipX, y: 20,
      date: new Date(point.date).toLocaleDateString('ru-RU'),
      rows, total: parseFloat(point.total) || 0
    }
  }
}

const onPointerLeave = () => { tooltip.value.visible = false }

onMounted(() => {
  loadData()
  if (window.ResizeObserver) {
    resizeObserver = new ResizeObserver(() => setTimeout(drawChart, 50))
    if (wrapperRef.value) resizeObserver.observe(wrapperRef.value)
  }
})

onBeforeUnmount(() => {
  if (resizeObserver) resizeObserver.disconnect()
})

watch(range, loadData)
watch(historyMode, drawChart)
watch(visibleAccounts, drawChart, { deep: true })
</script>

<template>
  <div class="history-widget">
    <div class="history-controls">
      <div class="range-buttons">
        <button v-for="r in ranges" :key="r.v" :class="{active: range === r.v}" @click="range = r.v">{{ r.l }}</button>
      </div>
      <div class="range-buttons">
        <button :class="{active: historyMode === 'all'}" @click="historyMode = 'all'">Все счета</button>
        <button :class="{active: historyMode === 'total'}" @click="historyMode = 'total'">Только итог</button>
      </div>
    </div>

    <div class="history-chart-wrapper" ref="wrapperRef">
      <canvas
        ref="canvasRef"
        @mousemove="onPointerMove" @mouseleave="onPointerLeave"
        @touchstart="onPointerMove" @touchmove="onPointerMove" @touchend="onPointerLeave"
      ></canvas>

      <!-- Тултип -->
      <div v-if="tooltip.visible" class="history-tooltip" :style="{ left: tooltip.x + 'px', top: tooltip.y + 'px' }">
        <div class="tooltip-date">{{ tooltip.date }}</div>
        <div v-for="row in tooltip.rows" :key="row.name" class="tooltip-row">
          <span class="dot" :style="{ background: row.color }"></span>
          <span class="name">{{ row.name }}</span>
          <span class="val">{{ formatCurrency(row.value) }}</span>
        </div>
      </div>
    </div>

    <!-- Легенда -->
    <div v-if="historyMode === 'all' && chartData?.accounts" class="history-legend">
      <button
        v-for="(acc, i) in chartData.accounts"
        :key="acc.id"
        class="legend-item"
        :class="{ 'is-off': !visibleAccounts.has(acc.id) }"
        @click="toggleAccount(acc.id)"
      >
        <span class="legend-color" :style="{ background: COLORS[i % COLORS.length] }"></span>
        <span class="legend-name">{{ acc.name }}</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.history-widget { padding: 1.25rem; }
.history-controls { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 1rem; justify-content: space-between; }
.range-buttons { display: flex; gap: 0.25rem; background: var(--light-color); padding: 0.25rem; border-radius: 8px; width: fit-content; }
.range-buttons button { border: none; background: transparent; padding: 0.4rem 0.8rem; border-radius: 6px; cursor: pointer; font-size: 0.8rem; color: var(--gray-color); transition: all 0.2s; }
.range-buttons button.active { background: var(--white); color: var(--primary-color); font-weight: 600; box-shadow: var(--shadow-sm); }
.history-chart-wrapper { position: relative; width: 100%; min-height: 300px; }
canvas { display: block; cursor: crosshair; touch-action: pan-y; }
.history-tooltip { position: absolute; background: rgba(17,24,39,0.95); color: white; padding: 0.6rem 0.8rem; border-radius: 8px; font-size: 0.75rem; transform: translate(-50%, 0); pointer-events: none; white-space: nowrap; box-shadow: 0 4px 12px rgba(0,0,0,0.2); z-index: 10; }
.tooltip-date { color: #9ca3af; margin-bottom: 0.4rem; font-size: 0.7rem; padding-bottom: 0.4rem; border-bottom: 1px solid rgba(255,255,255,0.1); }
.tooltip-row { display: flex; gap: 0.5rem; align-items: center; margin-top: 0.2rem; }
.dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.name { flex: 1; }
.val { font-weight: 600; font-variant-numeric: tabular-nums; }

.history-legend { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 1rem; padding-top: 1rem; border-top: 1px solid var(--light-color); }
.legend-item { display: inline-flex; align-items: center; gap: 0.4rem; padding: 0.4rem 0.75rem; border-radius: 99px; background: var(--white); border: 1px solid var(--light-color); font-size: 0.8rem; cursor: pointer; transition: all 0.2s; color: var(--dark-color); }
.legend-item:hover { border-color: var(--primary-color); }
.legend-item.is-off { opacity: 0.4; text-decoration: line-through; }
.legend-color { width: 10px; height: 10px; border-radius: 50%; }

@media (max-width: 768px) {
  .history-widget { padding: 1rem 0.5rem; }
  .history-controls { flex-direction: column; }
  .range-buttons { width: 100%; justify-content: center; }
  .range-buttons button { flex: 1; font-size: 0.75rem; padding: 0.4rem 0.2rem; }
  .history-tooltip { font-size: 0.7rem; padding: 0.5rem; }
  .history-chart-wrapper { min-height: 260px; }
}
</style>