<template>
  <div class="accounts-page">
    <div class="page-header">
      <h1>Счета и переводы</h1>
      <button class="btn btn-primary" @click="openCreateModal">
        <i class="fas fa-plus"></i> Создать счёт
      </button>
    </div>

    <!-- ============================================================ -->
    <!-- ТАБЫ                                                         -->
    <!-- ============================================================ -->
    <div class="tabs">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        class="tab"
        :class="{ active: activeTab === tab.key }"
        @click="switchTab(tab.key)"
      >
        <i :class="tab.icon"></i>
        <span>{{ tab.label }}</span>
        <span v-if="tab.count !== null" class="tab-count">{{ tab.count }}</span>
      </button>
    </div>
    <div v-show="activeTab === 'accounts'" class="tab-content">
      <!-- Статистика: 2 карточки + итоговая строка -->
      <div class="stats-row">
        <div class="stat-card stat-card-total">
          <div class="stat-title">Свободные деньги</div>
          <div class="stat-value">{{ formatCurrency(totalBalanceActive) }}</div>
          <div class="stat-hint">
            {{ standardAndDepositAccounts.length }} {{ accountWord(standardAndDepositAccounts.length) }} в балансе
          </div>
        </div>
        <div class="stat-card stat-card-credit">
          <div class="stat-title">Долг по кредиткам</div>
          <div class="stat-value">{{ formatCurrency(totalCreditDebt) }}</div>
          <div class="stat-hint">
            {{ creditCardAccounts.length }} {{ accountWord(creditCardAccounts.length) }}
          </div>
        </div>
      </div>
      <div class="net-worth">
        <span>Итого в балансе:</span>
        <strong>{{ formatCurrency(totalBalanceActive - totalCreditDebt) }}</strong>
      </div>

      <!-- Активные счета -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">
            <i class="fas fa-check-circle text-success"></i>
            В балансе
            <span class="badge badge-success">{{ activeAccounts.length }}</span>
          </h3>
        </div>
        <div class="account-list">
          <div
            v-for="account in activeAccounts"
            :key="account.id"
            class="account-row"
          >
            <div class="account-info">
              <div class="account-name">
                <strong>{{ account.name }}</strong>
                <span
                  v-if="getAccountTypeInfo(account)"
                  class="badge"
                  :class="getAccountTypeInfo(account).class"
                >{{ getAccountTypeInfo(account).text }}</span>
              </div>
              <div class="account-sub">
                <template v-if="getGraceDaysLeft(account) !== null">
                  <span :class="getGraceDaysLeft(account) <= 3 ? 'text-danger' : 'text-muted'">
                    <i class="fas fa-clock"></i> Льготный период: {{ getGraceDaysLeft(account) }} дн.
                  </span>
                </template>
                <span v-else class="badge badge-success">В балансе</span>
              </div>
            </div>
            <div class="account-balance" :class="toNumber(account.balance) < 0 ? 'text-danger' : 'text-success'">
              {{ formatCurrency(account.balance) }}
            </div>
            <div class="account-actions">
              <button class="btn-icon" title="Перевести" @click="openTransferFor(account)">
                <i class="fas fa-exchange-alt"></i>
              </button>
              <div class="menu-wrapper">
                <button class="btn-icon" title="Действия" @click.stop="toggleMenu(account.id)">
                  <i class="fas fa-ellipsis-v"></i>
                </button>
                <div v-if="openMenuId === account.id" class="menu" @click.stop>
                  <button @click="closeMenu(); editAccount(account)">
                    <i class="fas fa-edit"></i> Редактировать
                  </button>
                  <button @click="closeMenu(); openBalanceModal(account)">
                    <i class="fas fa-chart-line"></i> Изменить баланс
                  </button>
                  <button @click="closeMenu(); toggleVisibility(account)">
                    <i class="fas fa-eye-slash"></i> Скрыть из баланса
                  </button>
                  <button class="danger" @click="closeMenu(); confirmDelete(account)">
                    <i class="fas fa-trash"></i> В архив
                  </button>
                </div>
              </div>
            </div>
          </div>
          <div v-if="activeAccounts.length === 0" class="empty-state">
            <i class="fas fa-credit-card"></i>
            <p>Нет счетов в балансе</p>
          </div>
        </div>
      </div>

      <!-- Скрытые и архив: объединённый блок -->
      <div class="card">
        <div class="card-header card-header-collapsible" @click="hiddenExpanded = !hiddenExpanded">
          <h3 class="card-title">
            <i class="fas fa-eye-slash text-muted"></i>
            Скрытые и архив
            <span class="badge badge-secondary">{{ inactiveAccounts.length + archivedAccounts.length }}</span>
            <small class="ratio-hint">в балансе {{ activeAccounts.length }} из {{ aliveAccounts.length }}</small>
          </h3>
          <button class="expand-btn" @click.stop="hiddenExpanded = !hiddenExpanded">
            <i :class="hiddenExpanded ? 'fas fa-chevron-up' : 'fas fa-chevron-down'"></i>
          </button>
        </div>

        <div v-show="hiddenExpanded" class="collapsible-body">
          <!-- Скрытые -->
          <template v-if="inactiveAccounts.length > 0">
            <h4 class="subsection-title">
              Скрытые
              <span class="badge badge-secondary">{{ inactiveAccounts.length }}</span>
            </h4>
            <div class="account-list">
              <div
                v-for="account in inactiveAccounts"
                :key="account.id"
                class="account-row account-row-muted"
              >
                <div class="account-info">
                  <div class="account-name">
                    <strong>{{ account.name }}</strong>
                    <span
                      v-if="getAccountTypeInfo(account)"
                      class="badge"
                      :class="getAccountTypeInfo(account).class"
                    >{{ getAccountTypeInfo(account).text }}</span>
                  </div>
                  <span class="badge badge-secondary">Скрыт</span>
                </div>
                <div class="account-balance text-muted">{{ formatCurrency(account.balance) }}</div>
                <div class="account-actions">
                  <button class="btn-icon" title="Перевести" @click="openTransferFor(account)">
                    <i class="fas fa-exchange-alt"></i>
                  </button>
                  <div class="menu-wrapper">
                    <button class="btn-icon" title="Действия" @click.stop="toggleMenu(account.id)">
                      <i class="fas fa-ellipsis-v"></i>
                    </button>
                    <div v-if="openMenuId === account.id" class="menu" @click.stop>
                      <button @click="closeMenu(); editAccount(account)">
                        <i class="fas fa-edit"></i> Редактировать
                      </button>
                      <button @click="closeMenu(); openBalanceModal(account)">
                        <i class="fas fa-chart-line"></i> Изменить баланс
                      </button>
                      <button @click="closeMenu(); toggleVisibility(account)">
                        <i class="fas fa-eye"></i> Вернуть в баланс
                      </button>
                      <button class="danger" @click="closeMenu(); confirmDelete(account)">
                        <i class="fas fa-trash"></i> В архив
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </template>

          <!-- Архив -->
          <template v-if="archivedAccounts.length > 0">
            <h4 class="subsection-title">
              Архив
              <span class="badge badge-secondary">{{ archivedAccounts.length }}</span>
            </h4>
            <div class="account-list">
              <div
                v-for="account in archivedAccounts"
                :key="account.id"
                class="account-row account-row-archived"
              >
                <div class="account-info">
                  <div class="account-name">
                    <strong>{{ account.name }}</strong>
                    <span
                      v-if="getAccountTypeInfo(account)"
                      class="badge"
                      :class="getAccountTypeInfo(account).class"
                    >{{ getAccountTypeInfo(account).text }}</span>
                  </div>
                  <span class="badge badge-secondary">
                    <i class="fas fa-box-archive"></i> {{ formatArchivedDate(account.deleted_at) }}
                  </span>
                </div>
                <div class="account-balance text-muted">{{ formatCurrency(account.balance) }}</div>
                <div class="account-actions">
                  <button class="btn btn-sm btn-success" @click="restoreAccount(account)">
                    <i class="fas fa-undo"></i> Восстановить
                  </button>
                </div>
              </div>
            </div>
          </template>

          <div v-if="inactiveAccounts.length === 0 && archivedAccounts.length === 0" class="empty-state">
            <i class="fas fa-eye"></i>
            <p>Нет скрытых счетов и архивных записей</p>
          </div>
        </div>
      </div>
    </div>

    <!-- ============================================================ -->
    <!-- ТАБ: ПЕРЕВОДЫ                                                -->
    <!-- ============================================================ -->
    <div v-show="activeTab === 'transfers'" class="tab-content">
      <div class="card">
        <div class="card-header">
          <h3 class="card-title"><i class="fas fa-exchange-alt"></i> Новый перевод</h3>
        </div>

        <form class="transfer-form" @submit.prevent="createTransfer">
          <div class="transfer-form-grid">
            <div class="form-group">
              <label class="form-label required">Счет списания</label>
              <select v-model="transferData.source_account" class="form-control" required>
                <option value="">Выберите счет</option>
                <option v-for="account in aliveAccounts" :key="account.id" :value="account.id">
                  {{ account.name }} ({{ formatCurrency(account.balance) }})
                  <template v-if="!account.is_active"> — скрыт</template>
                </option>
              </select>
            </div>
            <div class="form-group">
              <label class="form-label required">Счет зачисления</label>
              <select v-model="transferData.destination_account" class="form-control" required>
                <option value="">Выберите счет</option>
                <option v-for="account in otherAccounts" :key="account.id" :value="account.id">
                  {{ account.name }} ({{ formatCurrency(account.balance) }})
                  <template v-if="!account.is_active"> — скрыт</template>
                </option>
              </select>
            </div>
            <div class="form-group">
              <label class="form-label required">Сумма перевода</label>
              <input v-model="transferData.amount" type="number" class="form-control" step="0.01" required placeholder="0.00">
            </div>
            <div class="form-group">
              <label class="form-label required">Дата и время</label>
              <input v-model="transferData.timestamp" type="datetime-local" class="form-control" required>
            </div>
          </div>
          <div class="transfer-form-actions">
            <button type="submit" class="btn btn-primary" :disabled="transferLoading">
              <i class="fas fa-exchange-alt"></i>
              {{ transferLoading ? 'Выполняется...' : 'Выполнить перевод' }}
            </button>
          </div>
        </form>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">История переводов</h3>
        </div>

        <div class="transfer-list">
          <div v-for="transfer in transfers" :key="transfer.id" class="transfer-row">
            <div class="transfer-info">
              <div class="transfer-route">
                <span class="transfer-account">{{ transfer.source_account_name }}</span>
                <i class="fas fa-arrow-right transfer-arrow"></i>
                <span class="transfer-account">{{ transfer.destination_account_name }}</span>
              </div>
              <div class="transfer-date">{{ formatDate(transfer.timestamp) }}</div>
            </div>
            <div class="transfer-amount text-warning">{{ formatCurrency(transfer.amount) }}</div>
            <div class="transfer-actions">
              <button class="btn-icon" title="Редактировать" @click="editTransfer(transfer)">
                <i class="fas fa-edit"></i>
              </button>
              <button class="btn-icon btn-icon-danger" title="Удалить" @click="confirmDeleteTransfer(transfer)">
                <i class="fas fa-trash"></i>
              </button>
            </div>
          </div>
          <div v-if="transfers.length === 0" class="empty-state">
            <i class="fas fa-exchange-alt"></i>
            <p>Нет переводов</p>
          </div>
        </div>

        <div v-if="totalPages > 1" class="pagination">
          <button class="btn btn-secondary" :disabled="currentPage === 1" @click="prevPage">
            <i class="fas fa-chevron-left"></i> <span class="btn-text">Назад</span>
          </button>
          <span class="page-info">Страница {{ currentPage }} из {{ totalPages }}</span>
          <button class="btn btn-secondary" :disabled="currentPage === totalPages" @click="nextPage">
            <span class="btn-text">Вперед</span> <i class="fas fa-chevron-right"></i>
          </button>
        </div>
      </div>
    </div>

    <!-- ============================================================ -->
    <!-- ТАБ: АНАЛИТИКА (ленивая загрузка + v-if)                     -->
    <!-- ============================================================ -->
    <div v-if="activeTab === 'analytics'" class="tab-content">
      <div v-if="analyticsLoading" class="card">
        <div class="history-loading">
          <i class="fas fa-spinner fa-spin"></i>
          <span>Загрузка аналитики...</span>
        </div>
      </div>

      <template v-else-if="analyticsRaw">
        <!-- Компактная сводка -->
        <div class="analytics-summary">
          <span>{{ analyticsMetrics.count }} переводов</span>
          <span>·</span>
          <span>оборот {{ formatCurrency(analyticsMetrics.total_amount) }}</span>
          <span>·</span>
          <span>средний {{ formatCurrency(analyticsMetrics.average) }}</span>
          <span class="analytics-period">{{ analyticsPeriodLabel }}</span>
        </div>

        <!-- Распределение баланса + активность -->
        <div class="analytics-row">
          <div v-if="distributionData.length > 0" class="card distribution-card">
            <div class="card-header">
              <h3 class="card-title"><i class="fas fa-chart-pie"></i> Распределение баланса</h3>
              <span class="distribution-total">Всего: <strong>{{ formatCurrency(totalBalanceActive) }}</strong></span>
            </div>
            <div class="distribution-body">
              <div class="distribution-chart-wrapper">
                <canvas ref="distributionCanvas" class="distribution-canvas"></canvas>
              </div>
              <div class="distribution-legend">
                <div v-for="item in distributionData" :key="item.id" class="legend-row">
                  <span class="legend-color" :style="{ backgroundColor: item.color }"></span>
                  <span class="legend-name" :title="item.name">{{ item.name }}</span>
                  <span class="legend-value">{{ formatCurrency(item.balance) }}</span>
                  <span class="legend-percent">{{ item.percent }}%</span>
                </div>
              </div>
            </div>
          </div>

          <div v-if="activityData.length > 0" class="card activity-card">
            <div class="card-header">
              <h3 class="card-title"><i class="fas fa-chart-column"></i> Активность</h3>
              <div class="activity-range">
                <button
                  v-for="range in activityRanges"
                  :key="range.value"
                  class="range-btn"
                  :class="{ active: activityRange === range.value }"
                  @click.stop="activityRange = range.value"
                >{{ range.label }}</button>
              </div>
            </div>
            <div class="activity-body">
              <canvas ref="activityCanvas" class="activity-canvas"></canvas>
            </div>
          </div>
        </div>

        <!-- Топ счетов по обороту -->
        <div v-if="topAccountsByTurnover.length > 0" class="card">
          <div class="card-header">
            <h3 class="card-title"><i class="fas fa-trophy"></i> Топ счетов по обороту</h3>
            <span class="metrics-period">входящие + исходящие</span>
          </div>
          <div class="leaderboard">
            <div v-for="(item, index) in topAccountsByTurnover" :key="item.name" class="leaderboard-row">
              <span class="rank-badge" :class="'rank-' + Math.min(index + 1, 3)">{{ index + 1 }}</span>
              <span class="leaderboard-name">{{ item.name }}</span>
              <span class="leaderboard-stats">
                <span class="stat-in text-success">↑ {{ formatCurrency(item.incoming) }}</span>
                <span class="stat-out text-danger">↓ {{ formatCurrency(item.outgoing) }}</span>
                <span class="stat-count">{{ item.count }} пер.</span>
              </span>
              <span class="leaderboard-total">{{ formatCurrency(item.turnover) }}</span>
              <div class="turnover-bar">
                <div class="turnover-fill" :style="{ width: item.turnoverPercent + '%' }"></div>
              </div>
              <span class="leaderboard-percent">{{ item.turnoverPercent }}%</span>
            </div>
          </div>
        </div>

        <!-- Топ контрагентов -->
        <div v-if="topAccountPairs.length > 0" class="card">
          <div class="card-header">
            <h3 class="card-title"><i class="fas fa-people-arrows"></i> Топ контрагентов</h3>
            <span class="metrics-period">пары счёт → счёт</span>
          </div>
          <div class="leaderboard">
            <div v-for="(pair, index) in topPairsVisible" :key="pair.key" class="leaderboard-row leaderboard-row-pair">
              <span class="rank-badge" :class="'rank-' + Math.min(index + 1, 3)">{{ index + 1 }}</span>
              <span class="leaderboard-name pair-name">
                <span class="pair-account">{{ pair.source }}</span>
                <i class="fas fa-arrow-right"></i>
                <span class="pair-account">{{ pair.destination }}</span>
              </span>
              <span class="leaderboard-stats">
                <span class="stat-count">{{ pair.count }} пер.</span>
              </span>
              <span class="leaderboard-total">{{ formatCurrency(pair.amount) }}</span>
              <div class="turnover-bar">
                <div class="turnover-fill" :style="{ width: pair.percent + '%' }"></div>
              </div>
              <span class="leaderboard-percent">{{ pair.percent }}%</span>
            </div>
          </div>
          <div v-if="isMobileView && topAccountPairs.length > 3 && !showAllPairs" class="show-more-wrapper">
            <button class="btn btn-secondary btn-sm" @click="showAllPairs = true">
              Показать все ({{ topAccountPairs.length }})
            </button>
          </div>
        </div>

        <!-- Санкей: сворачиваемая тяжёлая секция -->
        <div v-if="sankeyData.nodes.length > 1" class="card">
          <div class="card-header card-header-collapsible" @click="sankeyExpanded = !sankeyExpanded">
            <h3 class="card-title">
              <i class="fas fa-diagram-project"></i>
              Потоки между счетами
              <small class="metrics-period">кто кому сколько перевёл</small>
            </h3>
            <button class="expand-btn" @click.stop="sankeyExpanded = !sankeyExpanded">
              <i :class="sankeyExpanded ? 'fas fa-chevron-up' : 'fas fa-chevron-down'"></i>
            </button>
          </div>
          <div v-show="sankeyExpanded" class="sankey-body">
            <canvas ref="sankeyCanvas" class="sankey-canvas"></canvas>
            <div class="sankey-footer">
              <div class="sankey-legend">
                <span class="sankey-legend-item">
                  <span class="sankey-legend-color" style="background: #ef4444;"></span>Исходящие (слева)
                </span>
                <span class="sankey-legend-item">
                  <span class="sankey-legend-color" style="background: #10b981;"></span>Входящие (справа)
                </span>
              </div>
              <div class="sankey-summary">
                <span>Счетов: <strong>{{ sankeyData.nodes.length }}</strong></span>
                <span>Связей: <strong>{{ sankeyData.links.length }}</strong></span>
              </div>
            </div>
          </div>
        </div>
      </template>

      <div v-else-if="analyticsError" class="card">
        <div class="empty-state">
          <i class="fas fa-exclamation-triangle"></i>
          <p>{{ analyticsError }}</p>
        </div>
      </div>
    </div>

    <!-- ============================================================ -->
    <!-- ЕДИНАЯ МОДАЛКА                                               -->
    <!-- ============================================================ -->
    <Teleport to="body">
      <div v-if="modalType" class="modal-overlay" @click.self="closeModal">
        <div class="modal-content">
          <div class="modal-header">
            <h3>{{ modalTitle }}</h3>
            <button class="modal-close" @click="closeModal">&times;</button>
          </div>

          <!-- Форма счёта -->
          <form v-if="modalType === 'account'" @submit.prevent="saveAccount">
            <div class="modal-body">
              <div class="form-group">
                <label class="form-label required">Название счета</label>
                <input v-model="formData.name" type="text" class="form-control" required placeholder="Например: Сбербанк">
              </div>
              <div class="form-group">
                <label class="form-label required">Тип счета</label>
                <select v-model="formData.account_type" class="form-control" :disabled="!!editingAccount" required>
                  <option value="standard">Обычный (Дебетовая карта, Наличные)</option>
                  <option value="deposit">Вклад (ежедневный процент)</option>
                  <option value="deposit_monthly">Вклад (ежемесячный процент)</option>
                  <option value="credit_card">Кредитная карта</option>
                </select>
              </div>
              <div class="form-group">
                <label class="form-label required">Начальный баланс</label>
                <input
                  v-model="formData.balance"
                  type="number"
                  class="form-control"
                  step="0.01"
                  required
                  :placeholder="formData.account_type === 'credit_card' ? 'Долг со знаком минус (например -15000)' : '0.00'"
                >
                <small v-if="formData.account_type === 'credit_card' && !editingAccount" class="form-hint">
                  Для кредитки указывайте отрицательный баланс, если есть долг.
                </small>
              </div>

              <div v-if="isDepositType" class="form-group">
                <label class="form-label required">Годовая ставка (%)</label>
                <input v-model="formData.interest_rate" type="number" step="0.1" class="form-control" required placeholder="Например: 8.5">
                <small class="form-hint">
                  {{ formData.account_type === 'deposit' ? 'Проценты начисляются ежедневно.' : 'Проценты начисляются раз в месяц.' }}
                </small>
              </div>

              <template v-if="formData.account_type === 'credit_card'">
                <div class="form-group">
                  <label class="form-label">Кредитный лимит</label>
                  <input v-model="formData.credit_limit" type="number" step="0.01" class="form-control" placeholder="Например: 100000">
                </div>
                <div class="form-group">
                  <label class="form-label required">Льготный период (дней)</label>
                  <input v-model="formData.grace_period_days" type="number" class="form-control" required placeholder="Например: 120">
                </div>
                <div class="form-group">
                  <label class="form-label">Ставка после льготного периода, %</label>
                  <input v-model="formData.credit_rate" type="number" step="0.1" min="0" max="100" class="form-control" placeholder="Например: 25.9">
                </div>
                <div class="form-group">
                  <label class="form-label required">Минимальный платёж (%)</label>
                  <input v-model="formData.min_payment_percent" type="number" step="0.1" min="1" max="100" class="form-control" required placeholder="Например: 5">
                </div>
              </template>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" @click="closeModal">Отмена</button>
              <button type="submit" class="btn btn-primary">{{ editingAccount ? 'Обновить' : 'Создать' }}</button>
            </div>
          </form>

          <!-- Форма баланса -->
          <form v-else-if="modalType === 'balance'" @submit.prevent="updateBalance">
            <div class="modal-body">
              <div class="form-group">
                <label class="form-label">Текущий баланс</label>
                <input type="text" class="form-control" :value="formatCurrency(balanceAccount?.balance)" disabled>
              </div>
              <div class="form-group">
                <label class="form-label required">Новый баланс</label>
                <input v-model="newBalance" type="number" class="form-control" step="0.01" required placeholder="Введите сумму">
              </div>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" @click="closeModal">Отмена</button>
              <button type="submit" class="btn btn-primary">Сохранить</button>
            </div>
          </form>

          <!-- Форма перевода -->
          <form v-else-if="modalType === 'transfer'" @submit.prevent="updateTransfer">
            <div class="modal-body">
              <div class="form-group">
                <label class="form-label required">Счет списания</label>
                <select v-model="editTransferData.source_account" class="form-control" required>
                  <option value="">Выберите счет</option>
                  <option v-for="account in allAccounts" :key="account.id" :value="account.id">
                    {{ account.name }}
                    <template v-if="account.deleted_at"> — архив</template>
                    <template v-else-if="!account.is_active"> — скрыт</template>
                  </option>
                </select>
              </div>
              <div class="form-group">
                <label class="form-label required">Счет зачисления</label>
                <select v-model="editTransferData.destination_account" class="form-control" required>
                  <option value="">Выберите счет</option>
                  <option v-for="account in editOtherAccounts" :key="account.id" :value="account.id">
                    {{ account.name }}
                    <template v-if="!account.is_active"> — скрыт</template>
                  </option>
                </select>
              </div>
              <div class="form-group">
                <label class="form-label required">Сумма перевода</label>
                <input v-model="editTransferData.amount" type="number" class="form-control" step="0.01" required>
              </div>
              <div class="form-group">
                <label class="form-label required">Дата и время</label>
                <input v-model="editTransferData.timestamp" type="datetime-local" class="form-control" required>
              </div>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" @click="closeModal">Отмена</button>
              <button type="submit" class="btn btn-primary">Обновить</button>
            </div>
          </form>

          <!-- Подтверждение архивации счёта -->
          <template v-else-if="modalType === 'delete-account'">
            <div class="modal-body">
              <div class="alert alert-info">
                <i class="fas fa-info-circle"></i>
                <span>Счёт будет перемещён в <strong>архив</strong>. Все транзакции и история сохранятся.</span>
              </div>
              <p>Удалить счёт <strong>«{{ accountToDelete?.name }}»</strong>?</p>
              <p class="text-muted" style="font-size:0.85rem; margin-top:0.5rem;">
                Восстановить можно из раздела «Скрытые и архив».
              </p>
            </div>
            <div class="modal-footer">
              <button class="btn btn-secondary" @click="closeModal">Отмена</button>
              <button class="btn btn-danger" @click="deleteAccount">В архив</button>
            </div>
          </template>

          <!-- Подтверждение удаления перевода -->
          <template v-else-if="modalType === 'delete-transfer'">
            <div class="modal-body">
              <p>Удалить этот перевод?</p>
              <p class="text-muted">Сумма: {{ formatCurrency(transferToDelete?.amount) }}</p>
            </div>
            <div class="modal-footer">
              <button class="btn btn-secondary" @click="closeModal">Отмена</button>
              <button class="btn btn-danger" @click="deleteTransfer">Да, удалить</button>
            </div>
          </template>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script>
