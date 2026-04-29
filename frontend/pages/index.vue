<template>
  <div class="page">
    <!-- Шапка -->
    <header class="topbar">
      <div class="topbar-left">
        <span class="logo">🏦</span>
        <div>
          <h1 class="site-title">Банки второго уровня РК</h1>
          <p class="site-sub">Справочник актуальных данных</p>
        </div>
      </div>
      <div class="topbar-right">
        <button class="btn-parse" :class="{ loading: parsing }" @click="parseBanks">
          <span v-if="!parsing">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M1 4v6h6M23 20v-6h-6"/>
              <path d="M20.49 9A9 9 0 0 0 5.64 5.64L1 10m22 4l-4.64 4.36A9 9 0 0 1 3.51 15"/>
            </svg>
            Обновить с egov.kz
          </span>
          <span v-else class="spin-text">
            <svg class="spin" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 12a9 9 0 1 1-6.219-8.56"/>
            </svg>
            Парсинг...
          </span>
        </button>
        <button class="btn-logout" @click="logout">Выйти</button>
      </div>
    </header>

    <!-- Уведомление после парсинга -->
    <transition name="fade">
      <div v-if="parseResult" class="parse-banner" :class="parseResult.error ? 'error' : 'success'">
        <template v-if="parseResult.error">
          ❌ {{ parseResult.error }}
        </template>
        <template v-else>
          ✅ Парсинг завершён — найдено <strong>{{ parseResult.total }}</strong> банков
          (новых: <strong>{{ parseResult.created }}</strong>, обновлено: <strong>{{ parseResult.updated }}</strong>)
        </template>
        <button class="close-banner" @click="parseResult = null">×</button>
      </div>
    </transition>

    <!-- Фильтры -->
    <div class="filters-row">
      <div class="search-wrap">
        <svg class="search-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/>
        </svg>
        <input
          v-model="search"
          class="search-input"
          placeholder="Поиск по названию или БИН..."
          @input="debouncedFetch"
        />
      </div>
      <select v-model="statusFilter" class="filter-select" @change="resetAndFetch">
        <option value="">Все статусы</option>
        <option value="active">Действующие</option>
        <option value="inactive">Недействующие</option>
      </select>
      <span class="total-badge">{{ totalCount }} банков</span>
    </div>

    <!-- Таблица -->
    <div class="table-card">
      <!-- Скелетон при загрузке -->
      <div v-if="loading" class="skeleton-wrap">
        <div v-for="i in 8" :key="i" class="skeleton-row">
          <div class="skel skel-avatar"></div>
          <div class="skel skel-name"></div>
          <div class="skel skel-bin"></div>
          <div class="skel skel-lic"></div>
          <div class="skel skel-badge"></div>
        </div>
      </div>

      <!-- Пусто -->
      <div v-else-if="!banks.length" class="empty-state">
        <div class="empty-icon">🏛️</div>
        <p>Банки не найдены</p>
        <small v-if="!search && !statusFilter">
          Нажмите «Обновить с egov.kz» чтобы загрузить данные
        </small>
        <small v-else>Попробуйте изменить фильтры</small>
      </div>

      <!-- Данные -->
      <table v-else class="banks-table">
        <thead>
          <tr>
            <th class="col-num">#</th>
            <th class="col-name">Название банка</th>
            <th class="col-bin">БИН</th>
            <th class="col-lic">Лицензия</th>
            <th class="col-status">Статус</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="(bank, idx) in banks"
            :key="bank.id"
            class="bank-row"
            @click="$router.push(`/banks/${bank.id}`)"
          >
            <td class="col-num text-muted">{{ (currentPage - 1) * pageSize + idx + 1 }}</td>
            <td class="col-name">
              <div class="name-cell">
                <img v-if="bank.logo" :src="bank.logo" class="bank-logo" alt="" />
                <div v-else class="bank-avatar">{{ bank.name.charAt(0) }}</div>
                <span class="bank-name-text">{{ bank.name }}</span>
              </div>
            </td>
            <td class="col-bin"><code>{{ bank.bin }}</code></td>
            <td class="col-lic text-muted">{{ bank.license_number || '—' }}</td>
            <td class="col-status">
              <span :class="['status-badge', bank.status === 'active' ? 'active' : 'inactive']">
                {{ bank.status === 'active' ? 'Действующий' : 'Недействующий' }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Пагинация -->
    <div v-if="totalPages > 1" class="pagination">
      <button class="page-btn" :disabled="currentPage === 1" @click="changePage(1)">«</button>
      <button class="page-btn" :disabled="currentPage === 1" @click="changePage(currentPage - 1)">‹</button>
      <button
        v-for="p in visiblePages"
        :key="p"
        class="page-btn"
        :class="{ active: p === currentPage }"
        @click="changePage(p)"
      >{{ p }}</button>
      <button class="page-btn" :disabled="currentPage === totalPages" @click="changePage(currentPage + 1)">›</button>
      <button class="page-btn" :disabled="currentPage === totalPages" @click="changePage(totalPages)">»</button>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: 'auth' })

