<script setup lang="ts">
// Vista de "Mi Ficha de Regalo" con Alto Contraste y Fácil Lectura
import { computed, ref } from 'vue'
import { useAuthStore } from '~/stores/auth'

const authStore = useAuthStore()
const showWizard = ref(false)

const completionPercentage = computed(() => {
  const user = authStore.currentUser
  if (!user) return 0
  const fields = [
    user.shirt_size,
    user.pants_size,
    user.shoe_size,
    user.favorite_colors,
    user.interests_and_hobbies,
    user.dislikes_and_allergies,
    user.wishlist_notes
  ]
  const filled = fields.filter((f) => f && f.trim().length > 0).length
  return Math.min(100, Math.round((filled / 5) * 100))
})
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-extrabold text-[#1A241E]">
          Mi Ficha de Regalo 👕
        </h1>
        <p class="text-xs font-semibold text-[#4E5E55]">
          Lo que verá la persona que te regale
        </p>
      </div>
      <button
        type="button"
        class="px-4 py-2.5 rounded-xl btn-tactile-primary text-xs font-extrabold cursor-pointer"
        @click="showWizard = true"
      >
        Editar mis datos
      </button>
    </div>

    <!-- TARJETA PRINCIPAL CON RELIEVE Y BORDES FUERTES -->
    <article
      v-if="authStore.currentUser"
      class="card-elevated rounded-2xl p-5 space-y-4"
    >
      <div class="flex items-center justify-between pb-3 border-b-2 border-[#D8C7B0]">
        <div class="flex items-center gap-3">
          <AvatarBadge
            :seed="authStore.currentUser.avatar_seed"
            :name="authStore.currentUser.name"
            size="lg"
          />
          <div>
            <h2 class="text-lg font-extrabold text-[#1A241E]">
              {{ authStore.currentUser.name }}
            </h2>
            <span class="text-xs font-semibold text-[#4E5E55]">
              {{ authStore.currentUser.email }}
            </span>
          </div>
        </div>
        <ProfileStatusBadge :is-complete="authStore.currentUser.is_profile_complete" />
      </div>

      <!-- ALERTA SI FALTAN TALLAS -->
      <div
        v-if="!authStore.currentUser.shirt_size || !authStore.currentUser.pants_size"
        class="bg-[#FCE6E6] border-2 border-[#ECA7A8] rounded-xl p-3 flex items-center justify-between gap-2"
      >
        <div class="flex items-center gap-2">
          <span class="material-symbols-outlined text-[#8C1B1D] text-[20px]">warning</span>
          <span class="text-xs font-extrabold text-[#8C1B1D]">
            Faltan tus tallas de ropa
          </span>
        </div>
        <button
          type="button"
          class="px-3 py-1.5 rounded-lg btn-tactile-danger text-xs font-bold cursor-pointer"
          @click="showWizard = true"
        >
          Agregar
        </button>
      </div>

      <!-- CAJAS DE MEDIDAS CON TAMAÑOS GRANDES -->
      <div>
        <span class="block text-xs font-extrabold uppercase text-[#1A241E] mb-2">
          Tallas Registradas:
        </span>
        <div class="grid grid-cols-3 gap-2.5">
          <div class="bg-[#F8F5EE] border-2 border-[#D8C7B0] rounded-xl p-3 text-center shadow-sm">
            <span class="block text-xs font-bold text-[#4E5E55] mb-0.5">Polera:</span>
            <strong class="text-base font-black text-[#1A241E]">
              {{ authStore.currentUser.shirt_size || 'Sin definir' }}
            </strong>
          </div>
          <div class="bg-[#F8F5EE] border-2 border-[#D8C7B0] rounded-xl p-3 text-center shadow-sm">
            <span class="block text-xs font-bold text-[#4E5E55] mb-0.5">Pantalón:</span>
            <strong class="text-base font-black text-[#1A241E]">
              {{ authStore.currentUser.pants_size || 'Sin definir' }}
            </strong>
          </div>
          <div class="bg-[#F8F5EE] border-2 border-[#D8C7B0] rounded-xl p-3 text-center shadow-sm">
            <span class="block text-xs font-bold text-[#4E5E55] mb-0.5">Calzado:</span>
            <strong class="text-base font-black text-[#1A241E]">
              {{ authStore.currentUser.shoe_size || 'Sin definir' }}
            </strong>
          </div>
        </div>
      </div>

      <!-- PREFERENCIAS Y COLORES -->
      <div class="bg-[#F8F5EE] border-2 border-[#D8C7B0] rounded-xl p-4 space-y-2 shadow-sm">
        <span class="block text-xs font-extrabold uppercase text-[#1A241E]">
          🎨 Colores Favoritos e Intereses:
        </span>
        <div class="flex flex-wrap gap-2 pt-1">
          <span
            v-if="authStore.currentUser.favorite_colors"
            class="text-xs font-bold px-3 py-1 rounded-lg bg-white text-[#1A241E] border border-[#D8C7B0] shadow-sm"
          >
            Colores: {{ authStore.currentUser.favorite_colors }}
          </span>
          <span
            v-if="authStore.currentUser.interests_and_hobbies"
            class="text-xs font-bold px-3 py-1 rounded-lg bg-white text-[#1A241E] border border-[#D8C7B0] shadow-sm"
          >
            Intereses: {{ authStore.currentUser.interests_and_hobbies }}
          </span>
          <span
            v-if="!authStore.currentUser.favorite_colors && !authStore.currentUser.interests_and_hobbies"
            class="text-xs font-medium text-[#4E5E55] italic"
          >
            No has agregado pasatiempos ni colores favoritos aún.
          </span>
        </div>
      </div>

      <!-- ALERGIAS O RESTRICCIONES -->
      <div
        v-if="authStore.currentUser.dislikes_and_allergies"
        class="bg-[#FCE6E6] border-2 border-[#ECA7A8] rounded-xl p-3.5 space-y-1 shadow-sm"
      >
        <span class="block text-xs font-extrabold uppercase text-[#8C1B1D]">
          ⚠️ Alergias o qué NO regalar:
        </span>
        <p class="text-sm font-bold text-[#1A241E]">
          {{ authStore.currentUser.dislikes_and_allergies }}
        </p>
      </div>

      <!-- MI CARTITA NAVIDEÑA -->
      <div class="bg-[#FDF9F0] border-2 border-[#EBD7B2] rounded-xl p-4 space-y-1.5 shadow-sm">
        <span class="block text-xs font-extrabold uppercase text-[#844322] flex items-center gap-1.5">
          <span class="material-symbols-outlined text-[18px]">favorite</span>
          Mi Cartita Navideña:
        </span>
        <p class="text-sm font-medium text-[#1A241E] whitespace-pre-line leading-relaxed">
          {{ authStore.currentUser.wishlist_notes || 'Tu cartita está vacía. Toca "Editar mis datos" para escribir qué te gustaría recibir.' }}
        </p>
      </div>

      <!-- BOTÓN GRANDE PARA EDITAR -->
      <button
        type="button"
        class="w-full h-13 rounded-xl btn-tactile-primary text-sm font-extrabold flex items-center justify-center gap-2 cursor-pointer"
        @click="showWizard = true"
      >
        <span class="material-symbols-outlined text-[20px]">edit</span>
        <span>Modificar mis medidas y deseos</span>
      </button>
    </article>

    <ProfileWizardModal v-model:visible="showWizard" />
  </div>
</template>
