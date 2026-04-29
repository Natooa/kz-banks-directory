<template>
  <div class="page">

    <!-- Topbar -->
    <header class="topbar">
      <button class="back-btn" @click="$router.push('/')">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
          <path d="m15 18-6-6 6-6"/>
        </svg>
        Список банков
      </button>
      <button class="btn-logout" @click="logout">Выйти</button>
    </header>

    <!-- Skeleton -->
    <div v-if="loading" class="shell">
      <div class="sk sk-hero"></div>
      <div class="sk-grid">
        <div class="sk sk-card" v-for="i in 8" :key="i"></div>
      </div>
    </div>

    <!-- Error -->
    <div v-else-if="error" class="shell center">
      <div class="err-box">
        <span class="err-icon">⚠</span>
        <p>{{ error }}</p>
        <button class="pill-btn" @click="$router.push('/')">На главную</button>
      </div>
    </div>

    <!-- Content -->
    <div v-else-if="bank" class="shell">

      <!-- ═══ HERO ═══ -->
      <section class="hero">
        <div class="hero-noise"></div>
        <div class="hero-glow"></div>

        <div class="hero-body">
          <div class="avatar-wrap">
            <img v-if="bank.logo" :src="bank.logo" class="avatar-img" alt="logo"/>
            <div v-else class="avatar-letter">{{ bank.name.charAt(0) }}</div>
          </div>

          <div class="hero-text">
            <div class="hero-chips">
              <span :class="['chip-status', bank.status === 'active' ? 'chip-green' : 'chip-red']">
                <i class="pulse" :class="bank.status === 'active' ? 'pulse-green' : 'pulse-red'"></i>
                {{ bank.status === 'active' ? 'Действующий' : 'Недействующий' }}
              </span>
            </div>
            <h1 class="hero-name">{{ bank.name }}</h1>
            <a v-if="bank.website" :href="bank.website" target="_blank" rel="noopener" class="hero-link">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/>
                <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
              </svg>
              {{ displayWebsite }}
            </a>
          </div>
        </div>

        <!-- Stat bar -->
        <div class="stat-bar">
          <div class="stat-item">
            <span class="stat-label">БИН</span>
            <code class="stat-val">{{ bank.bin || '—' }}</code>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <span class="stat-label">Лицензия</span>
            <span class="stat-val">{{ bank.license_number || '—' }}</span>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <span class="stat-label">Дата лицензии</span>
            <span class="stat-val">{{ formatDate(bank.license_date) }}</span>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <span class="stat-label">Статус</span>
            <span class="stat-val">{{ bank.status === 'active' ? 'Действующий' : 'Недействующий' }}</span>
          </div>
        </div>
      </section>

      <!-- ═══ SECTIONS ═══ -->

      <!-- Контактная информация -->
      <section class="info-section">
        <h2 class="section-title">
          <span class="section-icon">📍</span>
          Контактная информация
        </h2>
        <div class="cards-grid">
          <div class="info-card">
            <div class="info-label">Адрес</div>
            <div class="info-value">{{ bank.address || '—' }}</div>
          </div>
          <div class="info-card">
            <div class="info-label">Телефон</div>
            <div class="info-value">{{ bank.phone || '—' }}</div>
          </div>
          <div class="info-card">
            <div class="info-label">Факс</div>
            <div class="info-value">{{ bank.fax || '—' }}</div>
          </div>
          <div class="info-card">
            <div class="info-label">E-mail</div>
            <div class="info-value">
              <a v-if="bank.email" :href="'mailto:' + bank.email" class="text-link">{{ bank.email }}</a>
              <span v-else>—</span>
            </div>
          </div>
          <div class="info-card info-card-wide">
            <div class="info-label">Официальный сайт</div>
            <div class="info-value">
              <a v-if="bank.website" :href="bank.website" target="_blank" class="text-link">{{ bank.website }}</a>
              <span v-else>—</span>
            </div>
          </div>
        </div>
      </section>

      <!-- Руководство -->
      <section class="info-section">
        <h2 class="section-title">
          <span class="section-icon">👤</span>
          Руководство
        </h2>
        <div class="people-grid">
          <div class="person-card" v-if="bank.board_chairman">
            <div class="person-role">Председатель Совета директоров</div>
            <div class="person-name">{{ bank.board_chairman }}</div>
          </div>
          <div class="person-card" v-if="bank.head">
            <div class="person-role">Председатель Правления</div>
            <div class="person-name">{{ bank.head }}</div>
          </div>
          <div class="person-card" v-if="bank.chief_accountant">
            <div class="person-role">Главный бухгалтер</div>
            <div class="person-name">{{ bank.chief_accountant }}</div>
          </div>
        </div>

        <div v-if="bank.board_members" class="text-card">
          <div class="info-label">Совет директоров</div>
          <div class="info-value">{{ bank.board_members }}</div>
        </div>
        <div v-if="bank.management_board" class="text-card">
          <div class="info-label">Члены Правления</div>
          <div class="info-value">{{ bank.management_board }}</div>
        </div>
      </section>

      <!-- Лицензии -->
      <section class="info-section">
        <h2 class="section-title">
          <span class="section-icon">📄</span>
          Лицензии и разрешения
        </h2>
        <div class="lic-grid">
          <div class="lic-card" v-if="bank.license_number">
            <div class="lic-type">Банковская лицензия</div>
            <div class="lic-num">№ {{ bank.license_number }}</div>
            <div class="lic-date" v-if="bank.license_date">от {{ formatDate(bank.license_date) }}</div>
          </div>
          <div class="lic-card" v-if="bank.custodian_license">
            <div class="lic-type">Кастодиан</div>
            <div class="lic-num">{{ bank.custodian_license }}</div>
          </div>
          <div class="lic-card" v-if="bank.broker_license">
            <div class="lic-type">Брокеры-дилеры</div>
            <div class="lic-num">{{ bank.broker_license }}</div>
          </div>
        </div>
      </section>

      <!-- Структура собственности -->
      <section class="info-section">
        <h2 class="section-title">
          <span class="section-icon">🏛</span>
          Структура собственности
        </h2>
        <div class="ownership-grid">
          <div class="text-card" v-if="bank.founders">
            <div class="info-label">Крупные участники</div>
            <div class="info-value">{{ bank.founders }}</div>
          </div>
          <div class="text-card" v-if="bank.banking_holdings">
            <div class="info-label">Банковские холдинги</div>
            <div class="info-value">{{ bank.banking_holdings }}</div>
          </div>
          <div class="text-card" v-if="bank.banking_conglomerates">
            <div class="info-label">Банковские конгломераты</div>
            <div class="info-value">{{ bank.banking_conglomerates }}</div>
          </div>
        </div>
      </section>

    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: 'auth' })

