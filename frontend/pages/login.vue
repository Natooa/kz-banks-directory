<template>
  <div class="auth-wrapper">
    <div class="auth-card">
      <div class="auth-logo">🏦</div>
      <h1>Банки РК</h1>
      <p class="auth-subtitle">Справочник банков второго уровня</p>

      <div class="tabs">
        <button :class="['tab', { active: mode === 'login' }]" @click="mode = 'login'">Вход</button>
        <button :class="['tab', { active: mode === 'register' }]" @click="mode = 'register'">Регистрация</button>
      </div>

      <form @submit.prevent="handleSubmit">
        <div v-if="mode === 'register'" class="form-group">
          <label>Имя пользователя</label>
          <input v-model="form.username" type="text" placeholder="username" required />
        </div>
        <div class="form-group">
          <label>Email</label>
          <input v-model="form.email" type="email" placeholder="email@example.com" required />
        </div>
        <div class="form-group">
          <label>Пароль</label>
          <input v-model="form.password" type="password" placeholder="••••••••" required />
        </div>
        <div v-if="mode === 'register'" class="form-group">
          <label>Подтвердите пароль</label>
          <input v-model="form.password2" type="password" placeholder="••••••••" required />
        </div>

        <div v-if="error" class="error-msg">{{ error }}</div>

        <button type="submit" class="btn-primary" :disabled="loading">
          {{ loading ? 'Загрузка...' : (mode === 'login' ? 'Войти' : 'Зарегистрироваться') }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: false })

const authStore = useAuthStore()
const config = useRuntimeConfig()

const mode = ref<'login' | 'register'>('login')
const loading = ref(false)
const error = ref('')
const form = reactive({ email: '', username: '', password: '', password2: '' })

const handleSubmit = async () => {
  loading.value = true
  error.value = ''
  try {
    if (mode.value === 'login') {
      const res = await fetch(`${config.public.apiBase}/auth/login/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: form.email, password: form.password }),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Ошибка входа')
      authStore.setTokens(data.access, data.refresh)
      authStore.user = data.user
      navigateTo('/')
    } else {
      const res = await fetch(`${config.public.apiBase}/auth/register/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(JSON.stringify(data))
      mode.value = 'login'
      error.value = '✅ Зарегистрирован! Войдите в систему'
    }
  } catch (e: any) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-wrapper {
  min-height: 100vh; display: flex; align-items: center;
  justify-content: center; background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
}
.auth-card {
  background: white; border-radius: 16px; padding: 40px;
  width: 100%; max-width: 420px; box-shadow: 0 20px 60px rgba(0,0,0,0.3);
}
.auth-logo { font-size: 48px; text-align: center; margin-bottom: 8px; }
h1 { text-align: center; font-size: 24px; color: #1a1a2e; }
.auth-subtitle { text-align: center; color: #888; font-size: 14px; margin-bottom: 24px; }
.tabs { display: flex; background: #f0f2f5; border-radius: 8px; padding: 4px; margin-bottom: 24px; }
.tab { flex: 1; padding: 8px; border: none; background: none; cursor: pointer;
  border-radius: 6px; font-size: 14px; color: #666; transition: all 0.2s; }
.tab.active { background: white; color: #1a1a2e; font-weight: 600;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
.form-group { margin-bottom: 16px; }
.form-group label { display: block; font-size: 13px; color: #555; margin-bottom: 6px; }
.form-group input { width: 100%; padding: 10px 14px; border: 1.5px solid #e0e0e0;
  border-radius: 8px; font-size: 15px; outline: none; transition: border 0.2s; }
.form-group input:focus { border-color: #3b82f6; }
.btn-primary { width: 100%; padding: 12px; background: #1a1a2e; color: white;
  border: none; border-radius: 8px; font-size: 16px; cursor: pointer;
  font-weight: 600; transition: opacity 0.2s; margin-top: 8px; }
.btn-primary:hover { opacity: 0.9; }
.btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }
.error-msg { color: #e53e3e; font-size: 13px; margin-bottom: 8px; padding: 8px;
  background: #fff5f5; border-radius: 6px; border-left: 3px solid #e53e3e; }
</style>
