// Wrapper personalizado de $fetch con soporte de cookies HttpOnly, CSRF y refresco silencioso

function readCsrfCookie(): string | null {
  if (typeof document === 'undefined') return null
  const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]*)/)
  return match ? decodeURIComponent(match[1]) : null
}

export function useApi() {
  const config = useRuntimeConfig()
  
  // En producción (HTTPS o proxy inverso en /api/v1) respetamos config.public.apiBaseUrl.
  // En desarrollo local/LAN (puertos 3045 o 3000 por HTTP), apuntamos al backend en :8045.
  let baseURL = config.public.apiBaseUrl
  if (typeof window !== 'undefined') {
    const isLocalDevPort = ['3045', '3000'].includes(window.location.port)
    if (window.location.protocol === 'http:' && isLocalDevPort && !baseURL.startsWith('/')) {
      baseURL = `${window.location.protocol}//${window.location.hostname}:8045/api/v1`
    }
  }

  async function apiFetch<T>(
    endpoint: string,
    options: Record<string, any> = {},
    retryOnUnauthorized = true
  ): Promise<T> {
    const method = (options.method || 'GET').toUpperCase()
    const headers: Record<string, string> = {
      Accept: 'application/json',
      ...(options.headers || {})
    }

    if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(method)) {
      const csrfToken = readCsrfCookie()
      if (csrfToken) {
        headers['X-CSRFToken'] = csrfToken
      }
    }

    try {
      return await $fetch<T>(endpoint, {
        baseURL,
        credentials: 'include',
        ...options,
        headers
      })
    } catch (error: any) {
      const statusCode = error?.response?.status || error?.statusCode
      const isAuthEndpoint =
        endpoint.includes('/auth/login/') ||
        endpoint.includes('/auth/register/') ||
        endpoint.includes('/auth/refresh/')

      if (statusCode === 401 && retryOnUnauthorized && !isAuthEndpoint) {
        try {
          await $fetch('/auth/refresh/', {
            baseURL,
            method: 'POST',
            credentials: 'include'
          })
          return await apiFetch<T>(endpoint, options, false)
        } catch {
          throw error
        }
      }
      throw error
    }
  }

  return {
    apiFetch,
    baseURL
  }
}

