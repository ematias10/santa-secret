<script setup lang="ts">
// Tarjeta interactiva de revelación del sorteo — Alto Relieve y Claridad Familiar
import { ref } from 'vue'
import confetti from 'canvas-confetti'
import type { SecretSantaMatchResult } from '~/types'

const props = defineProps<{
  match: SecretSantaMatchResult
}>()

const emit = defineEmits<{
  (e: 'reveal'): void
}>()

const isRevealed = ref(props.match.is_revealed_by_giver)
const showFullWishlist = ref(false)

function launchPastelConfetti() {
  try {
    confetti({
      particleCount: 100,
      spread: 80,
      origin: { y: 0.6 },
      colors: ['#245842', '#9E2A2B', '#C99742', '#D2EBDC', '#FFE4E6', '#FFFFFF']
    })
  } catch {
    // Fallback silencioso
  }
}

function handleToggleReveal() {
  isRevealed.value = !isRevealed.value
  if (isRevealed.value) {
    launchPastelConfetti()
    emit('reveal')
  }
}
</script>

<template>
  <article class="relative flex flex-col bg-[#F9F5EC] rounded-2xl p-5 border-2 border-[#D8C7B0] shadow-md space-y-4">
    <!-- Encabezado con estado confidencial destacado -->
    <div class="flex items-center justify-between pb-2 border-b-2 border-[#D8C7B0]">
      <div class="flex items-center gap-2">
        <span class="material-symbols-outlined text-[22px] text-[#C99742]">lock_open</span>
        <span class="text-xs font-extrabold uppercase tracking-wide text-[#844322]">
          Tu Misión Secreta
        </span>
      </div>
      <span class="text-xs font-bold text-[#1A241E] bg-[#EFE8DC] px-2.5 py-1 rounded-full border border-[#D8C7B0]">
        🔒 Solo visible para ti
      </span>
    </div>

    <!-- Contenedor del Sobre con Relieve y Bordes Fuertes -->
    <div
      class="relative w-full bg-white rounded-xl border-2 border-[#D8C7B0] p-5 flex flex-col items-center justify-center text-center shadow-inner transition-all duration-300"
      :class="{ 'ring-4 ring-[#C99742]/40 border-[#C99742]': isRevealed }"
    >
      <!-- ESTADO CERRADO: Gran Medallón de Lacre Táctil con Sombra Profunda -->
      <div v-if="!isRevealed" class="flex flex-col items-center py-3 w-full">
        <button
          type="button"
          class="relative w-20 h-20 rounded-full wax-seal shadow-[0_8px_16px_rgba(117,24,25,0.4)] flex items-center justify-center mb-4 cursor-pointer transform active:scale-95 transition-transform"
          aria-label="Romper lacre"
          @click="handleToggleReveal"
        >
          <span class="material-symbols-outlined text-[#FEE2E2] text-[36px] drop-shadow-[0_2px_2px_rgba(0,0,0,0.6)]">
            hotel_class
          </span>
          <span class="absolute -bottom-1 right-2 w-3.5 h-3.5 rounded-full bg-[#9E2A2B] shadow-sm" />
        </button>

        <h3 class="text-xl font-extrabold text-[#1A241E]">
          ¡Tu Amigo Secreto está aquí dentro!
        </h3>
        <p class="text-sm font-medium text-[#4E5E55] mt-1 max-w-[280px]">
          Toca el sello rojo o el botón verde de abajo para abrir el sobre y descubrir a quién le regalas.
        </p>
      </div>

      <!-- ESTADO REVELADO: Ficha Destacada con Datos Grandes -->
      <div v-else class="flex flex-col items-center w-full py-1 animate-in fade-in duration-300">
        <div class="inline-flex items-center justify-center rounded-3xl p-1 bg-white border-4 border-[#C99742] shadow-md mb-2">
          <AvatarBadge
            :seed="match.receiver.avatar_seed"
            :name="match.receiver.name"
            size="lg"
          />
        </div>

        <span class="text-xs font-extrabold uppercase tracking-widest text-[#844322] bg-[#FDF9F0] px-3 py-1 rounded-full border border-[#EBD7B2] mb-1">
          🎁 Te tocó regalarle a:
        </span>
        <h4 class="text-2xl font-extrabold text-[#1A241E]">
          {{ match.receiver.name }}
        </h4>

        <!-- Tallas con cajas grandes y números legibles -->
        <div class="grid grid-cols-3 gap-2 w-full my-4">
          <div class="bg-[#F8F5EE] rounded-xl p-2.5 border-2 border-[#D8C7B0] text-center shadow-sm">
            <span class="block text-xs font-bold text-[#4E5E55] mb-0.5">Polera / Ropa</span>
            <strong class="text-base font-extrabold text-[#1A241E]">
              {{ match.receiver.shirt_size || 'Sin indicar' }}
            </strong>
          </div>
          <div class="bg-[#F8F5EE] rounded-xl p-2.5 border-2 border-[#D8C7B0] text-center shadow-sm">
            <span class="block text-xs font-bold text-[#4E5E55] mb-0.5">Pantalón</span>
            <strong class="text-base font-extrabold text-[#1A241E]">
              {{ match.receiver.pants_size || 'Sin indicar' }}
            </strong>
          </div>
          <div class="bg-[#F8F5EE] rounded-xl p-2.5 border-2 border-[#D8C7B0] text-center shadow-sm">
            <span class="block text-xs font-bold text-[#4E5E55] mb-0.5">Calzado</span>
            <strong class="text-base font-extrabold text-[#1A241E]">
              {{ match.receiver.shoe_size || 'Sin indicar' }}
            </strong>
          </div>
        </div>

        <!-- Botón para ver/ocultar toda la carta -->
        <button
          type="button"
          class="w-full py-2.5 px-3 rounded-xl bg-[#EFE8DC] hover:bg-[#E4D9C8] text-[#1A241E] text-xs font-extrabold flex items-center justify-center gap-2 border-2 border-[#D8C7B0] transition-colors shadow-sm"
          @click="showFullWishlist = !showFullWishlist"
        >
          <span class="material-symbols-outlined text-[18px] text-[#245842]">menu_book</span>
          <span>{{ showFullWishlist ? 'Ocultar carta de deseos ▲' : `Ver lista de deseos completa de ${match.receiver.name} ▼` }}</span>
        </button>

        <!-- Detalle de la carta desplegada -->
        <div v-if="showFullWishlist" class="w-full text-left mt-3 p-3.5 bg-[#FCFAF5] rounded-xl border-2 border-[#D8C7B0] space-y-2.5 text-xs">
          <div v-if="match.receiver.favorite_colors">
            <span class="font-extrabold text-[#1A241E] uppercase text-[11px] block">🎨 Colores Favoritos:</span>
            <p class="text-sm font-medium text-[#1A241E]">{{ match.receiver.favorite_colors }}</p>
          </div>
          <div v-if="match.receiver.interests_and_hobbies">
            <span class="font-extrabold text-[#1A241E] uppercase text-[11px] block">✨ Intereses y Pasatiempos:</span>
            <p class="text-sm font-medium text-[#1A241E]">{{ match.receiver.interests_and_hobbies }}</p>
          </div>
          <div v-if="match.receiver.dislikes_and_allergies" class="p-2.5 rounded-lg bg-[#FCE6E6] border-2 border-[#ECA7A8] text-[#8C1B1D]">
            <span class="font-extrabold uppercase text-[11px] block">⚠️ Alergias o qué NO regalar:</span>
            <p class="text-sm font-bold">{{ match.receiver.dislikes_and_allergies }}</p>
          </div>
          <div v-if="match.receiver.wishlist_notes" class="p-3 rounded-lg bg-[#FDF9F0] border-2 border-[#EBD7B2]">
            <span class="font-extrabold uppercase text-[11px] text-[#844322] block mb-1">💌 Su Cartita Navideña:</span>
            <p class="text-sm font-medium text-[#1A241E] whitespace-pre-line">{{ match.receiver.wishlist_notes }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- BOTÓN TÁCTIL PRINCIPAL DE ALTO RELIEVE -->
    <button
      type="button"
      class="w-full h-14 rounded-2xl flex items-center justify-center gap-2.5 font-extrabold text-sm tracking-wide cursor-pointer"
      :class="
        isRevealed
          ? 'bg-[#EFE8DC] text-[#1A241E] border-2 border-[#D8C7B0] shadow-sm hover:bg-[#E4D9C8]'
          : 'btn-tactile-primary text-base'
      "
      @click="handleToggleReveal"
    >
      <span class="material-symbols-outlined text-[22px]">
        {{ isRevealed ? 'visibility_off' : 'auto_awesome' }}
      </span>
      <span>{{ isRevealed ? 'Ocultar por secreto' : '✨ Abrir Sobre y Ver mi Amigo Secreto' }}</span>
    </button>
  </article>
</template>
