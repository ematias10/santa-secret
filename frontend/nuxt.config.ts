// Configuración principal de Nuxt 3 (Modo SPA + PWA + PrimeVue + Tailwind)
import { CozyPastelChristmasPreset } from './theme/pastel-christmas-preset'

export default defineNuxtConfig({
  compatibilityDate: '2025-01-01',
  // Modo SPA requerido para compatibilidad directa con Capacitor y empaquetado estático
  ssr: false,
  devtools: { enabled: false },

  modules: [
    '@nuxtjs/tailwindcss',
    '@pinia/nuxt',
    '@primevue/nuxt-module',
    '@vite-pwa/nuxt'
  ],

  css: ['~/assets/css/main.css'],

  runtimeConfig: {
    public: {
      apiBaseUrl: process.env.NUXT_PUBLIC_API_BASE_URL || 'http://localhost:8045/api/v1'
    }
  },

  app: {
    head: {
      title: 'Amigo Secreto — Nordic Editorial & Cozy Christmas',
      htmlAttrs: {
        lang: 'es'
      },
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover' },
        { name: 'theme-color', content: '#2C5343' },
        {
          name: 'description',
          content: 'Organiza tu intercambio de regalos y Amigo Secreto con fichas de tallas, deseos, lacre artesanal y diseño nórdico.'
        }
      ],
      link: [
        { rel: 'preconnect', href: 'https://fonts.googleapis.com' },
        { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: '' },
        {
          rel: 'stylesheet',
          href: 'https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,400;1,600&family=DM+Sans:ital,opsz,wght@0,9..40,400..700;1,9..40,400..700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap'
        },
        {
          rel: 'stylesheet',
          href: 'https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200'
        }
      ]
    }
  },

  primevue: {
    options: {
      ripple: true,
      theme: {
        preset: CozyPastelChristmasPreset,
        options: {
          darkModeSelector: '.dark'
        }
      }
    }
  },

  pwa: {
    registerType: 'autoUpdate',
    manifest: {
      name: 'Amigo Secreto Navideño',
      short_name: 'Amigo Secreto',
      description: 'Intercambio de regalos y Amigo Secreto con fichas de tallas y deseos',
      theme_color: '#2C5343',
      background_color: '#FAF7F2',
      display: 'standalone',
      start_url: '/',
      lang: 'es',
      icons: [
        {
          src: '/icon.svg',
          sizes: 'any',
          type: 'image/svg+xml',
          purpose: 'any maskable'
        }
      ]
    },
    workbox: {
      navigateFallback: '/'
    },
    devOptions: {
      enabled: false
    }
  }
})
