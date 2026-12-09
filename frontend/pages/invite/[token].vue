<script setup lang="ts">
// Vista de Invitación Pública (/invite/[token].vue) — Estética de sobre navideño en crema y salvia
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '~/stores/auth'
import { useGroupStore } from '~/stores/groups'
import type { PublicInvitePreview } from '~/types'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const groupStore = useGroupStore()

const tokenParam = computed(() => String(route.params.token || ''))

const inviteData = ref<PublicInvitePreview | null>(null)
const isLoading = ref(true)
const errorMessage = ref('')
const isJoining = ref(false)
const joinFeedback = ref('')

const authMode = ref<'register' | 'login'>('register')
const authForm = reactive({
  name: '',
  email: '',
  password: ''
})

onMounted(async () => {
  await loadInvite()
})

async function loadInvite() {
  isLoading.value = true
  errorMessage.value = ''
  try {
    inviteData.value = await groupStore.fetchInvitePreview(tokenParam.value)
  } catch (err: any) {
    errorMessage.value =
      err?.data?.detail ||
      'No encontramos esta invitación navideña. Verifica que el código o enlace sea correcto.'
  } finally {
    isLoading.value = false
  }
}

function formatCLP(amount: number): string {
  return new Intl.NumberFormat('es-CL', {
    style: 'currency',
    currency: 'CLP',
    maximumFractionDigits: 0
  }).format(amount)
}

async function handleJoinGroup() {
  if (!inviteData.value) return
  isJoining.value = true
  errorMessage.value = ''
  try {
    if (!authStore.isAuthenticated) {
      if (authMode.value === 'register') {
        await authStore.register({
          name: authForm.name.trim(),
          email: authForm.email.trim(),
          password: authForm.password
        })
      } else {
        await authStore.login({
          email: authForm.email.trim(),
          password: authForm.password
        })
      }
    }

    const res = await groupStore.joinGroupByInvite(inviteData.value.invite_token)
    joinFeedback.value = res.message
    if (res.membership_status === 'APPROVED') {
      await router.push(`/groups/${res.group_id}`)
    }
  } catch (err: any) {
    const data = err?.data
    errorMessage.value =
      data?.detail ||
      data?.email?.[0] ||
      data?.non_field_errors?.[0] ||
      'No pudimos unirte al grupo en este momento.'
  } finally {
    isJoining.value = false
  }
}
</script>

