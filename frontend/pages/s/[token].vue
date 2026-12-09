<script setup lang="ts">
// Acceso directo desde el link personal de WhatsApp (/s/[token])
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '~/stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const errorMessage = ref('')
const isLoading = ref(true)

onMounted(async () => {
  const token = String(route.params.token || '').trim()
  if (!token) {
    errorMessage.value = 'Este link no es válido.'
    isLoading.value = false
    return
  }

  try {
    await authStore.loginWithMagicToken(token)
    await router.replace('/mi-amigo')
  } catch (err: any) {
    errorMessage.value =
      err?.data?.detail ||
      'Este link ya no es válido o expiró. Puedes entrar con tu teléfono y PIN.'
    isLoading.value = false
  }
})
</script>

<template>
  <div class="py-10">
    <section class="card-elevated rounded-3xl p-6 bg-white text-center space-y-5">
      <div class="text-5xl">🎄</div>

      <template v-if="isLoading">
        <h1 class="text-2xl font-black text-[#1A241E]">
          Abriendo tu Amigo Secreto...
        </h1>
        <p class="text-base font-medium text-[#4E5E55]">
          Un segundo, estamos preparando tu tarjeta navideña.
        </p>
      </template>

      <template v-else>
        <h1 class="text-2xl font-black text-[#8C1B1D]">
          No pudimos abrir tu link
        </h1>
        <p class="text-base font-semibold text-[#4E5E55]">
          {{ errorMessage }}
        </p>
        <NuxtLink
          to="/entrar"
          class="w-full h-14 rounded-2xl btn-tactile-primary text-base font-black flex items-center justify-center"
        >
          Entrar con mi teléfono y PIN
        </NuxtLink>
      </template>
    </section>
  </div>
</template>
