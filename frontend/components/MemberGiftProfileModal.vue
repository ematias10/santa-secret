<script setup lang="ts">
// Modal para inspeccionar la ficha de tallas y deseos de un participante autorizado
import type { UserGiftProfile } from '~/types'

defineProps<{
  visible: boolean
  profile: UserGiftProfile | null
  errorMessage?: string
  isLoading?: boolean
}>()

const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void
}>()
</script>

<template>
  <div
    v-if="visible"
    class="fixed inset-0 z-[100] flex items-center justify-center bg-black/60 backdrop-blur-sm p-4 overflow-y-auto"
  >
    <div class="w-full max-w-md bg-[#FAF7F2] rounded-3xl border-4 border-[#D8C7B0] shadow-2xl overflow-hidden my-auto flex flex-col max-h-[88vh]">
      <div class="p-4 bg-white border-b-2 border-[#D8C7B0] flex items-center justify-between">
        <h3 class="text-base font-extrabold text-[#1A241E]">
          Ficha de Regalo 🎁
        </h3>
        <button
          type="button"
          class="w-9 h-9 rounded-xl bg-[#EFE8DC] text-[#1A241E] font-black hover:bg-[#D8C7B0] flex items-center justify-center cursor-pointer text-base"
          @click="emit('update:visible', false)"
        >
          ✕
        </button>
      </div>

      <div class="p-5 space-y-4 overflow-y-auto flex-1">
        <div v-if="isLoading" class="py-8 text-center text-sm text-forest-muted">
          Cargando ficha de regalo...
        </div>

        <div
          v-else-if="errorMessage"
          class="p-4 rounded-2xl bg-[#FFE4E6] border border-[#FECDD3] text-center space-y-2"
        >
          <div class="text-2xl">🔒</div>
          <p class="text-sm font-semibold text-[#9E3B42]">
            {{ errorMessage }}
          </p>
        </div>

        <div v-else-if="profile" class="space-y-4">
          <div class="flex items-center gap-3">
            <AvatarBadge :seed="profile.avatar_seed" :name="profile.name" size="lg" />
            <div>
              <h4 class="text-lg font-heading font-bold text-forest-charcoal">
                {{ profile.name }}
              </h4>
              <ProfileStatusBadge :is-complete="profile.is_profile_complete" />
            </div>
          </div>

          <div class="grid grid-cols-3 gap-2">
            <div class="p-2.5 rounded-xl bg-white border border-snow-border text-center">
              <span class="block text-[11px] text-forest-muted">Polera / Camisa</span>
              <strong class="text-sm font-bold text-forest-charcoal">
                {{ profile.shirt_size || '—' }}
              </strong>
            </div>
            <div class="p-2.5 rounded-xl bg-white border border-snow-border text-center">
              <span class="block text-[11px] text-forest-muted">Pantalón</span>
              <strong class="text-sm font-bold text-forest-charcoal">
                {{ profile.pants_size || '—' }}
              </strong>
            </div>
            <div class="p-2.5 rounded-xl bg-white border border-snow-border text-center">
              <span class="block text-[11px] text-forest-muted">Calzado</span>
              <strong class="text-sm font-bold text-forest-charcoal">
                {{ profile.shoe_size || '—' }}
              </strong>
            </div>
          </div>

          <div class="space-y-2.5 text-sm">
            <div class="p-3 rounded-xl bg-white border border-snow-border">
              <span class="block text-xs font-bold text-forest-muted uppercase mb-0.5">
                🎨 Colores Favoritos
              </span>
              <p class="text-forest-charcoal">
                {{ profile.favorite_colors || 'No especificados aún' }}
              </p>
            </div>

            <div class="p-3 rounded-xl bg-white border border-snow-border">
              <span class="block text-xs font-bold text-forest-muted uppercase mb-0.5">
                ✨ Intereses y Hobbies
              </span>
              <p class="text-forest-charcoal">
                {{ profile.interests_and_hobbies || 'No especificados aún' }}
              </p>
            </div>

            <div
              v-if="profile.dislikes_and_allergies"
              class="p-3 rounded-xl bg-[#FFE4E6] border border-[#FECDD3]"
            >
              <span class="block text-xs font-bold text-[#9E3B42] uppercase mb-0.5">
                ⚠️ Alergias o qué NO regalar
              </span>
              <p class="text-[#843137]">{{ profile.dislikes_and_allergies }}</p>
            </div>

            <div class="p-3.5 rounded-xl bg-[#FEF3C7]/60 border border-[#D4A359]/40">
              <span class="block text-xs font-bold text-[#8C6223] uppercase mb-1">
                💌 Mi Cartita / Ideas de Regalo
              </span>
              <p class="text-forest-charcoal whitespace-pre-line">
                {{ profile.wishlist_notes || 'Todavía no ha escrito su cartita.' }}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

