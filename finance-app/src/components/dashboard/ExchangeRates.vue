<template>
  <div class="exchange-rates-wrapper">
    <!-- Состояние загрузки -->
    <div v-if="loading" class="rates-placeholder">
      <i class="fas fa-spinner fa-spin"></i>
    </div>

    <!-- Состояние ошибки -->
    <div v-else-if="error" class="rate-error" title="Не удалось загрузить курс валют">
      <i class="fas fa-exclamation-triangle"></i>
      <span>Курсы недоступны</span>
    </div>

    <!-- Успешная загрузка -->
    <div v-else class="exchange-rates">
      <div
        v-for="rate in rates"
        :key="rate.code"
        class="rate-item"
        :title="`Курс ЦБ РФ на ${rate.date}`"
      >
        <span class="rate-currency">{{ rate.code }}</span>
        <span class="rate-value">{{ rate.value }} ₽</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const rates = ref([])
const loading = ref(true)
const error = ref(false)

const fetchRates = async () => {
  loading.value = true
  error.value = false

  try {
    const res = await fetch('https://www.cbr-xml-daily.ru/daily_json.js')
    if (!res.ok) throw new Error('Network response was not ok')

    const data = await res.json()
    const CURRENCIES = ['USD', 'EUR', 'CNY']

    rates.value = CURRENCIES
      .filter(code => data.Valute && data.Valute[code])
      .map(code => {
        const valute = data.Valute[code]
        // Вычисляем стоимость за 1 единицу валюты (учитывая номинал, например 10 юаней)
        const valuePerUnit = valute.Value / valute.Nominal
        return {
          code,
          value: valuePerUnit.toFixed(2),
          date: data.Date.split('T')[0]
        }
      })
  } catch (e) {
    console.error('Ошибка загрузки курсов валют:', e)
    error.value = true
  } finally {
    loading.value = false
  }
}

onMounted(fetchRates)
</script>

<style scoped>
/* Контейнер-обертка для выравнивания в шапке */
.exchange-rates-wrapper {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  min-height: 32px;
}

/* Плейсхолдер загрузки */
.rates-placeholder {
  font-size: 0.875rem;
  color: var(--gray-color);
  padding: 0.4rem;
}

/* Ошибка */
.rate-error {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.8rem;
  color: var(--danger-color);
  background: rgba(239, 68, 68, 0.1);
  padding: 0.4rem 0.75rem;
  border-radius: 8px;
  white-space: nowrap;
}

/* Основная плашка с курсами */
.exchange-rates {
  display: flex;
  flex-wrap: wrap; /* Защита от переполнения на узких экранах */
  justify-content: center;
  gap: 0.5rem;
  background: var(--light-color);
  padding: 0.4rem 1rem;
  border-radius: 999px;
  box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.05); /* Легкая внутренняя тень для объема */
}

/* Элемент курса */
.rate-item {
  display: flex;
  gap: 0.35rem;
  font-size: 0.85rem;
  font-weight: 500;
  white-space: nowrap; /* Валюта и значение всегда на одной строке */
  font-variant-numeric: tabular-nums; /* Цифры не прыгают при обновлении */
}

.rate-currency {
  color: var(--gray-color);
}

.rate-value {
  color: var(--dark-color);
  font-weight: 600;
}

/* Адаптив для мобильных */
@media (max-width: 768px) {
  .exchange-rates-wrapper {
    width: 100%;
    justify-content: flex-start; /* На мобилках прижимаем влево, под заголовок */
  }

  .exchange-rates {
    padding: 0.4rem 0.75rem;
    gap: 0.6rem;
    border-radius: 12px; /* Менее круглые углы лучше смотрятся на мобилках */
    width: 100%;
    justify-content: space-between;
  }

  .rate-item {
    font-size: 0.8rem;
  }
}

/* Очень маленькие экраны (iPhone SE и т.д.) */
@media (max-width: 380px) {
  .exchange-rates {
    padding: 0.35rem 0.5rem;
    gap: 0.4rem;
  }
  .rate-item { font-size: 0.75rem; }
}
</style>