<script setup lang="ts">
// Modal de 3 Pasos con Botones Grandes, Alto Contraste y Accesibilidad Familiar
import { computed, reactive, ref, watch } from 'vue'
import { useAuthStore } from '~/stores/auth'

const props = defineProps<{
  visible: boolean
}>()

const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void
  (e: 'saved'): void
}>()

const authStore = useAuthStore()

const currentStep = ref(1)
const totalSteps = 3
const isSaving = ref(false)
const feedbackError = ref('')

const shirtSizeOptions = ['XS', 'S', 'M', 'L', 'XL', 'XXL']
const pantsSizeOptions = ['36 / XS', '38 / S', '40 / M', '42 / L', '44 / XL', '46+']
const shoeSizeOptions = ['36', '37', '38', '39', '40', '41', '42', '43', '44+']

const suggestedInterests = [
  'Lectura 📚',
  'Café y Té ☕',
  'Videojuegos 🎮',
  'Plantas 🪴',
  'Cocina 🍫',
  'Deporte 🏃',
  'Música 🎧',
  'Cuidado Personal 🕯️'
]

const form = reactive({
  shirt_size: '',
  pants_size: '',
  shoe_size: '',
  favorite_colors: '',
  interests_and_hobbies: '',
  dislikes_and_allergies: '',
  wishlist_notes: ''
})

function syncFromStore() {
  const user = authStore.currentUser
  if (!user) return
  form.shirt_size = user.shirt_size || ''
  form.pants_size = user.pants_size || ''
  form.shoe_size = user.shoe_size || ''
  form.favorite_colors = user.favorite_colors || ''
  form.interests_and_hobbies = user.interests_and_hobbies || ''
  form.dislikes_and_allergies = user.dislikes_and_allergies || ''
  form.wishlist_notes = user.wishlist_notes || ''
}

watch(
  () => props.visible,
  (isOpen) => {
    if (isOpen) {
      currentStep.value = 1
      feedbackError.value = ''
      syncFromStore()
    }
  },
  { immediate: true }
)

const progressPercent = computed(() => Math.round((currentStep.value / totalSteps) * 100))

function toggleInterestChip(chip: string) {
  const currentList = form.interests_and_hobbies
    .split(',')
    .map((item) => item.trim())
    .filter(Boolean)

  if (currentList.includes(chip)) {
    form.interests_and_hobbies = currentList.filter((item) => item !== chip).join(', ')
  } else {
    form.interests_and_hobbies = [...currentList, chip].join(', ')
  }
}

function isChipSelected(chip: string): boolean {
  return form.interests_and_hobbies
    .split(',')
    .map((item) => item.trim())
    .includes(chip)
}

function nextStep() {
  if (currentStep.value < totalSteps) {
    currentStep.value += 1
  }
}

function prevStep() {
  if (currentStep.value > 1) {
    currentStep.value -= 1
  }
}

function closeModal() {
  emit('update:visible', false)
}

async function saveWizardProfile() {
  feedbackError.value = ''
  isSaving.value = true
  try {
    await authStore.updateGiftProfile({ ...form })
    emit('saved')
    closeModal()
  } catch (err: any) {
    feedbackError.value =
      err?.data?.detail || 'No pudimos guardar tu ficha de regalo. Intenta nuevamente.'
  } finally {
    isSaving.value = false
  }
}
</script>