const route = useRoute()
const router = useRouter()
const { request } = useApi()
const authStore = useAuthStore()

const bank = ref<any>(null)
const loading = ref(true)
const error = ref('')

const formatDate = (d: string | null) =>
  d ? new Date(d).toLocaleDateString('ru-RU', { day: '2-digit', month: 'long', year: 'numeric' }) : '—'

const displayWebsite = computed(() => {
  if (!bank.value?.website) return ''
  return bank.value.website.replace(/^https?:\/\//, '').replace(/\/$/, '')
})

onMounted(async () => {
  try {
    const res = await request(`/banks/${route.params.id}/`)
    if (!res.ok) throw new Error('Банк не найден')
    bank.value = await res.json()
  } catch (e: any) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})

const logout = () => {
  authStore.logout()
  router.push('/login')
}
</script>

<style scoped>
/* ─── Base ─────────────────────────────────────────────────── */
.page {
  min-height: 100vh;
  background: #f8fafc;
  font-family: 'Segoe UI', system-ui, sans-serif;
}

.shell {
  max-width: 960px;
  margin: 0 auto;
  padding: 28px 20px 60px;
}

/* ─── Topbar ────────────────────────────────────────────────── */
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px;
  height: 60px;
  background: #0f172a;
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: 0 1px 0 rgba(255,255,255,.06);
}