import { ref, computed, onMounted, onBeforeUnmount, nextTick, watch } from 'vue'
import apiService from '../services/api.js'

// ============================================================
// КОНСТАНТЫ И ФОРМАТТЕРЫ НА УРОВНЕ МОДУЛЯ
// ============================================================
const SANKEY_VIRTUAL_W = 900
const SANKEY_MIN_CANVAS_WIDTH = 560
const ANALYTICS_RANGE_DAYS = 90

const DISTRIBUTION_COLORS = [
  '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6',
  '#06b6d4', '#ec4899', '#84cc16', '#f97316', '#6366f1'
]

const CURRENCY_FMT = new Intl.NumberFormat('ru-RU', {
  style: 'currency', currency: 'RUB',
  minimumFractionDigits: 2, maximumFractionDigits: 2
})
const DATE_FMT = new Intl.DateTimeFormat('ru-RU', {
  day: '2-digit', month: '2-digit', year: 'numeric',
  hour: '2-digit', minute: '2-digit'
})
const SHORT_DATE_FMT = new Intl.DateTimeFormat('ru-RU', {
  day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit'
})
const ARCHIVED_DATE_FMT = new Intl.DateTimeFormat('ru-RU', {
  day: '2-digit', month: '2-digit', year: 'numeric'
})

