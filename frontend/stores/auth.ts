import { defineStore } from 'pinia'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    accessToken: null as string | null,
    refreshToken: null as string | null,
  }),

  getters: {
    isAuthenticated: (state) => !!state.accessToken,
  },

  actions: {
    setTokens(access: string, refresh: string) {
      this.accessToken = access
      this.refreshToken = refresh
      if (process.client) {
        localStorage.setItem('access', access)
        localStorage.setItem('refresh', refresh)
      }
    },

    logout() {
      this.accessToken = null
      this.refreshToken = null
      if (process.client) {
        localStorage.removeItem('access')
        localStorage.removeItem('refresh')
      }
    },

    hydrate() {
      if (process.client) {
        const access = localStorage.getItem('access')
        const refresh = localStorage.getItem('refresh')

        if (access) this.accessToken = access
        if (refresh) this.refreshToken = refresh
      }
    },

    loadFromStorage() {
      this.hydrate()
    },
  },
})