<template>
  <div class="py-3 space-y-5">
    <div
      v-if="isLoading"
      class="rounded-3xl bg-white border border-[#E6DEC8] p-8 text-center text-sm text-[#5C6E64] shadow-gift-card"
    >
      Abriendo sobre de invitación... 💌
    </div>

    <div
      v-else-if="errorMessage && !inviteData"
      class="rounded-3xl bg-[#FFE4E6] border border-[#FECDD3] p-6 text-center space-y-3"
    >
      <div class="text-3xl">🕯️</div>
      <h2 class="text-base font-heading font-bold text-[#9E3B42]">
        Invitación no encontrada
      </h2>
      <p class="text-xs text-[#843137]">{{ errorMessage }}</p>
      <NuxtLink
        to="/"
        class="inline-block px-4 py-2 rounded-xl bg-white border border-[#E6DEC8] text-xs font-bold text-[#1E2D24]"
      >
        Volver al inicio
      </NuxtLink>
    </div>

    <!-- Tarjeta estilo Sobre de Invitación Navideña -->
    <div
      v-else-if="inviteData"
      class="relative rounded-3xl bg-white border-2 border-[#E6DEC8] shadow-gift-card overflow-hidden"
    >
      <!-- Solapa superior del sobre en tono salvia pastel -->
      <div class="bg-[#D8EFE3] border-b border-[#B5DFCA] px-6 py-5 text-center space-y-1.5">
        <div class="w-12 h-12 mx-auto rounded-2xl bg-white border border-[#4A8B71]/30 flex items-center justify-center text-2xl shadow-sm">
          💌
        </div>
        <span class="inline-block text-[11px] font-bold uppercase tracking-wider text-[#285A46]">
          Invitación Especial de Intercambio
        </span>
        <p class="text-xs text-[#285A46] font-medium">
          <strong>{{ inviteData.created_by_name }}</strong> te invita a participar en:
        </p>
      </div>

      <!-- Cuerpo del sobre en tonos crema -->
      <div class="p-6 bg-[#FDFBF7] space-y-5 text-center">
        <div class="space-y-2">
          <h1 class="text-2xl font-heading font-extrabold text-[#1E2D24]">
            {{ inviteData.group_name }}
          </h1>
          <p v-if="inviteData.description" class="text-xs text-[#5C6E64] max-w-xs mx-auto">
            "{{ inviteData.description }}"
          </p>
        </div>

        <!-- Píldora color gold-champagne para el rango de presupuesto -->
        <div class="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-[#FEF3C7] border border-[#D4A359]/50 text-[#8C6223] text-xs font-bold shadow-sm">
          <span>✨ Presupuesto:</span>
          <span>{{ formatCLP(inviteData.budget_min) }} – {{ formatCLP(inviteData.budget_max) }}</span>
        </div>

        <!-- Metadatos públicos mínimos (Sin exponer miembros ni fichas) -->
        <div class="grid grid-cols-2 gap-3 text-left">
          <div class="p-3 rounded-2xl bg-[#F4EFE6] border border-[#E6DEC8]">
            <span class="block text-[11px] text-[#5C6E64]">Fecha del Evento</span>
            <strong class="text-sm font-bold text-[#1E2D24]">📅 {{ inviteData.event_date }}</strong>
          </div>
          <div class="p-3 rounded-2xl bg-[#F4EFE6] border border-[#E6DEC8]">
            <span class="block text-[11px] text-[#5C6E64]">Participantes unidos</span>
            <strong class="text-sm font-bold text-[#1E2D24]">👥 {{ inviteData.member_count }} personas</strong>
          </div>
        </div>

        <!-- Si el usuario no ha iniciado sesión, formulario rápido integrado -->
        <div
          v-if="!authStore.isAuthenticated"
          class="text-left p-4 rounded-2xl bg-white border border-[#E6DEC8] space-y-3"
        >
          <div class="flex items-center justify-between">
            <span class="text-xs font-bold text-[#1E2D24]">
              {{ authMode === 'register' ? 'Tus datos para participar' : 'Inicia sesión para unirte' }}
            </span>
            <button
              type="button"
              class="text-xs font-semibold text-[#4A8B71] underline"
              @click="authMode = authMode === 'register' ? 'login' : 'register'"
            >
              {{ authMode === 'register' ? 'Ya tengo cuenta' : 'Crear cuenta nueva' }}
            </button>
          </div>

          <input
            v-if="authMode === 'register'"
            v-model="authForm.name"
            type="text"
            required
            placeholder="Tu nombre (Ej: Sofía)"
            class="w-full px-3.5 py-2 rounded-xl bg-[#FDFBF7] border border-[#E6DEC8] text-sm"
          />
          <input
            v-model="authForm.email"
            type="email"
            required
            placeholder="Tu correo electrónico"
            class="w-full px-3.5 py-2 rounded-xl bg-[#FDFBF7] border border-[#E6DEC8] text-sm"
          />
          <input
            v-model="authForm.password"
            type="password"
            required
            placeholder="Contraseña"
            class="w-full px-3.5 py-2 rounded-xl bg-[#FDFBF7] border border-[#E6DEC8] text-sm"
          />
        </div>

        <p
          v-if="errorMessage"
          class="text-xs font-medium text-[#9E3B42] bg-[#FFE4E6] px-3 py-2 rounded-xl"
        >
          {{ errorMessage }}
        </p>

        <p
          v-if="joinFeedback"
          class="text-xs font-semibold text-[#285A46] bg-[#D8EFE3] px-3 py-2.5 rounded-xl"
        >
          {{ joinFeedback }}
        </p>

        <!-- CTA Principal en #4A8B71 -->
        <button
          type="button"
          :disabled="isJoining || inviteData.status !== 'OPEN'"
          class="w-full py-3.5 rounded-xl bg-[#4A8B71] hover:bg-[#3B725C] text-white font-heading font-bold text-sm shadow-sm transition-colors disabled:opacity-50"
          @click="handleJoinGroup"
        >
          {{
            inviteData.status !== 'OPEN'
              ? 'Este grupo ya cerró sus inscripciones'
              : isJoining
                ? 'Uniéndote al intercambio...'
                : 'Unirme al Intercambio 🎄'
          }}
        </button>
      </div>
    </div>
  </div>
</template>