const formatCurrency = (value) => {
  if (value === null || value === undefined || value === '') return '0 ₽'
  return CURRENCY_FMT.format(value)
}
const formatCompactCurrency = (value) => {
  if (value === null || value === undefined || value === '') return '0'
  const abs = Math.abs(value)
  if (abs >= 1_000_000) return (value / 1_000_000).toFixed(1) + 'M'
  if (abs >= 1_000) return (value / 1_000).toFixed(0) + 'k'
  return String(Math.round(value))
}
const formatDate = (iso) => iso ? DATE_FMT.format(new Date(iso)) : ''
const formatShortDate = (iso) => iso ? SHORT_DATE_FMT.format(new Date(iso)) : ''
const formatArchivedDate = (iso) => iso ? ARCHIVED_DATE_FMT.format(new Date(iso)) : ''

const toNumber = (value) => {
  const n = parseFloat(value)
  return Number.isFinite(n) ? n : 0
}

const accountWord = (count) => {
  const last = count % 10
  const lastTwo = count % 100
  if (lastTwo >= 11 && lastTwo <= 14) return 'счетов'
  if (last === 1) return 'счет'
  if (last >= 2 && last <= 4) return 'счета'
  return 'счетов'
}

const formatDateKey = (d) => {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

// ============================================================
// CANVAS HELPERS
// ============================================================
const parentWidth = (canvas, fallback = 800) => {
  const w = canvas.parentElement
  return w ? w.clientWidth : fallback
}

const setupCanvas = (canvas, cssW, cssH) => {
  const dpr = window.devicePixelRatio || 1
  canvas.width = cssW * dpr
  canvas.height = cssH * dpr
  canvas.style.width = `${cssW}px`
  canvas.style.height = `${cssH}px`
  const ctx = canvas.getContext('2d')
  ctx.setTransform(1, 0, 0, 1, 0, 0)
  ctx.scale(dpr, dpr)
  ctx.clearRect(0, 0, cssW, cssH)
  return { ctx, cssW, cssH }
}

const setupCanvasVirtual = (canvas, virtualW, virtualH, minScale = 0.6, minWidth = 0) => {
  const measured = parentWidth(canvas, virtualW)
  const cssW = Math.max(measured, minWidth)
  const scale = Math.max(minScale, Math.min(1, cssW / virtualW))
  const cssH = virtualH * scale
  const dpr = window.devicePixelRatio || 1
  canvas.width = cssW * dpr
  canvas.height = cssH * dpr
  canvas.style.width = `${cssW}px`
  canvas.style.height = `${cssH}px`
  const ctx = canvas.getContext('2d')
  ctx.setTransform(1, 0, 0, 1, 0, 0)
  ctx.scale(dpr * scale, dpr * scale)
  ctx.clearRect(0, 0, virtualW, virtualH)
  return { ctx, scale }
}

const getCanvasColors = (isDark) => ({
  text: isDark ? '#9ca3af' : '#6b7280',
  textBold: isDark ? '#f3f4f6' : '#1f2937',
  grid: isDark ? '#374151' : '#e5e7eb',
  donutHole: isDark ? '#1f2937' : '#ffffff',
  sankeyBg: isDark ? 'rgba(31, 41, 55, 0.95)' : 'rgba(255, 255, 255, 0.92)',
  sankeyBorder: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(255, 255, 255, 0.5)',
})

export default {
  name: 'AccountsAndTransfers',
  setup() {
    // ------------------------------------------------------------
    // СОСТОЯНИЕ: табы
    // ------------------------------------------------------------
    const activeTab = ref('accounts')

    // ------------------------------------------------------------
    // СОСТОЯНИЕ: счета
    // ------------------------------------------------------------
    const accounts = ref([])
    const hiddenExpanded = ref(false)
    const openMenuId = ref(null)

    // ------------------------------------------------------------
    // СОСТОЯНИЕ: переводы
    // ------------------------------------------------------------
    const transfers = ref([])
    const currentPage = ref(1)
    const pageSize = ref(10)
    const totalCount = ref(0)
    const transferLoading = ref(false)
    const transferData = ref({
      source_account: '', destination_account: '', amount: '',
      timestamp: new Date().toISOString().slice(0, 16)
    })

    // ------------------------------------------------------------
    // СОСТОЯНИЕ: аналитика (ленивая)
    // ------------------------------------------------------------
    const analyticsLoaded = ref(false)
    const analyticsLoading = ref(false)
    const analyticsError = ref('')
    const analyticsRaw = ref(null)
    const sankeyExpanded = ref(false)
    const activityRange = ref(30)
    const activityRanges = [
      { value: 7, label: '7 дней' },
      { value: 14, label: '14 дней' },
      { value: 30, label: '30 дней' },
      { value: 90, label: '90 дней' },
    ]
    const showAllPairs = ref(false)

    // ------------------------------------------------------------
    // СОСТОЯНИЕ: модалка
    // ------------------------------------------------------------
    const modalType = ref(null) // 'account' | 'balance' | 'transfer' | 'delete-account' | 'delete-transfer'
    const editingAccount = ref(null)
    const balanceAccount = ref(null)
    const accountToDelete = ref(null)
    const editingTransfer = ref(null)
    const transferToDelete = ref(null)
    const newBalance = ref(0)
    const formData = ref(emptyAccountForm())
    const editTransferData = ref({
      source_account: '', destination_account: '', amount: '', timestamp: ''
    })

    function emptyAccountForm() {
      return {
        name: '', balance: 0, is_active: true,
        account_type: 'standard',
        interest_rate: null,
        credit_limit: null,
        credit_rate: null,
        min_payment_percent: 5,
        grace_period_days: 120,
        grace_period_start: null
      }
    }

    // ------------------------------------------------------------
    // СОСТОЯНИЕ: viewport и тема
    // ------------------------------------------------------------
    const isMobileView = ref(window.innerWidth <= 768)
    const isDarkTheme = ref(document.documentElement.getAttribute('data-theme') === 'dark')

    const updateViewport = () => { isMobileView.value = window.innerWidth <= 768 }

    // ------------------------------------------------------------
    // COMPUTED: счета
    // ------------------------------------------------------------
    const activeAccounts = computed(() =>
      accounts.value.filter(a => a.is_active && !a.deleted_at)
    )
    const inactiveAccounts = computed(() =>
      accounts.value.filter(a => !a.is_active && !a.deleted_at)
    )
    const archivedAccounts = computed(() =>
      accounts.value.filter(a => !!a.deleted_at)
    )
    const aliveAccounts = computed(() =>
      accounts.value.filter(a => !a.deleted_at)
    )
    const allAccounts = computed(() => accounts.value)

    const standardAndDepositAccounts = computed(() =>
      activeAccounts.value.filter(a => a.account_type !== 'credit_card')
    )
    const creditCardAccounts = computed(() =>
      activeAccounts.value.filter(a => a.account_type === 'credit_card')
    )

    const totalBalanceActive = computed(() =>
      standardAndDepositAccounts.value.reduce((s, a) => s + toNumber(a.balance), 0)
    )
    const totalCreditDebt = computed(() =>
      creditCardAccounts.value.reduce((s, a) => {
        const b = toNumber(a.balance)
        return b < 0 ? s + Math.abs(b) : s
      }, 0)
    )

    // ------------------------------------------------------------
    // COMPUTED: табы
    // ------------------------------------------------------------
    const tabs = computed(() => [
      { key: 'accounts', label: 'Счета', icon: 'fas fa-credit-card', count: accounts.value.filter(a => !a.deleted_at).length || null },
      { key: 'transfers', label: 'Переводы', icon: 'fas fa-exchange-alt', count: totalCount.value || null },
      { key: 'analytics', label: 'Аналитика', icon: 'fas fa-chart-line', count: null },
    ])

    // ------------------------------------------------------------
    // COMPUTED: переводы
    // ------------------------------------------------------------
    const otherAccounts = computed(() => {
      if (!transferData.value.source_account) return aliveAccounts.value
      return aliveAccounts.value.filter(a => a.id !== transferData.value.source_account)
    })
    const editOtherAccounts = computed(() => {
      if (!editTransferData.value.source_account) return aliveAccounts.value
      return aliveAccounts.value.filter(a => a.id !== editTransferData.value.source_account)
    })
    const totalPages = computed(() => Math.ceil(totalCount.value / pageSize.value))

    // ------------------------------------------------------------
    // COMPUTED: аналитика
    // ------------------------------------------------------------
    const analyticsMetrics = computed(() =>
      analyticsRaw.value?.metrics || {
        count: 0, total_amount: 0, average: 0, median: 0, max: 0, min: 0
      }
    )
    const analyticsPeriodLabel = computed(() => {
      const p = analyticsRaw.value?.period
      if (!p) return `за последние ${ANALYTICS_RANGE_DAYS} дней`
      const from = new Date(p.date_from).toLocaleDateString('ru-RU')
      const to = new Date(p.date_to).toLocaleDateString('ru-RU')
      return `${from} — ${to}`
    })

    const distributionData = computed(() => {
      const active = activeAccounts.value.filter(a => toNumber(a.balance) > 0)
      const total = active.reduce((s, a) => s + toNumber(a.balance), 0)
      if (total === 0) return []
      return active
        .map((acc, i) => {
          const balance = toNumber(acc.balance)
          return {
            id: acc.id,
            name: acc.name,
            balance,
            percent: ((balance / total) * 100).toFixed(1),
            color: DISTRIBUTION_COLORS[i % DISTRIBUTION_COLORS.length]
          }
        })
        .sort((a, b) => b.balance - a.balance)
    })

    const topAccountsByTurnover = computed(() => {
      const list = analyticsRaw.value?.top_accounts || []
      return list.map(item => ({
        name: item.name,
        incoming: item.incoming,
        outgoing: item.outgoing,
        turnover: item.turnover,
        count: item.count,
        turnoverPercent: item.turnover_percent.toFixed(1)
      }))
    })

    const topAccountPairs = computed(() => {
      const list = analyticsRaw.value?.top_pairs || []
      return list.map(item => ({
        key: item.key,
        source: item.source,
        destination: item.destination,
        amount: item.amount,
        count: item.count,
        percent: item.percent.toFixed(1)
      }))
    })

    const topPairsVisible = computed(() => {
      if (isMobileView.value && !showAllPairs.value) {
        return topAccountPairs.value.slice(0, 3)
      }
      return topAccountPairs.value
    })

    const sankeyData = computed(() => {
      const raw = analyticsRaw.value?.sankey
      if (!raw || raw.nodes.length < 2) return { nodes: [], links: [] }
      const idToName = new Map(raw.nodes.map(n => [n.id, n.name]))
      return {
        nodes: raw.nodes.map(n => ({
          name: n.name, incoming: n.incoming, outgoing: n.outgoing, total: n.total
        })),
        links: raw.links.map(l => ({
          source: idToName.get(l.source) || '',
          destination: idToName.get(l.destination) || '',
          amount: l.amount
        }))
      }
    })

    const activityData = computed(() => {
      const raw = analyticsRaw.value?.daily_activity || []
      return raw.slice(-activityRange.value).map(d => ({
        date: new Date(d.date),
        dateKey: d.date,
        count: d.count,
        amount: d.amount
      }))
    })

    // ------------------------------------------------------------
    // REFS: canvas
    // ------------------------------------------------------------
    const distributionCanvas = ref(null)
    const activityCanvas = ref(null)
    const sankeyCanvas = ref(null)

    // ------------------------------------------------------------
    // МОДАЛКА: title
    // ------------------------------------------------------------
    const modalTitle = computed(() => {
      switch (modalType.value) {
        case 'account': return editingAccount.value ? 'Редактировать счёт' : 'Создать счёт'
        case 'balance': return `Изменить баланс: ${balanceAccount.value?.name || ''}`
        case 'transfer': return 'Редактировать перевод'
        case 'delete-account': return 'Удалить счёт?'
        case 'delete-transfer': return 'Удалить перевод?'
        default: return ''
      }
    })

    // ------------------------------------------------------------
    // ХЕЛПЕРЫ
    // ------------------------------------------------------------
    const getAccountTypeInfo = (account) => {
      if (account.account_type === 'deposit') {
        return { text: `📈 ${account.interest_rate}% (день)`, class: 'badge-info' }
      }
      if (account.account_type === 'deposit_monthly') {
        return { text: `📈 ${account.interest_rate}% (мес.)`, class: 'badge-info' }
      }
      if (account.account_type === 'credit_card') {
        const parts = ['💳 Кредитка']
        if (account.credit_rate) parts.push(`${account.credit_rate}%`)
        if (account.min_payment_percent) parts.push(`мин. ${account.min_payment_percent}%`)
        return { text: parts.join(' · '), class: 'badge-danger' }
      }
      return null
    }

    const getGraceDaysLeft = (account) => {
      if (account.account_type !== 'credit_card'
        || !account.grace_period_start
        || toNumber(account.balance) >= 0) return null
      const start = new Date(account.grace_period_start)
      const end = new Date(start)
      end.setDate(end.getDate() + (account.grace_period_days || 0))
      return Math.ceil((end - new Date()) / (1000 * 60 * 60 * 24))
    }

    const isDepositType = computed(() =>
      ['deposit', 'deposit_monthly'].includes(formData.value.account_type)
    )

    // ------------------------------------------------------------
    // МЕНЮ ДЕЙСТВИЙ
    // ------------------------------------------------------------
    const toggleMenu = (id) => {
      openMenuId.value = openMenuId.value === id ? null : id
    }
    const closeMenu = () => { openMenuId.value = null }
    const onDocumentClick = () => closeMenu()

    // ------------------------------------------------------------
    // API
    // ------------------------------------------------------------
    const loadAccounts = async () => {
      try {
        const data = await apiService.getAccounts(1, 100, true)
        if (data.results && Array.isArray(data.results)) {
          accounts.value = data.results[0]?.accounts || data.results
        } else if (Array.isArray(data)) {
          accounts.value = data
        } else if (data.accounts) {
          accounts.value = data.accounts
        } else {
          accounts.value = []
        }
      } catch (error) {
        console.error('Error loading accounts:', error)
        accounts.value = []
      }
    }

    const loadTransfers = async () => {
      try {
        const data = await apiService.getTransferHistory(currentPage.value, pageSize.value)
        transfers.value = data.results || []
        totalCount.value = data.count || 0
      } catch (error) {
        console.error('Error loading transfers:', error)
        transfers.value = []
        totalCount.value = 0
      }
    }

    const loadTransferAnalytics = async () => {
      analyticsLoading.value = true
      analyticsError.value = ''
      try {
        const dateTo = new Date()
        const dateFrom = new Date()
        dateFrom.setDate(dateFrom.getDate() - ANALYTICS_RANGE_DAYS + 1)
        analyticsRaw.value = await apiService.getTransferAnalytics(
          formatDateKey(dateFrom), formatDateKey(dateTo)
        )
        analyticsLoaded.value = true
        nextTick(() => scheduleDraws())
      } catch (error) {
        console.error('Error loading analytics:', error)
        analyticsError.value = 'Не удалось загрузить аналитику'
        analyticsRaw.value = null
      } finally {
        analyticsLoading.value = false
      }
    }

    const invalidateAnalytics = () => {
      if (analyticsLoaded.value) {
        analyticsLoaded.value = false
        analyticsRaw.value = null
      }
    }

    // ------------------------------------------------------------
    // ТАБЫ
    // ------------------------------------------------------------
    const switchTab = (key) => {
      activeTab.value = key
      if (key === 'analytics' && !analyticsLoaded.value && !analyticsLoading.value) {
        loadTransferAnalytics()
      }
      if (key === 'analytics' && analyticsLoaded.value) {
        nextTick(() => scheduleDraws())
      }
    }

    // ------------------------------------------------------------
    // МОДАЛКИ
    // ------------------------------------------------------------
    const openCreateModal = () => {
      editingAccount.value = null
      formData.value = emptyAccountForm()
      modalType.value = 'account'
    }

    const editAccount = (account) => {
      editingAccount.value = account
      formData.value = {
        name: account.name,
        balance: toNumber(account.balance),
        is_active: account.is_active,
        account_type: account.account_type || 'standard',
        interest_rate: account.interest_rate,
        credit_limit: account.credit_limit,
        credit_rate: account.credit_rate,
        min_payment_percent: account.min_payment_percent || 5,
        grace_period_days: account.grace_period_days || 120,
        grace_period_start: account.grace_period_start
      }
      modalType.value = 'account'
    }

    const openBalanceModal = (account) => {
      balanceAccount.value = account
      newBalance.value = toNumber(account.balance)
      modalType.value = 'balance'
    }

    const confirmDelete = (account) => {
      accountToDelete.value = account
      modalType.value = 'delete-account'
    }

    const closeModal = () => {
      modalType.value = null
      editingAccount.value = null
      balanceAccount.value = null
      accountToDelete.value = null
      editingTransfer.value = null
      transferToDelete.value = null
    }

    // ------------------------------------------------------------
    // СЧЕТА: сохранение/удаление/восстановление
    // ------------------------------------------------------------
    const saveAccount = async () => {
      try {
        const payload = { ...formData.value }
        const deposit = ['deposit', 'deposit_monthly'].includes(payload.account_type)
        if (!deposit) payload.interest_rate = null
        if (payload.account_type !== 'credit_card') {
          payload.credit_limit = null
          payload.credit_rate = null
          payload.min_payment_percent = null
          payload.grace_period_days = null
        }

        if (editingAccount.value) {
          await apiService.updateAccount(editingAccount.value.id, payload)
        } else {
          await apiService.createAccount(payload)
        }
        closeModal()
        await loadAccounts()
        invalidateAnalytics()
      } catch (error) {
        console.error('Error saving account:', error)
        alert('Ошибка при сохранении: ' + (error.message || 'Неизвестная ошибка'))
      }
    }

    const toggleVisibility = async (account) => {
      try {
        await apiService.toggleAccountActive(account.id, !account.is_active)
        await loadAccounts()
        invalidateAnalytics()
      } catch (error) {
        console.error('Error toggling visibility:', error)
        alert('Ошибка при изменении видимости')
      }
    }

    const updateBalance = async () => {
      try {
        await apiService.updateAccount(balanceAccount.value.id, { balance: newBalance.value })
        closeModal()
        await loadAccounts()
        invalidateAnalytics()
      } catch (error) {
        console.error('Error updating balance:', error)
        alert('Ошибка при обновлении баланса')
      }
    }

    const deleteAccount = async () => {
      try {
        await apiService.deleteAccount(accountToDelete.value.id)
        closeModal()
        await loadAccounts()
        invalidateAnalytics()
      } catch (error) {
        console.error('Error archiving account:', error)
        alert(error.response?.data?.detail || 'Ошибка при архивации')
        closeModal()
      }
    }

    const restoreAccount = async (account) => {
      if (!confirm(`Восстановить счёт «${account.name}» из архива?`)) return
      try {
        await apiService.restoreAccount(account.id)
        await loadAccounts()
        invalidateAnalytics()
      } catch (error) {
        console.error('Error restoring account:', error)
        alert('Ошибка при восстановлении: ' + (error.response?.data?.detail || error.message))
      }
    }

    // ------------------------------------------------------------
    // ПЕРЕВОДЫ
    // ------------------------------------------------------------
    const openTransferFor = (account) => {
      transferData.value = {
        source_account: account.id,
        destination_account: '',
        amount: '',
        timestamp: new Date().toISOString().slice(0, 16)
      }
      activeTab.value = 'transfers'
      nextTick(() => {
        document.querySelector('.transfer-form')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
      })
    }

    const createTransfer = async () => {
      if (!transferData.value.source_account || !transferData.value.destination_account) {
        alert('Выберите счета для перевода'); return
      }
      if (transferData.value.source_account === transferData.value.destination_account) {
        alert('Счета списания и зачисления должны быть разными'); return
      }
      transferLoading.value = true
      try {
        await apiService.createTransfer(
          transferData.value.source_account,
          transferData.value.destination_account,
          parseFloat(transferData.value.amount),
          new Date(transferData.value.timestamp).toISOString()
        )
        transferData.value = {
          source_account: '', destination_account: '', amount: '',
          timestamp: new Date().toISOString().slice(0, 16)
        }
        await loadAccounts()
        await loadTransfers()
        invalidateAnalytics()
      } catch (error) {
        console.error('Error creating transfer:', error)
        alert('Ошибка при создании перевода: ' + (error.message || 'Неизвестная ошибка'))
      } finally {
        transferLoading.value = false
      }
    }

    const editTransfer = (transfer) => {
      editingTransfer.value = transfer
      const sourceAccount = accounts.value.find(a => a.name === transfer.source_account_name)
      const destAccount = accounts.value.find(a => a.name === transfer.destination_account_name)
      editTransferData.value = {
        source_account: sourceAccount?.id || '',
        destination_account: destAccount?.id || '',
        amount: transfer.amount,
        timestamp: transfer.timestamp ? transfer.timestamp.slice(0, 16) : new Date().toISOString().slice(0, 16)
      }
      modalType.value = 'transfer'
    }

    const updateTransfer = async () => {
      if (!editTransferData.value.source_account || !editTransferData.value.destination_account) {
        alert('Выберите счета для перевода'); return
      }
      if (editTransferData.value.source_account === editTransferData.value.destination_account) {
        alert('Счета списания и зачисления должны быть разными'); return
      }
      try {
        await apiService.updateTransfer(editingTransfer.value.id, {
          source_account: parseInt(editTransferData.value.source_account),
          destination_account: parseInt(editTransferData.value.destination_account),
          amount: parseFloat(editTransferData.value.amount),
          timestamp: new Date(editTransferData.value.timestamp).toISOString()
        })
        closeModal()
        await loadAccounts()
        await loadTransfers()
        invalidateAnalytics()
      } catch (error) {
        console.error('Error updating transfer:', error)
        alert('Ошибка при обновлении перевода: ' + (error.message || 'Неизвестная ошибка'))
      }
    }

    const confirmDeleteTransfer = (transfer) => {
      transferToDelete.value = transfer
      modalType.value = 'delete-transfer'
    }

    const deleteTransfer = async () => {
      try {
        await apiService.deleteTransfer(transferToDelete.value.id)
        closeModal()
        if (transfers.value.length === 1 && currentPage.value > 1) currentPage.value--
        await loadAccounts()
        await loadTransfers()
        invalidateAnalytics()
      } catch (error) {
        console.error('Error deleting transfer:', error)
        alert('Ошибка при удалении перевода')
      }
    }

    const prevPage = () => { if (currentPage.value > 1) { currentPage.value--; loadTransfers() } }
    const nextPage = () => {
      if (currentPage.value < totalPages.value) { currentPage.value++; loadTransfers() }
    }

    // ------------------------------------------------------------
    // CANVAS: отрисовка (только когда таб активен)
    // ------------------------------------------------------------
    const isAnalyticsVisible = () => activeTab.value === 'analytics'

    const drawDistributionChart = () => {
      if (!isAnalyticsVisible()) return
      const canvas = distributionCanvas.value
      if (!canvas) return
      const data = distributionData.value
      const wrapper = canvas.parentElement
      const size = wrapper ? Math.min(wrapper.clientWidth, 320) : 280
      const colors = getCanvasColors(isDarkTheme.value)

      if (data.length === 0) { setupCanvas(canvas, size, size); return }
      const { ctx } = setupCanvas(canvas, size, size)
      const cx = size / 2, cy = size / 2, r = size / 2 - 20
      let startAngle = -Math.PI / 2

      data.forEach(item => {
        const pct = parseFloat(item.percent) / 100
        const angle = pct * 2 * Math.PI
        const endAngle = startAngle + angle
        ctx.beginPath()
        ctx.fillStyle = item.color
        ctx.moveTo(cx, cy)
        ctx.arc(cx, cy, r, startAngle, endAngle)
        ctx.closePath()
        ctx.fill()
        ctx.strokeStyle = colors.donutHole
        ctx.lineWidth = 2
        ctx.stroke()
        if (pct > 0.08) {
          const mid = startAngle + angle / 2
          const x = cx + Math.cos(mid) * r * 0.68
          const y = cy + Math.sin(mid) * r * 0.68
          ctx.fillStyle = '#ffffff'
          ctx.font = `bold ${size < 260 ? 11 : 13}px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`
          ctx.textAlign = 'center'
          ctx.textBaseline = 'middle'
          ctx.shadowColor = 'rgba(0,0,0,0.3)'
          ctx.shadowBlur = 3
          ctx.fillText(`${item.percent}%`, x, y)
          ctx.shadowBlur = 0
        }
        startAngle = endAngle
      })
    }

    const drawActivityChart = () => {
      if (!isAnalyticsVisible()) return
      const canvas = activityCanvas.value
      if (!canvas) return
      const data = activityData.value
      const cssW = parentWidth(canvas, 800)
      const cssH = 260
      const colors = getCanvasColors(isDarkTheme.value)
      const { ctx } = setupCanvas(canvas, cssW, cssH)
      if (data.length === 0) return

      const pl = 50, pr = 20, pt = 30, pb = 40
      const cw = cssW - pl - pr
      const ch = cssH - pt - pb
      const maxAmount = Math.max(...data.map(d => d.amount), 1)
      const barWidth = cw / data.length
      const barGap = Math.min(4, barWidth * 0.2)

      ctx.strokeStyle = colors.grid
      ctx.lineWidth = 1
      ctx.font = '10px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
      ctx.fillStyle = colors.text
      ctx.textAlign = 'right'
      ctx.textBaseline = 'middle'

      for (let i = 0; i <= 4; i++) {
        const y = pt + ch - (i / 4) * ch
        ctx.beginPath()
        ctx.moveTo(pl, y)
        ctx.lineTo(cssW - pr, y)
        ctx.stroke()
        ctx.fillText(formatCompactCurrency((maxAmount / 4) * i), pl - 6, y)
      }

      data.forEach((d, i) => {
        const x = pl + i * barWidth + barGap / 2
        const w = barWidth - barGap
        const h = maxAmount > 0 ? (d.amount / maxAmount) * ch : 0
        const y = pt + ch - h
        if (d.count === 0) {
          ctx.fillStyle = colors.grid
          ctx.fillRect(x, pt + ch - 2, w, 2)
          return
        }
        const gradient = ctx.createLinearGradient(0, y, 0, pt + ch)
        gradient.addColorStop(0, '#3b82f6')
        gradient.addColorStop(1, '#93c5fd')
        ctx.fillStyle = gradient
        const rad = Math.min(4, w / 2, h)
        ctx.beginPath()
        ctx.moveTo(x, y + rad)
        ctx.arcTo(x, y, x + rad, y, rad)
        ctx.lineTo(x + w - rad, y)
        ctx.arcTo(x + w, y, x + w, y + rad, rad)
        ctx.lineTo(x + w, pt + ch)
        ctx.lineTo(x, pt + ch)
        ctx.closePath()
        ctx.fill()

        if (d.count > 0 && barWidth > 16) {
          ctx.fillStyle = colors.textBold
          ctx.font = 'bold 10px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
          ctx.textAlign = 'center'
          ctx.textBaseline = 'bottom'
          ctx.fillText(String(d.count), x + w / 2, y - 2)
        }
      })

      ctx.fillStyle = colors.text
      ctx.font = '10px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
      ctx.textAlign = 'center'
      ctx.textBaseline = 'top'
      const labelStep = Math.max(1, Math.ceil(data.length / 10))
      data.forEach((d, i) => {
        if (i % labelStep !== 0 && i !== data.length - 1) return
        const x = pl + i * barWidth + barWidth / 2
        ctx.fillText(d.date.toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit' }), x, pt + ch + 8)
      })
    }

    const drawSankey = () => {
      if (!isAnalyticsVisible() || !sankeyExpanded.value) return
      const canvas = sankeyCanvas.value
      if (!canvas) return
      const { nodes, links } = sankeyData.value
      const colors = getCanvasColors(isDarkTheme.value)
      if (nodes.length < 2) {
        setupCanvas(canvas, parentWidth(canvas, 900), 100)
        return
      }

      const VW = SANKEY_VIRTUAL_W
      const VH = Math.max(520, nodes.length * 90)
      const { ctx } = setupCanvasVirtual(canvas, VW, VH, 0.6, SANKEY_MIN_CANVAS_WIDTH)

      const padX = 130, padY = 30, nodeW = 22, nodeGap = 18
      const chartH = VH - padY * 2
      const sources = nodes.filter(n => n.outgoing > 0)
      const dests = nodes.filter(n => n.incoming > 0)
      const totalOut = sources.reduce((s, n) => s + n.outgoing, 0) || 1
      const totalIn = dests.reduce((s, n) => s + n.incoming, 0) || 1
      const srcGaps = Math.max(0, sources.length - 1) * nodeGap
      const dstGaps = Math.max(0, dests.length - 1) * nodeGap
      const srcScale = (chartH - srcGaps) / totalOut
      const dstScale = (chartH - dstGaps) / totalIn
      const MIN_H = 36

      const srcPos = new Map()
      let y = padY
      sources.forEach(n => {
        const h = Math.max(MIN_H, n.outgoing * srcScale)
        srcPos.set(n.name, { x: padX, y, h, node: n })
        y += h + nodeGap
      })

      const dstPos = new Map()
      y = padY
      dests.forEach(n => {
        const h = Math.max(MIN_H, n.incoming * dstScale)
        dstPos.set(n.name, { x: VW - padX - nodeW, y, h, node: n })
        y += h + nodeGap
      })

      const srcOff = new Map()
      sources.forEach(s => srcOff.set(s.name, 0))
      const dstOff = new Map()
      dests.forEach(d => dstOff.set(d.name, 0))

      const sortedLinks = [...links].sort((a, b) => {
        const ai = sources.findIndex(s => s.name === a.source)
        const bi = sources.findIndex(s => s.name === b.source)
        if (ai !== bi) return ai - bi
        return b.amount - a.amount
      })

      sortedLinks.forEach(link => {
        const sp = srcPos.get(link.source)
        const dp = dstPos.get(link.destination)
        if (!sp || !dp) return
        const sh = (link.amount / sp.node.outgoing) * sp.h
        const dh = (link.amount / dp.node.incoming) * dp.h
        const sy = sp.y + srcOff.get(link.source)
        const dy = dp.y + dstOff.get(link.destination)
        srcOff.set(link.source, srcOff.get(link.source) + sh)
        dstOff.set(link.destination, dstOff.get(link.destination) + dh)

        const x1 = sp.x + nodeW
        const x2 = dp.x
        const mid = (x1 + x2) / 2
        ctx.beginPath()
        ctx.moveTo(x1, sy)
        ctx.bezierCurveTo(mid, sy, mid, dy, x2, dy)
        ctx.lineTo(x2, dy + dh)
        ctx.bezierCurveTo(mid, dy + dh, mid, sy + sh, x1, sy + sh)
        ctx.closePath()
        const g = ctx.createLinearGradient(x1, 0, x2, 0)
        g.addColorStop(0, 'rgba(239, 68, 68, 0.55)')
        g.addColorStop(1, 'rgba(16, 185, 129, 0.55)')
        ctx.fillStyle = g
        ctx.fill()
        ctx.strokeStyle = colors.sankeyBorder
        ctx.lineWidth = 0.75
        ctx.stroke()
      })

      const drawNode = (name, pos, color, sign, value) => {
        const isSrc = sign === '−'
        ctx.font = 'bold 12px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
        const label = name.length > 16 ? name.slice(0, 15) + '…' : name
        const lw = ctx.measureText(label).width
        ctx.font = '11px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
        const sub = `${sign}${formatCompactCurrency(value)} ₽`
        const sw = ctx.measureText(sub).width
        const maxW = Math.max(lw, sw)
        const pad = 6
        const bgW = maxW + pad * 2
        const bgH = 34
        const bgX = isSrc ? pos.x - nodeW - 8 - bgW : pos.x + nodeW + 8
        const bgY = pos.y + pos.h / 2 - bgH / 2

        ctx.fillStyle = colors.sankeyBg
        ctx.beginPath()
        const rad = 6
        ctx.moveTo(bgX + rad, bgY)
        ctx.arcTo(bgX + bgW, bgY, bgX + bgW, bgY + bgH, rad)
        ctx.arcTo(bgX + bgW, bgY + bgH, bgX, bgY + bgH, rad)
        ctx.arcTo(bgX, bgY + bgH, bgX, bgY, rad)
        ctx.arcTo(bgX, bgY, bgX + bgW, bgY, rad)
        ctx.closePath()
        ctx.shadowColor = 'rgba(0,0,0,0.2)'
        ctx.shadowBlur = 4
        ctx.fill()
        ctx.shadowBlur = 0

        ctx.fillStyle = color
        ctx.fillRect(pos.x, pos.y, nodeW, pos.h)

        ctx.fillStyle = colors.textBold
        ctx.font = 'bold 12px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
        ctx.textAlign = isSrc ? 'right' : 'left'
        ctx.textBaseline = 'middle'
        const lx = isSrc ? pos.x - nodeW - 8 - pad : pos.x + nodeW + 8 + pad
        ctx.fillText(label, lx, pos.y + pos.h / 2 - 6)
        ctx.fillStyle = colors.text
        ctx.font = '11px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
        ctx.fillText(sub, lx, pos.y + pos.h / 2 + 8)
      }

      sources.forEach(n => drawNode(n.name, srcPos.get(n.name), '#ef4444', '−', n.outgoing))
      dests.forEach(n => drawNode(n.name, dstPos.get(n.name), '#10b981', '+', n.incoming))
    }

    const scheduleDraws = () => {
      if (!isAnalyticsVisible()) return
      nextTick(() => {
        setTimeout(() => {
          drawDistributionChart()
          drawActivityChart()
          if (sankeyExpanded.value) drawSankey()
        }, 50)
      })
    }

    // ------------------------------------------------------------
    // WATCHERS
    // ------------------------------------------------------------
    watch(activityRange, () => { if (isAnalyticsVisible()) scheduleDraws() })
    watch(sankeyExpanded, (val) => {
      if (val && isAnalyticsVisible()) nextTick(() => setTimeout(drawSankey, 50))
    })
    watch(analyticsRaw, () => { if (isAnalyticsVisible()) scheduleDraws() })

    // ------------------------------------------------------------
    // РЕСАЙЗ (debounce)
    // ------------------------------------------------------------
    let resizeTimer = null
    const handleResize = () => {
      updateViewport()
      clearTimeout(resizeTimer)
      resizeTimer = setTimeout(() => {
        if (isAnalyticsVisible()) scheduleDraws()
      }, 250)
    }

    // ------------------------------------------------------------
    // ТЕМА
    // ------------------------------------------------------------
    const themeObserver = new MutationObserver(() => {
      isDarkTheme.value = document.documentElement.getAttribute('data-theme') === 'dark'
      if (isAnalyticsVisible()) scheduleDraws()
    })

    // ------------------------------------------------------------
    // LIFECYCLE
    // ------------------------------------------------------------
    onMounted(async () => {
      document.addEventListener('click', onDocumentClick)
      themeObserver.observe(document.documentElement, {
        attributes: true, attributeFilter: ['data-theme']
      })
      window.addEventListener('resize', handleResize)
      await Promise.all([loadAccounts(), loadTransfers()])
    })

    onBeforeUnmount(() => {
      document.removeEventListener('click', onDocumentClick)
      window.removeEventListener('resize', handleResize)
      themeObserver.disconnect()
      clearTimeout(resizeTimer)
    })

    // ------------------------------------------------------------
    // RETURN
    // ------------------------------------------------------------
    return {
      // табы
      activeTab, tabs, switchTab,
      // счета
      accounts, activeAccounts, inactiveAccounts, archivedAccounts,
      aliveAccounts, allAccounts,
      standardAndDepositAccounts, creditCardAccounts,
      totalBalanceActive, totalCreditDebt,
      hiddenExpanded, openMenuId, toggleMenu, closeMenu,
      getAccountTypeInfo, getGraceDaysLeft,
      // переводы
      transfers, currentPage, totalPages, transferLoading,
      transferData, otherAccounts,
      createTransfer, editTransfer, confirmDeleteTransfer, deleteTransfer,
      prevPage, nextPage,
      // аналитика
      analyticsRaw, analyticsLoading, analyticsError,
      analyticsMetrics, analyticsPeriodLabel,
      distributionData, topAccountsByTurnover, topAccountPairs,
      topPairsVisible, sankeyData, activityData,
      sankeyExpanded, activityRange, activityRanges, showAllPairs,
      isMobileView,
      distributionCanvas, activityCanvas, sankeyCanvas,
      // модалка
      modalType, modalTitle,
      editingAccount, balanceAccount, accountToDelete,
      editingTransfer, transferToDelete, newBalance,
      formData, editTransferData, isDepositType,
      editOtherAccounts,
      openCreateModal, editAccount, openBalanceModal,
      confirmDelete, closeModal, restoreAccount,
      saveAccount, toggleVisibility, updateBalance,
      deleteAccount, updateTransfer,
      // утилиты
      accountWord, formatCurrency, formatCompactCurrency,
      formatDate, formatShortDate, formatArchivedDate,
      toNumber, openTransferFor,
    }
  }
}
</script>

<style scoped>
/* ============================================================
   ОСНОВА
   ============================================================ */
.accounts-page {
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
  gap: 1rem;
}
.page-header h1 {
  font-size: 1.75rem;
  color: var(--dark-color);
  margin: 0;
}

/* ============================================================
   ТАБЫ
   ============================================================ */
.tabs {
  display: flex;
  gap: 0.25rem;
  margin-bottom: 1.5rem;
  border-bottom: 2px solid var(--light-color);
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}
.tab {
  padding: 0.75rem 1.25rem;
  background: none;
  border: none;
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: 500;
  color: var(--gray-color);
  border-bottom: 2px solid transparent;
  margin-bottom: -2px;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  transition: all 0.2s;
  white-space: nowrap;
  flex-shrink: 0;
}
.tab:hover { color: var(--primary-color); }
.tab.active {
  color: var(--primary-color);
  border-bottom-color: var(--primary-color);
}
.tab-count {
  font-size: 0.7rem;
  padding: 0.125rem 0.5rem;
  border-radius: 9999px;
  background: var(--light-color);
  color: var(--gray-color);
  font-weight: 600;
}
.tab.active .tab-count {
  background: var(--primary-color);
  color: white;
}

.tab-content { animation: fadeIn 0.2s ease; }
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(4px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ============================================================
   СТАТИСТИКА
   ============================================================ */
.stats-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
  margin-bottom: 0.75rem;
}
.stat-card {
  border-radius: var(--radius);
  padding: 1.25rem 1.5rem;
  box-shadow: var(--shadow);
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-height: 110px;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.stat-card:hover { transform: translateY(-3px); }

.stat-card-total {
  background: linear-gradient(135deg, var(--white) 0%, var(--light-color) 100%);
  border: 1px solid var(--light-color);
}
.stat-card-total .stat-title,
.stat-card-total .stat-hint { color: var(--gray-color); }
.stat-card-total .stat-value { color: var(--dark-color); }

.stat-card-credit {
  background: linear-gradient(135deg, #1f2937 0%, #111827 100%);
  color: #ffffff;
}
.stat-card-credit .stat-title { color: rgba(255,255,255,0.85); }
.stat-card-credit .stat-value { color: #ffffff; }
.stat-card-credit .stat-hint { color: rgba(255,255,255,0.65); }

.stat-title { font-size: 0.8rem; margin-bottom: 0.35rem; }
.stat-value { font-size: 1.35rem; font-weight: 700; line-height: 1.2; word-break: break-word; }
.stat-hint { font-size: 0.75rem; margin-top: 0.35rem; }

.net-worth {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding: 0.75rem 1rem;
  background: var(--light-color);
  border-radius: var(--radius);
  margin-bottom: 1.5rem;
  font-size: 0.875rem;
  color: var(--gray-color);
}
.net-worth strong {
  font-size: 1.1rem;
  color: var(--dark-color);
}

/* ============================================================
   КАРТОЧКИ
   ============================================================ */
.card {
  background: var(--white);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 1.25rem;
  margin-bottom: 1.5rem;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 0.75rem;
  border-bottom: 2px solid var(--light-color);
  flex-wrap: wrap;
  gap: 0.75rem;
}
.card-title {
  font-size: 1.1rem;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0;
  flex-wrap: wrap;
}
.card-header-collapsible {
  cursor: pointer;
  user-select: none;
  padding-bottom: 0.75rem;
  margin-bottom: 0;
  border-bottom: none;
}
.card-header-collapsible:hover { opacity: 0.85; }
.ratio-hint {
  font-size: 0.75rem;
  color: var(--gray-color);
  font-weight: 400;
  font-style: italic;
  margin-left: 0.5rem;
}
.expand-btn {
  background: none;
  border: 1px solid var(--light-color);
  border-radius: var(--radius);
  padding: 0.4rem 0.75rem;
  cursor: pointer;
  color: var(--gray-color);
  transition: all 0.2s;
  font-size: 0.75rem;
}
.expand-btn:hover {
  background: var(--light-color);
  color: var(--primary-color);
}

.collapsible-body {
  padding-top: 0.5rem;
}
.subsection-title {
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--gray-color);
  margin: 1rem 0 0.5rem 0;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
.subsection-title:first-child { margin-top: 0; }

/* ============================================================
   СТРОКА СЧЁТА (единая для desktop/mobile)
   ============================================================ */
.account-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.account-row {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0.875rem 1rem;
  background: var(--white);
  border: 1px solid var(--light-color);
  border-radius: var(--radius);
  transition: border-color 0.2s, box-shadow 0.2s, background 0.2s;
  flex-wrap: wrap;
}
.account-row:hover {
  border-color: var(--primary-color);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.12);
}
.account-row-muted {
  background: var(--light-color);
  opacity: 0.9;
}
.account-row-archived {
  background: var(--light-color);
  opacity: 0.75;
}

.account-info {
  flex: 1;
  min-width: 180px;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}
.account-name {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
}
.account-name strong {
  font-size: 0.95rem;
  color: var(--dark-color);
}
.account-sub {
  font-size: 0.75rem;
  display: flex;
  align-items: center;
  gap: 0.4rem;
}
.account-balance {
  font-size: 1.05rem;
  font-weight: 700;
  white-space: nowrap;
  flex-shrink: 0;
}
.account-actions {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  flex-shrink: 0;
}

/* ============================================================
   МЕНЮ ДЕЙСТВИЙ
   ============================================================ */
.menu-wrapper { position: relative; }
.menu {
  position: absolute;
  top: calc(100% + 4px);
  right: 0;
  background: var(--white);
  border: 1px solid var(--light-color);
  border-radius: var(--radius);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
  min-width: 200px;
  z-index: 100;
  padding: 0.25rem;
  animation: menuFade 0.15s ease;
}
@keyframes menuFade {
  from { opacity: 0; transform: translateY(-4px); }
  to { opacity: 1; transform: translateY(0); }
}
.menu button {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  width: 100%;
  padding: 0.5rem 0.75rem;
  background: none;
  border: none;
  cursor: pointer;
  text-align: left;
  font-size: 0.85rem;
  color: var(--dark-color);
  border-radius: calc(var(--radius) - 2px);
  transition: background 0.15s;
}
.menu button:hover { background: var(--light-color); }
.menu button.danger { color: var(--danger-color); }
.menu button.danger:hover { background: #fee2e2; }

/* ============================================================
   КНОПКИ
   ============================================================ */
.btn-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: transparent;
  border: 1px solid var(--light-color);
  color: var(--gray-color);
  cursor: pointer;
  transition: all 0.2s;
  font-size: 0.85rem;
}
.btn-icon:hover {
  background: var(--light-color);
  color: var(--primary-color);
  border-color: var(--primary-color);
}
.btn-icon-danger:hover {
  color: var(--danger-color);
  border-color: var(--danger-color);
  background: #fee2e2;
}

.btn {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  border-radius: var(--radius);
  border: none;
  cursor: pointer;
  font-size: 0.875rem;
  font-weight: 500;
  transition: all 0.2s;
}
.btn:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-primary { background: var(--primary-color); color: white; }
.btn-primary:hover:not(:disabled) { filter: brightness(0.92); }
.btn-secondary { background: var(--light-color); color: var(--dark-color); }
.btn-secondary:hover:not(:disabled) { filter: brightness(0.95); }
.btn-danger { background: var(--danger-color); color: white; }
.btn-danger:hover:not(:disabled) { filter: brightness(0.92); }
.btn-success { background: var(--secondary-color); color: white; }
.btn-success:hover:not(:disabled) { filter: brightness(0.92); }
.btn-sm { padding: 0.4rem 0.75rem; font-size: 0.8rem; }

/* ============================================================
   БЕЙДЖИ И ТЕКСТ
   ============================================================ */
.badge {
  padding: 0.2rem 0.5rem;
  border-radius: 9999px;
  font-size: 0.7rem;
  font-weight: 600;
  display: inline-block;
  white-space: nowrap;
}
.badge-success { background: #d1fae5; color: #065f46; }
.badge-secondary { background: #e5e7eb; color: #4b5563; }
.badge-info { background: #dbeafe; color: #1e40af; }
.badge-danger { background: #fee2e2; color: #991b1b; }

.text-success { color: var(--secondary-color); }
.text-danger { color: var(--danger-color); }
.text-muted { color: var(--gray-color); }
.text-warning { color: var(--warning-color); font-weight: 600; }

/* ============================================================
   EMPTY STATE
   ============================================================ */
.empty-state {
  text-align: center;
  padding: 3rem 1rem;
  color: var(--gray-color);
}
.empty-state i {
  font-size: 2.5rem;
  margin-bottom: 0.75rem;
  opacity: 0.5;
}
.empty-state p { margin: 0; font-size: 0.9rem; }

/* ============================================================
   ФОРМА ПЕРЕВОДА
   ============================================================ */
.transfer-form { padding: 0.5rem 0; }
.transfer-form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 1rem;
}
.transfer-form-actions {
  display: flex;
  justify-content: flex-end;
}
.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
  margin-bottom: 1rem;
}
.form-label {
  font-size: 0.85rem;
  font-weight: 500;
  color: var(--dark-color);
}
.form-label.required::after {
  content: " *";
  color: var(--danger-color);
}
.form-control {
  padding: 0.55rem 0.75rem;
  border: 1px solid var(--light-color);
  border-radius: var(--radius);
  font-size: 0.9rem;
  background: var(--white);
  color: var(--dark-color);
  transition: border-color 0.2s;
  font-family: inherit;
  width: 100%;
  box-sizing: border-box;
}
.form-control:focus {
  outline: none;
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}
.form-control:disabled {
  background: var(--light-color);
  color: var(--gray-color);
  cursor: not-allowed;
}
.form-hint {
  font-size: 0.75rem;
  color: var(--gray-color);
  margin-top: 0.25rem;
}

/* ============================================================
   СПИСОК ПЕРЕВОДОВ
   ============================================================ */
.transfer-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.transfer-row {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0.875rem 1rem;
  background: var(--white);
  border: 1px solid var(--light-color);
  border-radius: var(--radius);
  transition: border-color 0.2s, box-shadow 0.2s;
  flex-wrap: wrap;
}
.transfer-row:hover {
  border-color: var(--primary-color);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.12);
}
.transfer-info {
  flex: 1;
  min-width: 200px;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}
.transfer-route {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.875rem;
  flex-wrap: wrap;
}
.transfer-account {
  font-weight: 600;
  color: var(--dark-color);
}
.transfer-arrow {
  color: var(--gray-color);
  font-size: 0.75rem;
}
.transfer-date {
  font-size: 0.75rem;
  color: var(--gray-color);
}
.transfer-amount {
  font-size: 1rem;
  font-weight: 700;
  white-space: nowrap;
}
.transfer-actions {
  display: flex;
  gap: 0.25rem;
}

/* ============================================================
   ПАГИНАЦИЯ
   ============================================================ */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 0.75rem;
  margin-top: 1.25rem;
  padding-top: 1rem;
  border-top: 1px solid var(--light-color);
  flex-wrap: wrap;
}
.page-info {
  font-size: 0.875rem;
  color: var(--gray-color);
}

/* ============================================================
   АНАЛИТИКА
   ============================================================ */
.analytics-summary {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  padding: 0.75rem 1rem;
  background: var(--light-color);
  border-radius: var(--radius);
  font-size: 0.85rem;
  color: var(--gray-color);
  margin-bottom: 1.5rem;
  align-items: center;
}
.analytics-period {
  margin-left: auto;
  font-style: italic;
  font-size: 0.8rem;
}

.analytics-row {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 1.5rem;
  margin-bottom: 1.5rem;
}
.analytics-row > .card { margin-bottom: 0; }

.distribution-card, .activity-card { margin-bottom: 0; }
.distribution-total {
  font-size: 0.85rem;
  color: var(--gray-color);
}
.distribution-total strong { color: var(--dark-color); }

.distribution-body {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  padding: 0.5rem 0;
}
.distribution-chart-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  flex-shrink: 0;
  width: 280px;
  max-width: 100%;
}
.distribution-canvas { display: block; max-width: 100%; height: auto; }
.distribution-legend {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  min-width: 0;
}
.legend-row {
  display: grid;
  grid-template-columns: 12px 1fr auto auto;
  align-items: center;
  gap: 0.5rem;
  padding: 0.4rem 0.6rem;
  border-radius: var(--radius);
  background: var(--light-color);
  font-size: 0.8rem;
}
.legend-color { width: 12px; height: 12px; border-radius: 3px; flex-shrink: 0; }
.legend-name {
  font-weight: 500;
  color: var(--dark-color);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.legend-value { color: var(--gray-color); font-weight: 500; white-space: nowrap; }
.legend-percent {
  font-weight: 700;
  color: var(--dark-color);
  min-width: 42px;
  text-align: right;
  white-space: nowrap;
}

.activity-range {
  display: flex;
  gap: 0.25rem;
  background: var(--light-color);
  padding: 0.25rem;
  border-radius: var(--radius);
}
.range-btn {
  padding: 0.35rem 0.75rem;
  border: none;
  background: transparent;
  border-radius: calc(var(--radius) - 2px);
  font-size: 0.75rem;
  font-weight: 500;
  color: var(--gray-color);
  cursor: pointer;
  transition: all 0.2s;
}
.range-btn:hover { color: var(--dark-color); }
.range-btn.active {
  background: var(--white);
  color: var(--primary-color);
  font-weight: 600;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}
.activity-body { width: 100%; overflow: hidden; }
.activity-canvas { display: block; width: 100%; }

/* ============================================================
   LEADERBOARD (топы)
   ============================================================ */
.leaderboard {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.leaderboard-row {
  display: grid;
  grid-template-columns: 32px minmax(140px, 1.5fr) minmax(180px, 2fr) auto minmax(80px, 1fr) 48px;
  align-items: center;
  gap: 0.75rem;
  padding: 0.6rem 0.75rem;
  background: var(--white);
  border: 1px solid var(--light-color);
  border-radius: var(--radius);
  font-size: 0.85rem;
  transition: border-color 0.2s, background 0.2s;
}
.leaderboard-row:hover {
  border-color: var(--primary-color);
  background: var(--light-color);
}
.leaderboard-name {
  font-weight: 600;
  color: var(--dark-color);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.leaderboard-stats {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
  font-size: 0.8rem;
  font-weight: 500;
  min-width: 0;
}
.leaderboard-stats .stat-count { color: var(--gray-color); }
.leaderboard-total {
  font-weight: 700;
  color: var(--dark-color);
  white-space: nowrap;
  text-align: right;
}
.leaderboard-percent {
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--gray-color);
  text-align: right;
}

.rank-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 26px;
  height: 26px;
  border-radius: 50%;
  font-size: 0.75rem;
  font-weight: 700;
  background: var(--light-color);
  color: var(--gray-color);
  flex-shrink: 0;
}
.rank-badge.rank-1 {
  background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%);
  color: white;
  box-shadow: 0 2px 6px rgba(245, 158, 11, 0.4);
}
.rank-badge.rank-2 {
  background: linear-gradient(135deg, #d1d5db 0%, #9ca3af 100%);
  color: white;
  box-shadow: 0 2px 6px rgba(156, 163, 175, 0.4);
}
.rank-badge.rank-3 {
  background: linear-gradient(135deg, #f97316 0%, #ea580c 100%);
  color: white;
  box-shadow: 0 2px 6px rgba(234, 88, 12, 0.4);
}

.turnover-bar {
  flex: 1;
  height: 6px;
  background: var(--light-color);
  border-radius: 9999px;
  overflow: hidden;
  min-width: 60px;
}
.turnover-fill {
  height: 100%;
  background: linear-gradient(90deg, #3b82f6 0%, #93c5fd 100%);
  border-radius: 9999px;
  transition: width 0.4s ease;
}

.pair-name {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  overflow: hidden;
  flex-wrap: wrap;
}
.pair-account {
  font-weight: 600;
  color: var(--dark-color);
  background: var(--light-color);
  padding: 0.15rem 0.45rem;
  border-radius: 4px;
  font-size: 0.8rem;
}
.pair-name i {
  color: var(--gray-color);
  font-size: 0.7rem;
}

.show-more-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 0.75rem;
}

/* ============================================================
   САНКЕЙ
   ============================================================ */
.sankey-body {
  width: 100%;
  overflow-x: auto;
  overflow-y: hidden;
  -webkit-overflow-scrolling: touch;
  padding: 0.5rem 0;
  margin-top: 0.5rem;
}
.sankey-canvas { display: block; }
.sankey-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid var(--light-color);
  flex-wrap: wrap;
  gap: 0.75rem;
  font-size: 0.8rem;
  color: var(--gray-color);
}
.sankey-legend { display: flex; gap: 1rem; flex-wrap: wrap; }
.sankey-legend-item { display: flex; align-items: center; gap: 0.35rem; }
.sankey-legend-color { width: 12px; height: 12px; border-radius: 3px; }
.sankey-summary { display: flex; gap: 1rem; }
.sankey-summary strong { color: var(--dark-color); }

/* ============================================================
   МОДАЛКА
   ============================================================ */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 1rem;
  animation: fadeIn 0.2s ease;
}
.modal-content {
  background: var(--white);
  border-radius: var(--radius);
  box-shadow: 0 16px 48px rgba(0, 0, 0, 0.25);
  width: 100%;
  max-width: 520px;
  max-height: 90vh;
  overflow-y: auto;
  animation: modalSlide 0.25s ease;
}
@keyframes modalSlide {
  from { opacity: 0; transform: translateY(20px) scale(0.98); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}
.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 1.25rem;
  border-bottom: 1px solid var(--light-color);
}
.modal-header h3 {
  font-size: 1.05rem;
  font-weight: 600;
  margin: 0;
  color: var(--dark-color);
}
.modal-close {
  background: none;
  border: none;
  font-size: 1.5rem;
  line-height: 1;
  cursor: pointer;
  color: var(--gray-color);
  padding: 0.25rem;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s;
}
.modal-close:hover { background: var(--light-color); }
.modal-body {
  padding: 1.25rem;
}
.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
  padding: 1rem 1.25rem;
  border-top: 1px solid var(--light-color);
  flex-wrap: wrap;
}

.alert {
  padding: 0.75rem;
  border-radius: var(--radius);
  margin-bottom: 1rem;
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
  line-height: 1.4;
  font-size: 0.85rem;
}
.alert-info {
  background: #dbeafe;
  color: #1e40af;
}
.alert i { margin-top: 0.15rem; flex-shrink: 0; }

.history-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  padding: 3rem 1rem;
  color: var(--gray-color);
  font-size: 0.9rem;
}

/* ============================================================
   АДАПТИВ
   ============================================================ */
@media (max-width: 1024px) {
  .analytics-row { grid-template-columns: 1fr; }
  .distribution-chart-wrapper { width: 240px; }
  .page-header { justify-content: space-around; }
}

@media (max-width: 768px) {
  .page-header { flex-direction: column; align-items: stretch; }
  .page-header h1 { font-size: 1.5rem; text-align: center; }
  .page-header .btn { width: 100%; justify-content: center; }

  .stats-row { grid-template-columns: 1fr; }
  .stat-card { min-height: 90px; padding: 1rem; }
  .stat-value { font-size: 1.25rem; }

  .account-row {
    padding: 0.75rem;
    gap: 0.5rem;
  }
  .account-info { min-width: 0; flex-basis: 100%; }
  .account-balance { font-size: 0.95rem; }
  .account-actions { margin-left: auto; }

  .transfer-row { padding: 0.75rem; }
  .transfer-info { min-width: 0; flex-basis: 100%; }
  .transfer-actions { margin-left: auto; }

  .distribution-body { flex-direction: column; gap: 1rem; }
  .distribution-chart-wrapper { width: 200px; }
  .legend-value { display: none; }
  .legend-row { grid-template-columns: 12px 1fr auto; }
  .legend-percent { min-width: 40px; }

  .leaderboard-row {
    grid-template-columns: 28px 1fr auto;
    grid-template-areas:
      "rank name total"
      "stats stats stats"
      "bar bar percent";
    padding: 0.6rem;
    gap: 0.5rem;
  }
  .leaderboard-row .rank-badge { grid-area: rank; }
  .leaderboard-row .leaderboard-name { grid-area: name; }
  .leaderboard-row .leaderboard-total { grid-area: total; }
  .leaderboard-row .leaderboard-stats { grid-area: stats; }
  .leaderboard-row .turnover-bar { grid-area: bar; }
  .leaderboard-row .leaderboard-percent { grid-area: percent; }
  .leaderboard-row-pair .leaderboard-stats { justify-self: start; }

  .activity-range { width: 100%; }
  .range-btn { flex: 1; padding: 0.35rem 0.25rem; }
  .activity-body { overflow-x: auto; }

  .sankey-footer { flex-direction: column; align-items: flex-start; }

  .analytics-period { margin-left: 0; }
  .analytics-summary { flex-direction: column; align-items: flex-start; gap: 0.25rem; }
  .analytics-summary > span:nth-child(2),
  .analytics-summary > span:nth-child(4) { display: none; }

  .modal-content {
    max-height: 95vh;
    margin: 0;
    border-radius: var(--radius) var(--radius) 0 0;
    align-self: flex-end;
  }
  .modal-overlay { align-items: flex-end; padding: 0; }
  .modal-footer { flex-direction: column-reverse; }
  .modal-footer .btn { width: 100%; justify-content: center; }
}

@media (max-width: 480px) {
  .tab { padding: 0.6rem 0.75rem; font-size: 0.8rem; }
  .tab span:not(.tab-count) { display: none; }
  .tab i { font-size: 1rem; }
  .tab-count { font-size: 0.65rem; }

  .card { padding: 0.875rem; }
  .btn-text { display: none; }
  .pagination .btn { padding: 8px 12px; }

  .analytics-summary { font-size: 0.75rem; padding: 0.5rem 0.75rem; }
}
</style>