const { request } = useApi()
const authStore = useAuthStore()
const router = useRouter()

const banks = ref<any[]>([])
const loading = ref(false)
const parsing = ref(false)
const parseResult = ref<any>(null)
const search = ref('')
const statusFilter = ref('')
const currentPage = ref(1)
const totalCount = ref(0)
const pageSize = 10

const totalPages = computed(() => Math.ceil(totalCount.value / pageSize))

const visiblePages = computed(() => {
  const pages: number[] = []
  const start = Math.max(1, currentPage.value - 2)
  const end = Math.min(totalPages.value, currentPage.value + 2)
  for (let i = start; i <= end; i++) pages.push(i)
  return pages
})

let debounceTimer: ReturnType<typeof setTimeout> | null = null
const debouncedFetch = () => {
  if (debounceTimer) clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    currentPage.value = 1
    fetchBanks()
  }, 400)
}

const resetAndFetch = () => {
  currentPage.value = 1
  fetchBanks()
}

const fetchBanks = async () => {
  loading.value = true
  try {
    const params = new URLSearchParams({
      page: String(currentPage.value),
      page_size: String(pageSize),
      ...(search.value && { search: search.value }),
      ...(statusFilter.value && { status: statusFilter.value }),
    })
    const res = await request(`/banks/?${params}`)
    const data = await res.json()
    banks.value = data.results ?? []
    totalCount.value = data.count ?? 0
  } catch {
    banks.value = []
  } finally {
    loading.value = false
  }
}

const changePage = (page: number) => {
  currentPage.value = page
  window.scrollTo({ top: 0, behavior: 'smooth' })
  fetchBanks()
}

const parseBanks = async () => {
  parsing.value = true
  parseResult.value = null
  try {
    const res = await request('/banks/parse/', { method: 'POST' })
    const data = await res.json()
    if (!res.ok) {
      parseResult.value = { error: data.error || 'Ошибка парсинга' }
    } else {
      parseResult.value = data
      // Обновляем список
      currentPage.value = 1
      await fetchBanks()
    }
  } catch (e: any) {
    parseResult.value = { error: e.message }
  } finally {
    parsing.value = false
    // Скрыть баннер через 8 секунд
    setTimeout(() => { parseResult.value = null }, 8000)
  }
}

const logout = () => {
  authStore.logout()
  router.push('/login')
}

onMounted(fetchBanks)
</script>

<style scoped>
/* ── Layout ─────────────────────────────────────────────────────── */
.page {
  min-height: 100vh;
  background: #f0f2f7;
  padding: 0 0 48px;
}

