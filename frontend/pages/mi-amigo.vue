<script setup lang="ts">
// Vista simplificada y de letra grande para familiares: ver Amigo Secreto y editar deseos
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '~/stores/auth'
import { useGroupStore } from '~/stores/groups'
import type { FamilyAssignmentItem } from '~/types'

const router = useRouter()
const authStore = useAuthStore()
const groupStore = useGroupStore()

const activeTab = ref<'match' | 'profile'>('match')
const assignments = ref<FamilyAssignmentItem[]>([])
const selectedGroupId = ref<string>('')
const isLoading = ref(true)
const loadError = ref('')

const profileForm = reactive({
  shirt_size: '',
  pants_size: '',
  shoe_size: '',
  favorite_colors: '',
  interests_and_hobbies: '',
  dislikes_and_allergies: '',
  wishlist_notes: ''
})
const isSavingProfile = ref(false)
const profileSuccess = ref('')
const profileError = ref('')

const currentAssignment = computed(() => {
  if (assignments.value.length === 0) return null
  return (
    assignments.value.find((a) => a.group_id === selectedGroupId.value) ||
    assignments.value[0]
  )
})

function syncProfileForm() {
  const user = authStore.currentUser
  if (!user) return
  profileForm.shirt_size = user.shirt_size || ''
  profileForm.pants_size = user.pants_size || ''
  profileForm.shoe_size = user.shoe_size || ''
  profileForm.favorite_colors = user.favorite_colors || ''
  profileForm.interests_and_hobbies = user.interests_and_hobbies || ''
  profileForm.dislikes_and_allergies = user.dislikes_and_allergies || ''
  profileForm.wishlist_notes = user.wishlist_notes || ''
}

onMounted(async () => {
  if (!authStore.isAuthenticated) {
    await authStore.fetchCurrentUser()
  }
  if (!authStore.isAuthenticated) {
    await router.replace('/entrar')
    return
  }

  syncProfileForm()

  try {
    const data = await groupStore.fetchMyAssignments()
    assignments.value = data
    if (data.length > 0) {
      selectedGroupId.value = data[0].group_id
    }
  } catch (err: any) {
    loadError.value =
      err?.data?.detail || 'No pudimos cargar tu sorteo. Intenta recargar la página.'
  } finally {
    isLoading.value = false
  }
})

function formatCLP(amount: number): string {
  return new Intl.NumberFormat('es-CL', {
    style: 'currency',
    currency: 'CLP',
    maximumFractionDigits: 0
  }).format(amount)
}

async function handleSaveProfile() {
  profileError.value = ''
  profileSuccess.value = ''
  isSavingProfile.value = true
  try {
    await authStore.updateGiftProfile({ ...profileForm })
    profileSuccess.value = '¡Listo! Tus datos y deseos quedaron guardados ✅'
  } catch (err: any) {
    profileError.value =
      err?.data?.detail || 'No se pudieron guardar tus cambios. Intenta de nuevo.'
  } finally {
    isSavingProfile.value = false
  }
}
</script>