<template>
  <div
    v-if="visible"
    class="fixed inset-0 z-[100] flex items-center justify-center bg-black/60 backdrop-blur-sm p-4 overflow-y-auto"
  >
    <div
      class="w-full max-w-md bg-[#FAF7F2] rounded-3xl border-4 border-[#D8C7B0] shadow-2xl overflow-hidden my-auto flex flex-col max-h-[88vh]"
    >
      <!-- Cabecera con Progreso Claro -->
      <div class="p-5 bg-white border-b-2 border-[#D8C7B0]">
        <div class="flex items-center justify-between mb-3">
          <div>
            <span class="text-xs font-black uppercase tracking-wider text-[#9E2A2B]">
              Paso {{ currentStep }} de {{ totalSteps }}
            </span>
            <h3 class="text-xl font-extrabold text-[#1A241E]">
              <template v-if="currentStep === 1">1. Elige tus Tallas 👕</template>
              <template v-else-if="currentStep === 2">2. Gustos y Alergias ✨</template>
              <template v-else>3. Escribe tu Cartita 💌</template>
            </h3>
          </div>
          <button
            type="button"
            class="w-10 h-10 rounded-xl bg-[#EFE8DC] text-[#1A241E] font-black hover:bg-[#D8C7B0] flex items-center justify-center cursor-pointer text-lg"
            aria-label="Cerrar"
            @click="closeModal"
          >
            ✕
          </button>
        </div>

        <!-- Barra de progreso gruesa y visible -->
        <div class="w-full h-3 bg-[#EFE8DC] rounded-full overflow-hidden border border-[#D8C7B0]">
          <div
            class="h-full bg-[#245842] transition-all duration-300 rounded-full"
            :style="{ width: `${progressPercent}%` }"
          />
        </div>
      </div>

      <!-- Contenido de cada paso con botones táctiles -->
      <div class="p-4 sm:p-5 overflow-y-auto flex-1 space-y-5">
        <!-- PASO 1: TALLAS CON BOTONES GRANDES (48px de alto) -->
        <div v-if="currentStep === 1" class="space-y-4">
          <p class="text-sm font-semibold text-[#4E5E55]">
            Toca tu talla en cada categoría para seleccionarla:
          </p>

          <div>
            <label class="block text-xs font-extrabold text-[#1A241E] uppercase mb-1.5">
              Polera / Camisa / Chaqueta
            </label>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="size in shirtSizeOptions"
                :key="size"
                type="button"
                class="px-4 py-2.5 rounded-xl text-sm font-extrabold border-2 transition-all cursor-pointer"
                :class="
                  form.shirt_size === size
                    ? 'bg-[#245842] border-[#183F2F] text-white shadow-md scale-105'
                    : 'bg-white border-[#D8C7B0] text-[#1A241E] hover:bg-[#EFE8DC]'
                "
                @click="form.shirt_size = form.shirt_size === size ? '' : size"
              >
                {{ size }}
              </button>
            </div>
          </div>

          <div>
            <label class="block text-xs font-extrabold text-[#1A241E] uppercase mb-1.5">
              Pantalón / Jeans
            </label>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="size in pantsSizeOptions"
                :key="size"
                type="button"
                class="px-3.5 py-2.5 rounded-xl text-xs font-extrabold border-2 transition-all cursor-pointer"
                :class="
                  form.pants_size === size
                    ? 'bg-[#245842] border-[#183F2F] text-white shadow-md scale-105'
                    : 'bg-white border-[#D8C7B0] text-[#1A241E] hover:bg-[#EFE8DC]'
                "
                @click="form.pants_size = form.pants_size === size ? '' : size"
              >
                {{ size }}
              </button>
            </div>
          </div>

          <div>
            <label class="block text-xs font-extrabold text-[#1A241E] uppercase mb-1.5">
              Calzado (Número / Talla)
            </label>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="size in shoeSizeOptions"
                :key="size"
                type="button"
                class="px-3.5 py-2.5 rounded-xl text-xs font-extrabold border-2 transition-all cursor-pointer"
                :class="
                  form.shoe_size === size
                    ? 'bg-[#245842] border-[#183F2F] text-white shadow-md scale-105'
                    : 'bg-white border-[#D8C7B0] text-[#1A241E] hover:bg-[#EFE8DC]'
                "
                @click="form.shoe_size = form.shoe_size === size ? '' : size"
              >
                {{ size }}
              </button>
            </div>
          </div>
        </div>

        <!-- PASO 2: GUSTOS Y ALERGIAS -->
        <div v-else-if="currentStep === 2" class="space-y-4">
          <div>
            <label class="block text-xs font-extrabold text-[#1A241E] uppercase mb-1.5">
              Toca lo que más te gusta:
            </label>
            <div class="flex flex-wrap gap-2 mb-2">
              <button
                v-for="chip in suggestedInterests"
                :key="chip"
                type="button"
                class="px-3.5 py-2 rounded-xl text-xs font-extrabold border-2 transition-all cursor-pointer"
                :class="
                  isChipSelected(chip)
                    ? 'bg-[#245842] border-[#183F2F] text-white shadow-sm'
                    : 'bg-white border-[#D8C7B0] text-[#1A241E] hover:bg-[#EFE8DC]'
                "
                @click="toggleInterestChip(chip)"
              >
                {{ chip }}
              </button>
            </div>
            <input
              v-model="form.interests_and_hobbies"
              type="text"
              placeholder="Otros pasatiempos o intereses..."
              class="w-full px-3.5 py-3 rounded-xl bg-white border-2 border-[#D8C7B0] text-sm font-medium focus:outline-none focus:border-[#245842]"
            />
          </div>

          <div>
            <label class="block text-xs font-extrabold text-[#1A241E] uppercase mb-1">
              Colores que más te gustan
            </label>
            <input
              v-model="form.favorite_colors"
              type="text"
              placeholder="Ej: Azul, verde, negro, café..."
              class="w-full px-3.5 py-3 rounded-xl bg-white border-2 border-[#D8C7B0] text-sm font-medium focus:outline-none focus:border-[#245842]"
            />
          </div>

          <div class="p-3.5 rounded-2xl bg-[#FCE6E6] border-2 border-[#ECA7A8]">
            <label class="block text-xs font-black text-[#8C1B1D] uppercase mb-1.5">
              ⚠️ Alergias o qué NO te gusta recibir:
            </label>
            <textarea
              v-model="form.dislikes_and_allergies"
              rows="2"
              placeholder="Ej: Alérgico al maní, no uso perfumes, no tomo alcohol..."
              class="w-full p-2.5 rounded-xl bg-white border-2 border-[#ECA7A8] text-sm font-medium focus:outline-none focus:border-[#9E2A2B]"
            />
          </div>
        </div>

        <!-- PASO 3: MI CARTITA -->
        <div v-else class="space-y-3">
          <p class="text-sm font-semibold text-[#4E5E55]">
            Escribe ideas concretas o marcas para inspirar a tu Amigo Secreto:
          </p>

          <div class="rounded-2xl border-2 border-[#D8C7B0] bg-white p-3.5 shadow-sm">
            <span class="inline-block text-xs font-black text-[#844322] bg-[#FDF9F0] px-3 py-1 rounded-lg border border-[#EBD7B2] mb-2">
              Querido Amigo Secreto... ✨
            </span>
            <textarea
              v-model="form.wishlist_notes"
              rows="5"
              placeholder="- Un libro o una taza térmica&#10;- Calcetines abrigados&#10;- Link de referencia: https://..."
              class="w-full p-3 rounded-xl border border-[#D8C7B0] text-sm font-medium text-[#1A241E] lined-paper-textarea focus:outline-none focus:border-[#245842]"
            />
          </div>
        </div>

        <p v-if="feedbackError" class="text-xs font-bold text-[#8C1B1D] bg-[#FCE6E6] p-3 rounded-xl border-2 border-[#ECA7A8]">
          {{ feedbackError }}
        </p>
      </div>

      <!-- Pie con Botones Grandes de Navegación -->
      <div class="p-4 bg-white border-t-2 border-[#D8C7B0] flex items-center justify-between gap-3">
        <button
          v-if="currentStep > 1"
          type="button"
          class="px-5 py-3 rounded-xl border-2 border-[#D8C7B0] text-sm font-extrabold text-[#1A241E] hover:bg-[#EFE8DC] cursor-pointer"
          @click="prevStep"
        >
          ← Atrás
        </button>
        <div v-else />

        <button
          v-if="currentStep < totalSteps"
          type="button"
          class="px-6 py-3 rounded-xl btn-tactile-primary text-sm font-extrabold cursor-pointer"
          @click="nextStep"
        >
          Siguiente paso →
        </button>
        <button
          v-else
          type="button"
          :disabled="isSaving"
          class="px-6 py-3 rounded-xl btn-tactile-primary text-sm font-extrabold cursor-pointer disabled:opacity-50"
          @click="saveWizardProfile"
        >
          {{ isSaving ? 'Guardando...' : 'Guardar mi Ficha 🎄' }}
        </button>
      </div>
    </div>
  </div>
</template>
