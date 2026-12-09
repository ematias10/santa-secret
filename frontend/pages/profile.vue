<script setup lang="ts">
// Vista de Perfil de Usuario: Personalización de Avatar y Cierre de Sesión
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '~/stores/auth'

const authStore = useAuthStore()
const router = useRouter()

const isUpdatingAvatar = ref(false)
const avatarPresets = [
  'santa-pine',
  'noel-berry',
  'rudolph-star',
  'cinnamon-cookie',
  'nordic-elf',
  'snow-angel'
]

async function selectAvatarSeed(seed: string) {
  isUpdatingAvatar.value = true
  try {
    await authStore.updateGiftProfile({ avatar_seed: seed })
  } finally {
    isUpdatingAvatar.value = false
  }
}

async function handleLogout() {
  await authStore.logout()
  await router.push('/')
}
</script>

<template>
  <div v-if="authStore.currentUser" class="space-y-5">
    <div class="rounded-2xl bg-white border border-[#E6DEC8] p-5 shadow-gift-card space-y-4">
      <div class="flex items-center gap-4">
        <AvatarBadge
          :seed="authStore.currentUser.avatar_seed"
          :name="authStore.currentUser.name"
          size="xl"
        />
        <div>
          <h1 class="text-xl font-heading font-extrabold text-[#1E2D24]">
            {{ authStore.currentUser.name }}
          </h1>
          <p class="text-xs text-[#5C6E64] mb-2">{{ authStore.currentUser.email }}</p>
          <ProfileStatusBadge :is-complete="authStore.currentUser.is_profile_complete" />
        </div>
      </div>

      <div class="pt-3 border-t border-[#E6DEC8] space-y-2.5">
        <span class="block text-xs font-bold text-[#5C6E64] uppercase">
          Elige tu Avatar Navideño Ilustrado
        </span>
        <div class="grid grid-cols-6 gap-2">
          <button
            v-for="seed in avatarPresets"
            :key="seed"
            type="button"
            :disabled="isUpdatingAvatar"
            class="p-1 rounded-2xl border transition-all flex items-center justify-center"
            :class="
              authStore.currentUser.avatar_seed === seed
                ? 'border-[#4A8B71] bg-[#D8EFE3] ring-2 ring-[#4A8B71]/30'
                : 'border-[#E6DEC8] bg-[#FDFBF7] hover:bg-[#F4EFE6]'
            "
            @click="selectAvatarSeed(seed)"
          >
            <AvatarBadge :seed="seed" :name="seed" size="sm" />
          </button>
        </div>
      </div>
    </div>

    <div class="rounded-2xl bg-white border border-[#E6DEC8] p-5 shadow-gift-card space-y-3">
      <h2 class="text-sm font-heading font-bold text-[#1E2D24]">
        Seguridad y Sesión
      </h2>
      <p class="text-xs text-[#5C6E64]">
        Tu sesión está protegida mediante cookies encriptadas <code>HttpOnly</code> sin exponer tokens en el navegador.
      </p>
      <button
        type="button"
        class="w-full py-3 rounded-xl bg-[#FFE4E6] hover:bg-[#FECDD3] text-[#9E3B42] font-heading font-bold text-xs transition-colors"
        @click="handleLogout"
      >
        Cerrar Sesión
      </button>
    </div>
  </div>
</template>

