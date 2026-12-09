// Store global de autenticación y perfil de usuario (Sin localStorage — 100% HttpOnly Cookies)
import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { useApi } from '~/composables/useApi'
import type { UserGiftProfile } from '~/types'

export const useAuthStore = defineStore('auth', () => {
  const { apiFetch } = useApi()

  const currentUser = ref<UserGiftProfile | null>(null)
  const isInitialized = ref(false)
  const isLoading = ref(false)

  const isAuthenticated = computed(() => Boolean(currentUser.value))
  const isProfileComplete = computed(() => Boolean(currentUser.value?.is_profile_complete))

  async function ensureCsrfCookie() {
    try {
      await apiFetch('/health/', { method: 'GET' }, false)
    } catch {
      // Silencioso en caso de que el backend esté iniciando
    }
  }

  async function fetchCurrentUser(): Promise<UserGiftProfile | null> {
    isLoading.value = true
    try {
      const profile = await apiFetch<UserGiftProfile>('/users/me/profile/')
      currentUser.value = profile
      return profile
    } catch {
      currentUser.value = null
      return null
    } finally {
      isInitialized.value = true
      isLoading.value = false
    }
  }

  async function login(payload: { email: string; password: string }) {
    isLoading.value = true
    try {
      await ensureCsrfCookie()
      const response = await apiFetch<{ message: string; user: UserGiftProfile }>(
        '/auth/login/',
        {
          method: 'POST',
          body: payload
        }
      )
      currentUser.value = response.user
      isInitialized.value = true
      return response
    } finally {
      isLoading.value = false
    }
  }

  async function register(payload: {
    email: string
    name: string
    password: string
    avatar_seed?: string
  }) {
    isLoading.value = true
    try {
      await ensureCsrfCookie()
      const response = await apiFetch<{ message: string; user: UserGiftProfile }>(
        '/auth/register/',
        {
          method: 'POST',
          body: payload
        }
      )
      currentUser.value = response.user
      isInitialized.value = true
      return response
    } finally {
      isLoading.value = false
    }
  }

  async function updateGiftProfile(payload: Partial<UserGiftProfile>) {
    isLoading.value = true
    try {
      const updated = await apiFetch<UserGiftProfile>('/users/me/profile/', {
        method: 'PATCH',
        body: payload
      })
      currentUser.value = updated
      return updated
    } finally {
      isLoading.value = false
    }
  }

  async function loginWithMagicToken(token: string) {
    isLoading.value = true
    try {
      await ensureCsrfCookie()
      const response = await apiFetch<{ message: string; user: UserGiftProfile }>(
        `/auth/magic/${encodeURIComponent(token)}/`,
        { method: 'GET' },
        false
      )
      currentUser.value = response.user
      isInitialized.value = true
      return response
    } finally {
      isLoading.value = false
    }
  }

  async function loginWithPhone(payload: { phone: string; pin: string }) {
    isLoading.value = true
    try {
      await ensureCsrfCookie()
      const response = await apiFetch<{ message: string; user: UserGiftProfile }>(
        '/auth/phone-login/',
        {
          method: 'POST',
          body: payload
        },
        false
      )
      currentUser.value = response.user
      isInitialized.value = true
      return response
    } finally {
      isLoading.value = false
    }
  }

  async function logout() {
    isLoading.value = true
    try {
      await apiFetch('/auth/logout/', { method: 'POST' }, false)
    } finally {
      currentUser.value = null
      isLoading.value = false
    }
  }

  return {
    currentUser,
    isInitialized,
    isLoading,
    isAuthenticated,
    isProfileComplete,
    ensureCsrfCookie,
    fetchCurrentUser,
    login,
    loginWithMagicToken,
    loginWithPhone,
    register,
    updateGiftProfile,
    logout
  }
})