.back-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  background: none;
  border: none;
  color: #94a3b8;
  font-size: 14px;
  cursor: pointer;
  padding: 0;
  transition: color .15s;
}
.back-btn:hover { color: #fff; }

.btn-logout {
  padding: 7px 16px;
  background: rgba(255,255,255,.07);
  color: #94a3b8;
  border: 1px solid rgba(255,255,255,.1);
  border-radius: 8px;
  font-size: 13px;
  cursor: pointer;
  transition: all .15s;
}
.btn-logout:hover { background: rgba(255,255,255,.13); color: #fff; }

/* ─── Hero ──────────────────────────────────────────────────── */
.hero {
  position: relative;
  background: #0f172a;
  border-radius: 20px;
  overflow: hidden;
  margin-bottom: 20px;
  box-shadow: 0 12px 40px rgba(15,23,42,.3);
}

.hero-noise {
  position: absolute;
  inset: 0;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.04'/%3E%3C/svg%3E");
  opacity: .5;
  pointer-events: none;
}

.hero-glow {
  position: absolute;
  width: 500px;
  height: 300px;
  right: -100px;
  top: -80px;
  background: radial-gradient(circle, rgba(59,130,246,.18) 0%, transparent 70%);
  pointer-events: none;
}

.hero-body {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 24px;
  padding: 36px 36px 28px;
}

/* Avatar */
.avatar-wrap { flex-shrink: 0; }

.avatar-img,
.avatar-letter {
  width: 80px;
  height: 80px;
  border-radius: 16px;
  border: 1.5px solid rgba(255,255,255,.12);
}
.avatar-img { object-fit: contain; background: rgba(255,255,255,.07); padding: 8px; }
.avatar-letter {
  background: linear-gradient(135deg, #1d4ed8, #3b82f6);
  color: #fff;
  font-size: 38px;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Hero text */
.hero-chips { margin-bottom: 10px; }

.chip-status {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 5px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: .3px;
}
.chip-green { background: rgba(34,197,94,.15); color: #4ade80; }
.chip-red   { background: rgba(239,68,68,.15);  color: #f87171; }

.pulse {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  flex-shrink: 0;
}
.pulse-green { background: #22c55e; box-shadow: 0 0 0 3px rgba(34,197,94,.2); animation: blink 2s ease-in-out infinite; }
.pulse-red   { background: #ef4444; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:.4} }

.hero-name {
  color: #fff;
  font-size: 22px;
  font-weight: 700;
  margin: 0 0 12px;
  line-height: 1.3;
}

.hero-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: #7dd3fc;
  font-size: 13px;
  text-decoration: none;
}
.hero-link:hover { text-decoration: underline; }

/* Stat bar */
.stat-bar {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  border-top: 1px solid rgba(255,255,255,.07);
  padding: 0 36px;
  background: rgba(255,255,255,.03);
}

.stat-item {
  display: flex;
  flex-direction: column;
  padding: 16px 0;
  flex: 1;
}

.stat-divider {
  width: 1px;
  height: 36px;
  background: rgba(255,255,255,.09);
  margin: 0 20px;
  flex-shrink: 0;
}

.stat-label {
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: .8px;
  color: #475569;
  margin-bottom: 4px;
}

.stat-val {
  font-size: 14px;
  font-weight: 600;
  color: #e2e8f0;
}

code.stat-val {
  font-family: 'Menlo', monospace;
  background: rgba(255,255,255,.08);
  padding: 3px 8px;
  border-radius: 6px;
  font-size: 13px;
  color: #93c5fd;
  width: fit-content;
}

/* ─── Sections ──────────────────────────────────────────────── */
.info-section {
  margin-bottom: 20px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: .6px;
  color: #64748b;
  margin: 0 0 12px;
}

.section-icon { font-size: 16px; }

/* ─── Cards grid ────────────────────────────────────────────── */
.cards-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

.info-card {
  background: #fff;
  border-radius: 12px;
  padding: 18px 20px;
  border: 1px solid #e2e8f0;
  transition: box-shadow .15s;
}
.info-card:hover { box-shadow: 0 4px 16px rgba(0,0,0,.07); }
.info-card-wide { grid-column: span 2; }

.info-label {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: .6px;
  color: #94a3b8;
  margin-bottom: 6px;
}

.info-value {
  font-size: 14px;
  color: #1e293b;
  font-weight: 500;
  line-height: 1.5;
}

.text-link {
  color: #2563eb;
  text-decoration: none;
  font-weight: 500;
}
.text-link:hover { text-decoration: underline; }

/* ─── People grid ───────────────────────────────────────────── */
.people-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-bottom: 10px;
}

.person-card {
  background: #fff;
  border-radius: 12px;
  padding: 18px 20px;
  border: 1px solid #e2e8f0;
  border-left: 3px solid #3b82f6;
  transition: box-shadow .15s;
}
.person-card:hover { box-shadow: 0 4px 16px rgba(0,0,0,.07); }

.person-role {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: .5px;
  color: #94a3b8;
  margin-bottom: 8px;
}

.person-name {
  font-size: 14px;
  font-weight: 600;
  color: #1e293b;
  line-height: 1.4;
}

/* Text cards (wide) */
.text-card {
  background: #fff;
  border-radius: 12px;
  padding: 18px 20px;
  border: 1px solid #e2e8f0;
  margin-bottom: 10px;
}
.text-card:last-child { margin-bottom: 0; }

/* ─── Licenses ──────────────────────────────────────────────── */
.lic-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.lic-card {
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid rgba(255,255,255,.08);
}

.lic-type {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: .6px;
  color: #475569;
  margin-bottom: 8px;
}

.lic-num {
  font-size: 15px;
  font-weight: 700;
  color: #e2e8f0;
  font-family: 'Menlo', monospace;
  margin-bottom: 4px;
}

.lic-date {
  font-size: 12px;
  color: #64748b;
}

/* ─── Ownership ─────────────────────────────────────────────── */
.ownership-grid { display: flex; flex-direction: column; gap: 10px; }

/* ─── Skeleton ──────────────────────────────────────────────── */
.sk {
  border-radius: 12px;
  background: linear-gradient(90deg, #e2e8f0 25%, #f1f5f9 50%, #e2e8f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.3s infinite;
}
@keyframes shimmer { to { background-position: -200% 0; } }
.sk-hero { height: 220px; border-radius: 20px; margin-bottom: 20px; }
.sk-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.sk-card { height: 80px; }

/* ─── Error ─────────────────────────────────────────────────── */
.center { display: flex; align-items: center; justify-content: center; min-height: 60vh; }
.err-box {
  text-align: center;
  background: #fff;
  border-radius: 16px;
  padding: 48px;
  border: 1px solid #e2e8f0;
}
.err-icon { font-size: 40px; display: block; margin-bottom: 12px; }
.err-box p { color: #64748b; margin-bottom: 20px; }
.pill-btn {
  padding: 10px 24px;
  background: #0f172a;
  color: #fff;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
}

/* ─── Responsive ────────────────────────────────────────────── */
@media (max-width: 680px) {
  .hero-body { flex-direction: column; gap: 16px; padding: 24px 20px 20px; }
  .stat-bar { flex-wrap: wrap; padding: 0 20px; gap: 0; }
  .stat-item { flex: 0 0 50%; padding: 12px 0; }
  .stat-divider { display: none; }
  .cards-grid,
  .people-grid,
  .lic-grid { grid-template-columns: 1fr; }
  .info-card-wide { grid-column: span 1; }
}
</style>