/* ── Topbar ─────────────────────────────────────────────────────── */
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 32px;
  height: 72px;
  background: #0f172a;
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: 0 2px 16px rgba(0,0,0,.25);
}
.topbar-left { display: flex; align-items: center; gap: 14px; }
.logo { font-size: 28px; }
.site-title { color: #fff; font-size: 17px; font-weight: 700; line-height: 1.2; }
.site-sub { color: #94a3b8; font-size: 12px; }
.topbar-right { display: flex; align-items: center; gap: 10px; }

/* ── Parse button ───────────────────────────────────────────────── */
.btn-parse {
  display: flex; align-items: center; gap: 7px;
  padding: 9px 18px;
  background: #2563eb;
  color: #fff;
  border: none; border-radius: 8px;
  font-size: 14px; font-weight: 600;
  cursor: pointer;
  transition: background .2s, transform .1s;
  white-space: nowrap;
}
.btn-parse:hover { background: #1d4ed8; }
.btn-parse:active { transform: scale(.97); }
.btn-parse.loading { background: #1e40af; cursor: wait; }
.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
.spin-text { display: flex; align-items: center; gap: 7px; }

/* ── Logout ─────────────────────────────────────────────────────── */
.btn-logout {
  padding: 9px 16px;
  background: rgba(255,255,255,.08);
  color: #94a3b8;
  border: 1px solid rgba(255,255,255,.12);
  border-radius: 8px;
  font-size: 14px; cursor: pointer;
  transition: all .2s;
}
.btn-logout:hover { background: rgba(255,255,255,.15); color: #fff; }

/* ── Parse banner ───────────────────────────────────────────────── */
.parse-banner {
  display: flex; align-items: center; justify-content: space-between;
  padding: 14px 32px;
  font-size: 14px; font-weight: 500;
  gap: 12px;
}
.parse-banner.success { background: #dcfce7; color: #15803d; border-bottom: 2px solid #86efac; }
.parse-banner.error   { background: #fee2e2; color: #b91c1c; border-bottom: 2px solid #fca5a5; }
.close-banner {
  background: none; border: none; cursor: pointer;
  font-size: 20px; line-height: 1; opacity: .6; padding: 0 4px;
  color: inherit;
}
.close-banner:hover { opacity: 1; }
.fade-enter-active, .fade-leave-active { transition: opacity .3s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

/* ── Filters ────────────────────────────────────────────────────── */
.filters-row {
  display: flex; align-items: center; gap: 12px;
  padding: 24px 32px 16px;
}
.search-wrap {
  flex: 1; position: relative; max-width: 440px;
}
.search-icon {
  position: absolute; left: 12px; top: 50%; transform: translateY(-50%);
  color: #94a3b8; pointer-events: none;
}
.search-input {
  width: 100%; padding: 10px 14px 10px 38px;
  background: #fff;
  border: 1.5px solid #e2e8f0;
  border-radius: 9px; font-size: 14px; outline: none;
  transition: border-color .2s;
}
.search-input:focus { border-color: #2563eb; }
.filter-select {
  padding: 10px 14px;
  background: #fff;
  border: 1.5px solid #e2e8f0;
  border-radius: 9px; font-size: 14px;
  cursor: pointer; outline: none;
}
.total-badge {
  margin-left: auto;
  padding: 6px 14px;
  background: #0f172a; color: #94a3b8;
  border-radius: 20px; font-size: 13px; font-weight: 600;
}

/* ── Table card ─────────────────────────────────────────────────── */
.table-card {
  margin: 0 32px;
  background: #fff;
  border-radius: 14px;
  box-shadow: 0 2px 16px rgba(0,0,0,.07);
  overflow: hidden;
}

/* ── Skeleton ───────────────────────────────────────────────────── */
.skeleton-wrap { padding: 8px 0; }
.skeleton-row {
  display: flex; align-items: center; gap: 16px;
  padding: 14px 20px;
  border-bottom: 1px solid #f1f5f9;
}
.skel {
  background: linear-gradient(90deg, #f1f5f9 25%, #e2e8f0 50%, #f1f5f9 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
  border-radius: 6px;
}
@keyframes shimmer { to { background-position: -200% 0; } }
.skel-avatar { width: 36px; height: 36px; border-radius: 8px; flex-shrink: 0; }
.skel-name   { flex: 1; height: 14px; max-width: 280px; }
.skel-bin    { width: 110px; height: 14px; }
.skel-lic    { width: 120px; height: 14px; }
.skel-badge  { width: 80px; height: 24px; border-radius: 20px; }

/* ── Empty state ────────────────────────────────────────────────── */
.empty-state {
  padding: 80px 20px; text-align: center;
}
.empty-icon { font-size: 56px; margin-bottom: 16px; }
.empty-state p { font-size: 18px; color: #334155; font-weight: 600; margin-bottom: 8px; }
.empty-state small { color: #94a3b8; font-size: 14px; }

/* ── Table ──────────────────────────────────────────────────────── */
.banks-table { width: 100%; border-collapse: collapse; }
.banks-table thead th {
  padding: 13px 16px;
  background: #f8fafc;
  font-size: 11px; font-weight: 700;
  text-transform: uppercase; letter-spacing: .6px;
  color: #64748b;
  border-bottom: 1px solid #e2e8f0;
  white-space: nowrap;
}
.banks-table td {
  padding: 13px 16px;
  font-size: 14px; color: #1e293b;
  border-bottom: 1px solid #f1f5f9;
}
.bank-row { cursor: pointer; transition: background .15s; }
.bank-row:last-child td { border-bottom: none; }
.bank-row:hover { background: #f8fafc; }
.bank-row:hover .bank-name-text { color: #2563eb; }

/* Col widths */
.col-num    { width: 48px; text-align: center; }
.col-bin    { width: 140px; }
.col-lic    { width: 160px; }
.col-status { width: 140px; }
.text-muted { color: #94a3b8 !important; }

/* Name cell */
.name-cell { display: flex; align-items: center; gap: 12px; }
.bank-logo {
  width: 36px; height: 36px; border-radius: 8px;
  object-fit: contain; border: 1px solid #e2e8f0;
  flex-shrink: 0;
}
.bank-avatar {
  width: 36px; height: 36px; border-radius: 8px; flex-shrink: 0;
  background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%);
  color: #fff; font-size: 16px; font-weight: 700;
  display: flex; align-items: center; justify-content: center;
}
.bank-name-text { font-weight: 500; transition: color .15s; }

/* BIN */
code {
  font-family: 'Menlo', 'Consolas', monospace;
  background: #f1f5f9; color: #475569;
  padding: 3px 8px; border-radius: 5px; font-size: 12.5px;
}

/* Status badge */
.status-badge {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 4px 11px; border-radius: 20px;
  font-size: 12px; font-weight: 600; white-space: nowrap;
}
.status-badge::before {
  content: ''; width: 6px; height: 6px; border-radius: 50%;
}
.status-badge.active   { background: #dcfce7; color: #15803d; }
.status-badge.active::before { background: #22c55e; }
.status-badge.inactive { background: #fee2e2; color: #b91c1c; }
.status-badge.inactive::before { background: #ef4444; }

/* ── Pagination ─────────────────────────────────────────────────── */
.pagination {
  display: flex; justify-content: center; align-items: center;
  gap: 6px; padding: 24px 0;
}
.page-btn {
  min-width: 36px; height: 36px;
  padding: 0 10px;
  background: #fff;
  border: 1.5px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px; font-weight: 500; color: #334155;
  cursor: pointer; transition: all .15s;
}
.page-btn:hover:not(:disabled) {
  background: #0f172a; color: #fff; border-color: #0f172a;
}
.page-btn.active { background: #2563eb; color: #fff; border-color: #2563eb; }
.page-btn:disabled { opacity: .35; cursor: not-allowed; }

/* Responsive */
@media (max-width: 768px) {
  .topbar { padding: 0 16px; }
  .site-sub { display: none; }
  .filters-row { padding: 16px; flex-wrap: wrap; }
  .table-card { margin: 0 16px; }
  .col-lic { display: none; }
  .col-num { display: none; }
}
</style>