<template>
  <div class="space-y-5">
    <!-- Saludo grande y claro -->
    <section class="card-elevated rounded-3xl p-5 bg-white space-y-2">
      <p class="text-xs font-black uppercase tracking-wider text-[#245842]">
        🎄 Amigo Secreto Familiar
      </p>
      <h1 class="text-2xl font-black text-[#1A241E]">
        ¡Hola, {{ authStore.currentUser?.name || 'Familia' }}!
      </h1>
      <p class="text-sm font-medium text-[#4E5E55]">
        Aquí puedes ver a quién te tocó regalar y anotar tus propios gustos.
      </p>
    </section>

    <!-- Selector de 2 pestañas grandes -->
    <div class="grid grid-cols-2 p-1.5 rounded-2xl bg-[#EFE8DC] border-2 border-[#D8C7B0] gap-1.5">
      <button
        type="button"
        class="py-3.5 px-2 rounded-xl text-sm font-black transition-all cursor-pointer"
        :class="
          activeTab === 'match'
            ? 'bg-[#245842] text-white shadow-sm'
            : 'text-[#4E5E55] hover:text-[#1A241E]'
        "
        @click="activeTab = 'match'"
      >
        🎁 A quién le regalo
      </button>
      <button
        type="button"
        class="py-3.5 px-2 rounded-xl text-sm font-black transition-all cursor-pointer"
        :class="
          activeTab === 'profile'
            ? 'bg-[#245842] text-white shadow-sm'
            : 'text-[#4E5E55] hover:text-[#1A241E]'
        "
        @click="activeTab = 'profile'"
      >
        ✏️ Mis deseos
      </button>
    </div>

    <!-- PESTAÑA 1: A QUIÉN LE REGALO -->
    <section v-if="activeTab === 'match'" class="space-y-4">
      <div
        v-if="isLoading"
        class="card-elevated rounded-3xl p-8 bg-white text-center text-base font-bold text-[#4E5E55]"
      >
        Buscando tu Amigo Secreto...
      </div>

      <p
        v-else-if="loadError"
        class="text-sm font-bold text-[#8C1B1D] bg-[#FCE6E6] p-4 rounded-2xl border-2 border-[#ECA7A8]"
      >
        {{ loadError }}
      </p>

      <div
        v-else-if="!currentAssignment"
        class="card-elevated rounded-3xl p-6 bg-white text-center space-y-2"
      >
        <div class="text-4xl">📬</div>
        <h2 class="text-xl font-black text-[#1A241E]">Aún no estás en un grupo</h2>
        <p class="text-sm font-medium text-[#4E5E55]">
          Pídele al organizador de tu familia que te agregue al grupo.
        </p>
      </div>

      <template v-else>
        <!-- Selector si participa en más de un grupo -->
        <div v-if="assignments.length > 1" class="flex flex-wrap gap-2">
          <button
            v-for="a in assignments"
            :key="a.group_id"
            type="button"
            class="px-3.5 py-2 rounded-xl text-xs font-black border-2 cursor-pointer"
            :class="
              a.group_id === currentAssignment.group_id
                ? 'bg-[#245842] text-white border-[#245842]'
                : 'bg-white text-[#1A241E] border-[#D8C7B0]'
            "
            @click="selectedGroupId = a.group_id"
          >
            {{ a.group_name }}
          </button>
        </div>

        <!-- Resumen de grupo -->
        <div class="card-elevated rounded-2xl p-4 bg-[#FCFAF5] flex items-center justify-between gap-2">
          <div>
            <p class="text-xs font-black uppercase text-[#4E5E55]">
              {{ currentAssignment.group_name }}
            </p>
            <p class="text-sm font-extrabold text-[#1A241E]">
              📅 Entrega: {{ currentAssignment.event_date }}
            </p>
          </div>
          <div class="text-right">
            <span class="block text-[11px] font-black uppercase text-[#4E5E55]">Presupuesto</span>
            <strong class="text-base font-black text-[#844322]">
              {{ formatCLP(currentAssignment.budget_max) }}
            </strong>
          </div>
        </div>

        <!-- Sorteo pendiente -->
        <div
          v-if="!currentAssignment.receiver"
          class="card-elevated rounded-3xl p-6 bg-white text-center space-y-2"
        >
          <div class="text-4xl">⏳</div>
          <h2 class="text-xl font-black text-[#1A241E]">
            El sorteo aún no se realiza
          </h2>
          <p class="text-sm font-medium text-[#4E5E55]">
            Mientras tanto, aprovecha la pestaña <strong>"Mis deseos"</strong> para anotar tus tallas y lo que te gustaría recibir.
          </p>
        </div>

        <!-- Resultado del sorteo -->
        <div
          v-else
          class="card-elevated rounded-3xl p-6 bg-white border-2 border-[#C99742] space-y-5"
        >
          <div class="text-center space-y-2 border-b-2 border-[#EFE8DC] pb-4">
            <span class="inline-block px-3 py-1 rounded-full text-xs font-black uppercase bg-[#D2EBDC] text-[#14422E] border border-[#81BFA0]">
              🤫 Tu Amigo Secreto es
            </span>
            <div class="flex justify-center pt-1">
              <AvatarBadge
                :seed="currentAssignment.receiver.avatar_seed"
                :name="currentAssignment.receiver.name"
                size="lg"
              />
            </div>
            <h2 class="text-3xl font-black text-[#1A241E]">
              {{ currentAssignment.receiver.name }}
            </h2>
          </div>

          <!-- Tallas grandes y legibles -->
          <div class="grid grid-cols-3 gap-2.5 text-center">
            <div class="p-3 rounded-2xl bg-[#F8F5EE] border-2 border-[#D8C7B0]">
              <span class="block text-xs font-bold text-[#4E5E55]">Polera</span>
              <strong class="text-lg font-black text-[#1A241E]">
                {{ currentAssignment.receiver.shirt_size || '—' }}
              </strong>
            </div>
            <div class="p-3 rounded-2xl bg-[#F8F5EE] border-2 border-[#D8C7B0]">
              <span class="block text-xs font-bold text-[#4E5E55]">Pantalón</span>
              <strong class="text-lg font-black text-[#1A241E]">
                {{ currentAssignment.receiver.pants_size || '—' }}
              </strong>
            </div>
            <div class="p-3 rounded-2xl bg-[#F8F5EE] border-2 border-[#D8C7B0]">
              <span class="block text-xs font-bold text-[#4E5E55]">Calzado</span>
              <strong class="text-lg font-black text-[#1A241E]">
                {{ currentAssignment.receiver.shoe_size || '—' }}
              </strong>
            </div>
          </div>

          <!-- Detalles y deseos -->
          <div class="space-y-3">
            <div class="p-4 rounded-2xl bg-[#F8F5EE] border border-[#D8C7B0]">
              <span class="block text-xs font-black uppercase text-[#245842] mb-1">
                🎁 Qué le gustaría recibir
              </span>
              <p class="text-base font-semibold text-[#1A241E] whitespace-pre-line">
                {{ currentAssignment.receiver.wishlist_notes || 'Aún no ha escrito sus deseos.' }}
              </p>
            </div>

            <div
              v-if="currentAssignment.receiver.favorite_colors"
              class="p-4 rounded-2xl bg-[#F8F5EE] border border-[#D8C7B0]"
            >
              <span class="block text-xs font-black uppercase text-[#4E5E55] mb-1">
                🎨 Colores favoritos
              </span>
              <p class="text-base font-semibold text-[#1A241E]">
                {{ currentAssignment.receiver.favorite_colors }}
              </p>
            </div>

            <div
              v-if="currentAssignment.receiver.interests_and_hobbies"
              class="p-4 rounded-2xl bg-[#F8F5EE] border border-[#D8C7B0]"
            >
              <span class="block text-xs font-black uppercase text-[#4E5E55] mb-1">
                ⭐ Gustos e intereses
              </span>
              <p class="text-base font-semibold text-[#1A241E]">
                {{ currentAssignment.receiver.interests_and_hobbies }}
              </p>
            </div>

            <div
              v-if="currentAssignment.receiver.dislikes_and_allergies"
              class="p-4 rounded-2xl bg-[#FCE6E6] border border-[#ECA7A8]"
            >
              <span class="block text-xs font-black uppercase text-[#8C1B1D] mb-1">
                🚫 No regalar / Alergias
              </span>
              <p class="text-base font-semibold text-[#1A241E]">
                {{ currentAssignment.receiver.dislikes_and_allergies }}
              </p>
            </div>
          </div>
        </div>
      </template>
    </section>

    <!-- PESTAÑA 2: MIS DESEOS Y TALLAS (FORMULARIO DIRECTO Y SIMPLE) -->
    <section v-else class="card-elevated rounded-3xl p-5 bg-white space-y-4">
      <div>
        <h2 class="text-xl font-black text-[#1A241E]">
          Mis Tallas y Deseos
        </h2>
        <p class="text-sm font-medium text-[#4E5E55]">
          Completa lo que quieras para ayudar a quien te regale.
        </p>
      </div>

      <form class="space-y-4" @submit.prevent="handleSaveProfile">
        <div class="grid grid-cols-3 gap-2.5">
          <div>
            <label class="block text-xs font-extrabold text-[#1A241E] mb-1">Polera</label>
            <input
              v-model="profileForm.shirt_size"
              type="text"
              placeholder="Ej: M, L"
              class="w-full px-3 py-3 rounded-xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-base font-bold text-center focus:outline-none focus:border-[#245842]"
            />
          </div>
          <div>
            <label class="block text-xs font-extrabold text-[#1A241E] mb-1">Pantalón</label>
            <input
              v-model="profileForm.pants_size"
              type="text"
              placeholder="Ej: 42"
              class="w-full px-3 py-3 rounded-xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-base font-bold text-center focus:outline-none focus:border-[#245842]"
            />
          </div>
          <div>
            <label class="block text-xs font-extrabold text-[#1A241E] mb-1">Calzado</label>
            <input
              v-model="profileForm.shoe_size"
              type="text"
              placeholder="Ej: 39"
              class="w-full px-3 py-3 rounded-xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-base font-bold text-center focus:outline-none focus:border-[#245842]"
            />
          </div>
        </div>

        <div>
          <label class="block text-sm font-extrabold text-[#1A241E] mb-1">
            🎁 ¿Qué te gustaría recibir?
          </label>
          <textarea
            v-model="profileForm.wishlist_notes"
            rows="3"
            placeholder="Ej: Calcetines abrigados, un libro de cocina, perfume suave, chocolates sin azúcar..."
            class="w-full px-3.5 py-3 rounded-xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-base font-semibold focus:outline-none focus:border-[#245842]"
          />
        </div>

        <div>
          <label class="block text-sm font-extrabold text-[#1A241E] mb-1">
            🎨 Colores que te gustan
          </label>
          <input
            v-model="profileForm.favorite_colors"
            type="text"
            placeholder="Ej: Azul marino, verde, tonos tierra"
            class="w-full px-3.5 py-3 rounded-xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-base font-semibold focus:outline-none focus:border-[#245842]"
          />
        </div>

        <div>
          <label class="block text-sm font-extrabold text-[#1A241E] mb-1">
            ⭐ Gustos o pasatiempos
          </label>
          <input
            v-model="profileForm.interests_and_hobbies"
            type="text"
            placeholder="Ej: Jardinería, té en hojas, crucigramas"
            class="w-full px-3.5 py-3 rounded-xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-base font-semibold focus:outline-none focus:border-[#245842]"
          />
        </div>

        <div>
          <label class="block text-sm font-extrabold text-[#8C1B1D] mb-1">
            🚫 Cosas que NO te gustan o alergias
          </label>
          <input
            v-model="profileForm.dislikes_and_allergies"
            type="text"
            placeholder="Ej: Nada con maní, no uso aros"
            class="w-full px-3.5 py-3 rounded-xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-base font-semibold focus:outline-none focus:border-[#245842]"
          />
        </div>

        <p
          v-if="profileError"
          class="text-sm font-bold text-[#8C1B1D] bg-[#FCE6E6] p-3.5 rounded-xl border-2 border-[#ECA7A8]"
        >
          {{ profileError }}
        </p>

        <p
          v-if="profileSuccess"
          class="text-sm font-bold text-[#14422E] bg-[#D2EBDC] p-3.5 rounded-xl border-2 border-[#81BFA0]"
        >
          {{ profileSuccess }}
        </p>

        <button
          type="submit"
          :disabled="isSavingProfile"
          class="w-full h-14 rounded-2xl btn-tactile-primary text-base font-black cursor-pointer disabled:opacity-50"
        >
          {{ isSavingProfile ? 'Guardando...' : 'Guardar mis datos ✅' }}
        </button>
      </form>
    </section>
  </div>
</template>
