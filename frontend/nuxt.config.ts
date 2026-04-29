export default defineNuxtConfig({
  devtools: { enabled: false },

  modules: ['@pinia/nuxt'],

  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:8000/api',
    },
  },

  css: ['~/assets/css/main.css'],

  ssr: false,
})
