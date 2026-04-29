import { useAuthStore } from '~/stores/auth'

export const useApi = () => {
  const config = useRuntimeConfig()
  const authStore = useAuthStore()

  const makeRequest = async (url: string, options: any = {}, token?: string | null) => {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...options.headers,
    }

    if (token) {
      headers.Authorization = `Bearer ${token}`
    }

    return fetch(`${config.public.apiBase}${url}`, { ...options, headers })
  }

  const tryRefresh = async (): Promise<boolean> => {
    if (!authStore.refreshToken) return false

    try {
      const res = await fetch(`${config.public.apiBase}/auth/refresh/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh: authStore.refreshToken }),
      })

      if (!res.ok) return false

      const data = await res.json()
      authStore.setTokens(data.access, authStore.refreshToken!)
      return true
    } catch {
      return false
    }
  }

  const request = async (url: string, options: any = {}): Promise<Response> => {
    authStore.hydrate()

    let response = await makeRequest(url, options, authStore.accessToken)

    if (response.status === 401) {
      const refreshed = await tryRefresh()

      if (refreshed) {
        response = await makeRequest(url, options, authStore.accessToken)
      } else {
        authStore.logout()
        await navigateTo('/login')
      }
    }

    return response
  }

  return { request }
}
