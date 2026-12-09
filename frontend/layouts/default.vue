<script setup lang="ts">
// Layout Mobile-First PWA con Menú Inferior de Alto Relieve y botones táctiles
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '~/stores/auth'

const authStore = useAuthStore()
const route = useRoute()

const showPwaBanner = ref(false)
const deferredPrompt = ref<any>(null)

onMounted(() => {
  if (typeof window !== 'undefined') {
    const isDismissed = localStorage.getItem('santa_pwa_dismissed') === 'true'
    const isStandalone =
      window.matchMedia('(display-mode: standalone)').matches ||
      (window.navigator as any)?.standalone === true

    if (!isDismissed && !isStandalone) {
      showPwaBanner.value = true
    }

    window.addEventListener('beforeinstallprompt', (e: Event) => {
      e.preventDefault()
      deferredPrompt.value = e
      if (!isDismissed && !isStandalone) {
        showPwaBanner.value = true
      }
    })
  }
})

async function handleInstallPwa() {
  if (deferredPrompt.value) {
    deferredPrompt.value.prompt()
    await deferredPrompt.value.userChoice
    deferredPrompt.value = null
  }
  dismissPwaBanner()
}

function dismissPwaBanner() {
  showPwaBanner.value = false
  if (typeof window !== 'undefined') {
    localStorage.setItem('santa_pwa_dismissed', 'true')
  }
}

const isGroupsRoute = computed(
  () => route.path === '/' || route.path.startsWith('/groups') || route.path.startsWith('/invite')
)
const isGiftProfileRoute = computed(() => route.path.startsWith('/my-gift-profile'))
const isUserProfileRoute = computed(() => route.path.startsWith('/profile'))
</script>

