<script setup lang="ts">
// Acceso simple para familiares con número de teléfono y PIN de 4 dígitos
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '~/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const form = reactive({
  phone: '',
  pin: ''
})
const errorMessage = ref('')
const isSubmitting = ref(false)

async function handleSubmit() {
  errorMessage.value = ''
  if (!form.phone.trim() || form.pin.trim().length < 4) {
    errorMessage.value = 'Escribe tu número de teléfono y tu PIN de 4 dígitos.'
    return
  }

  isSubmitting.value = true
  try {
    await authStore.loginWithPhone({
      phone: form.phone.trim(),
      pin: form.pin.trim()
    })
    await router.push('/mi-amigo')
  } catch (err: any) {
    const data = err?.data
    errorMessage.value =
      data?.detail ||
      (Array.isArray(data?.phone) ? data.phone[0] : null) ||
      (Array.isArray(data?.pin) ? data.pin[0] : null) ||
      'Teléfono o PIN incorrecto. Revisa el mensaje de WhatsApp.'
  } finally {
    isSubmitting.value = false
  }
}
</script>

<template>
  <div class="space-y-5 py-2">
    <section class="card-elevated rounded-3xl p-6 bg-white space-y-5">
      <div class="text-center space-y-2">
        <div class="text-4xl">🎁</div>
        <h1 class="text-2xl font-black text-[#1A241E]">
          Entra a tu Amigo Secreto
        </h1>
        <p class="text-sm font-medium text-[#4E5E55]">
          Usa el teléfono y el PIN de 4 números que te enviaron por WhatsApp.
        </p>
      </div>

      <form class="space-y-4" @submit.prevent="handleSubmit">
        <div>
          <label class="block text-sm font-extrabold text-[#1A241E] mb-1.5">
            Tu número de teléfono
          </label>
          <input
            v-model="form.phone"
            type="tel"
            inputmode="tel"
            autocomplete="tel"
            placeholder="Ej: 9 1234 5678"
            required
            class="w-full px-4 py-3.5 rounded-2xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-lg font-bold text-[#1A241E] focus:outline-none focus:border-[#245842]"
          />
        </div>

        <div>
          <label class="block text-sm font-extrabold text-[#1A241E] mb-1.5">
            PIN de 4 dígitos
          </label>
          <input
            v-model="form.pin"
            type="password"
            inputmode="numeric"
            maxlength="4"
            pattern="[0-9]*"
            placeholder="••••"
            required
            class="w-full px-4 py-3.5 rounded-2xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-2xl font-black tracking-[0.5em] text-center text-[#1A241E] focus:outline-none focus:border-[#245842]"
          />
        </div>

        <p
          v-if="errorMessage"
          class="text-sm font-bold text-[#8C1B1D] bg-[#FCE6E6] p-3.5 rounded-2xl border-2 border-[#ECA7A8]"
        >
          {{ errorMessage }}
        </p>

        <button
          type="submit"
          :disabled="isSubmitting"
          class="w-full h-14 rounded-2xl btn-tactile-primary text-base font-black cursor-pointer disabled:opacity-50"
        >
          {{ isSubmitting ? 'Entrando...' : 'Ver mi Amigo Secreto →' }}
        </button>
      </form>
    </section>

    <div class="text-center">
      <NuxtLink
        to="/"
        class="text-xs font-extrabold text-[#4E5E55] underline hover:text-[#1A241E]"
      >
        ¿Eres administrador? Inicia sesión con correo aquí
      </NuxtLink>
    </div>
  </div>
</template>
