export default defineNuxtRouteMiddleware(() => {
  const authStore = useAuthStore()

  if (process.client) {
    authStore.loadFromStorage()
  }

  if (!authStore.isAuthenticated) {
    return navigateTo('/login')
  }
})