<template>
  <div class="min-h-screen bg-[#F8F5EE] text-[#1A241E] relative font-body selection:bg-[#D2EBDC]">
    <div class="max-w-[460px] mx-auto min-h-screen flex flex-col relative z-10 pb-28">
      <!-- Banner PWA discreto, sin colisiones y desestimable -->
      <div
        v-if="showPwaBanner"
        class="bg-[#F4EFE6] border-b border-[#D8C7B0] px-3 py-2 flex items-center justify-between gap-2 text-xs"
      >
        <button
          type="button"
          class="flex items-center gap-2 text-left text-[#1A241E] flex-1 min-w-0"
          @click="handleInstallPwa"
        >
          <span class="text-lg shrink-0">📲</span>
          <div class="min-w-0">
            <span class="font-extrabold text-[#14422E] block truncate">Instalar aplicación</span>
            <span class="text-[11px] text-[#57534E] block truncate">Úsala rápido y sin conexión</span>
          </div>
        </button>
        <div class="flex items-center gap-1.5 shrink-0">
          <button
            type="button"
            class="bg-[#245842] text-white font-bold text-[11px] px-2.5 py-1 rounded-lg shadow-sm hover:bg-[#183F2F] active:scale-95 transition-all"
            @click="handleInstallPwa"
          >
            Instalar
          </button>
          <button
            type="button"
            class="text-[#57534E] hover:text-[#1A241E] w-7 h-7 flex items-center justify-center rounded-lg font-bold text-xs hover:bg-[#E8DFC8] active:scale-95 transition-all"
            aria-label="Cerrar aviso de instalación"
            @click="dismissPwaBanner"
          >
            ✕
          </button>
        </div>
      </div>

      <!-- Cabecera sólida, sin desbordes y adaptativa a móviles estrechos -->
      <header class="sticky top-0 w-full z-40 bg-[#F8F5EE] border-b-2 border-[#D8C7B0] shadow-[0_2px_8px_rgba(26,36,30,0.04)]">
        <div class="h-14 sm:h-16 px-3 sm:px-4 flex items-center justify-between gap-2 overflow-hidden">
          <!-- Logo & Título -->
          <NuxtLink to="/" class="flex items-center gap-2 sm:gap-2.5 min-w-0 shrink">
            <div class="w-9 h-9 sm:w-10 sm:h-10 rounded-xl bg-[#245842] text-white flex items-center justify-center text-lg sm:text-xl shrink-0 shadow-sm border border-[#183F2F]">
              🎄
            </div>
            <div class="flex flex-col justify-center min-w-0">
              <span class="text-[10px] font-extrabold tracking-wider text-[#844322] uppercase leading-none hidden min-[400px]:block">
                Navidad 2026
              </span>
              <span class="text-base sm:text-lg font-extrabold text-[#1A241E] tracking-tight leading-tight truncate">
                Amigo Secreto
              </span>
            </div>
          </NuxtLink>

          <!-- Estado y Avatar -->
          <div v-if="authStore.currentUser" class="flex items-center gap-1.5 sm:gap-2 shrink-0">
            <NuxtLink to="/my-gift-profile" class="shrink-0" title="Ver o completar mi ficha de regalos">
              <ProfileStatusBadge :is-complete="authStore.currentUser.is_profile_complete" compact />
            </NuxtLink>
            <NuxtLink
              to="/profile"
              class="w-10 h-10 rounded-full flex items-center justify-center border-2 border-[#C99742] shadow-sm bg-white shrink-0 hover:scale-105 active:scale-95 transition-transform"
              title="Mi perfil de usuario"
            >
              <AvatarBadge
                :seed="authStore.currentUser.avatar_seed"
                :name="authStore.currentUser.name"
                size="sm"
              />
            </NuxtLink>
          </div>
        </div>
      </header>

      <!-- Contenido principal -->
      <main class="flex-1 px-4 pt-4 pb-6">
        <slot />
      </main>

      <!-- BARRA DE NAVEGACIÓN INFERIOR (BOTONES CLAROS, RELIEVE Y GRAN TAMAÑO) -->
      <nav
        v-if="authStore.isAuthenticated"
        class="fixed bottom-0 left-0 right-0 z-50 pointer-events-none"
      >
        <div class="max-w-[460px] mx-auto px-4 pb-3 pointer-events-auto">
          <div class="bg-white rounded-2xl p-2 shadow-[0_8px_24px_rgba(26,36,30,0.15)] border-2 border-[#D8C7B0] flex justify-around items-center">
            <!-- 1. Tab Grupos -->
            <NuxtLink
              to="/"
              class="flex flex-col items-center justify-center py-2 px-3 rounded-xl transition-all min-w-[95px]"
              :class="
                isGroupsRoute
                  ? 'bg-[#245842] text-white font-extrabold shadow-sm'
                  : 'text-[#4E5E55] hover:bg-[#F2ECE1] font-bold'
              "
            >
              <span class="material-symbols-outlined text-[24px]">cottage</span>
              <span class="text-xs tracking-tight mt-0.5">Grupos</span>
            </NuxtLink>

            <!-- 2. Tab Mi Ficha -->
            <NuxtLink
              to="/my-gift-profile"
              class="relative flex flex-col items-center justify-center py-2 px-3 rounded-xl transition-all min-w-[95px]"
              :class="
                isGiftProfileRoute
                  ? 'bg-[#245842] text-white font-extrabold shadow-sm'
                  : 'text-[#4E5E55] hover:bg-[#F2ECE1] font-bold'
              "
            >
              <span class="material-symbols-outlined text-[24px]">featured_seasonal_and_gifts</span>
              <span class="text-xs tracking-tight mt-0.5">Mi Ficha</span>
              <span
                v-if="!authStore.currentUser?.is_profile_complete"
                class="absolute top-1.5 right-4 w-3 h-3 rounded-full bg-[#9E2A2B] ring-2 ring-white"
                title="Faltan tus tallas"
              />
            </NuxtLink>

            <!-- 3. Tab Perfil -->
            <NuxtLink
              to="/profile"
              class="flex flex-col items-center justify-center py-2 px-3 rounded-xl transition-all min-w-[95px]"
              :class="
                isUserProfileRoute
                  ? 'bg-[#245842] text-white font-extrabold shadow-sm'
                  : 'text-[#4E5E55] hover:bg-[#F2ECE1] font-bold'
              "
            >
              <span class="material-symbols-outlined text-[24px]">person_heart</span>
              <span class="text-xs tracking-tight mt-0.5">Perfil</span>
            </NuxtLink>
          </div>
        </div>
      </nav>
    </div>
  </div>
</template>
