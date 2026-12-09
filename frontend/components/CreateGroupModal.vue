<script setup lang="ts">
// Modal para crear un nuevo grupo con controles accesibles, centrados y sin desbordes
import { reactive, ref } from 'vue'
import { useGroupStore } from '~/stores/groups'

defineProps<{
  visible: boolean
}>()

const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void
  (e: 'created', groupId: string): void
}>()

const groupStore = useGroupStore()

const isSubmitting = ref(false)
const errorMessage = ref('')

const defaultDate = new Date(new Date().getFullYear(), 11, 24)
  .toISOString()
  .split('T')[0]

const form = reactive({
  name: '',
  description: '',
  exchange_type: 'SECRET_SANTA' as 'SECRET_SANTA' | 'ALL_TO_ALL',
  event_date: defaultDate,
  budget_min: 15000,
  budget_max: 30000,
  requires_approval: false
})

function closeModal() {
  emit('update:visible', false)
}

async function handleCreateGroup() {
  errorMessage.value = ''
  if (!form.name.trim()) {
    errorMessage.value = 'Por favor escribe un nombre para el grupo.'
    return
  }

  isSubmitting.value = true
  try {
    const created = await groupStore.createGroup({
      name: form.name.trim(),
      description: form.description.trim(),
      exchange_type: form.exchange_type,
      event_date: form.event_date,
      budget_min: Number(form.budget_min),
      budget_max: Number(form.budget_max),
      requires_approval: form.requires_approval
    })
    form.name = ''
    form.description = ''
    emit('created', created.id)
    closeModal()
  } catch (err: any) {
    errorMessage.value =
      err?.data?.budget_max ||
      err?.data?.detail ||
      'No se pudo crear el grupo. Verifica los datos ingresados.'
  } finally {
    isSubmitting.value = false
  }
}
</script>

<template>
  <div
    v-if="visible"
    class="fixed inset-0 z-[100] flex items-center justify-center bg-black/60 backdrop-blur-sm p-4 overflow-y-auto"
  >
    <div class="w-full max-w-md bg-[#FAF7F2] rounded-3xl border-4 border-[#D8C7B0] shadow-2xl overflow-hidden my-auto flex flex-col max-h-[88vh]">
      <div class="p-4 bg-white border-b-2 border-[#D8C7B0] flex items-center justify-between">
        <div>
          <span class="text-[11px] font-black uppercase tracking-wider text-[#245842]">
            Nuevo Intercambio 🎄
          </span>
          <h3 class="text-lg font-extrabold text-[#1A241E]">
            Crear Grupo Navideño
          </h3>
        </div>
        <button
          type="button"
          class="w-9 h-9 rounded-xl bg-[#EFE8DC] text-[#1A241E] font-black hover:bg-[#D8C7B0] flex items-center justify-center cursor-pointer text-base"
          @click="closeModal"
        >
          ✕
        </button>
      </div>

      <form class="p-4 sm:p-5 space-y-4 overflow-y-auto flex-1" @submit.prevent="handleCreateGroup">
        <div>
          <label class="block text-xs font-extrabold text-[#1A241E] uppercase mb-1">
            Nombre del Grupo
          </label>
          <input
            v-model="form.name"
            type="text"
            required
            placeholder="Ej: Navidad Familia Aguilar"
            class="w-full px-3.5 py-2.5 rounded-xl bg-white border-2 border-[#D8C7B0] text-sm font-medium focus:outline-none focus:border-[#245842]"
          />
        </div>

        <div>
          <label class="block text-xs font-extrabold text-[#1A241E] uppercase mb-1.5">
            Modo de Intercambio
          </label>
          <div class="grid grid-cols-2 gap-2">
            <button
              type="button"
              class="p-2.5 rounded-xl border-2 text-left transition-all cursor-pointer"
              :class="
                form.exchange_type === 'SECRET_SANTA'
                  ? 'bg-[#245842] border-[#183F2F] text-white shadow-sm'
                  : 'bg-white border-[#D8C7B0] text-[#1A241E]'
              "
              @click="form.exchange_type = 'SECRET_SANTA'"
            >
              <div class="font-extrabold text-xs">🤫 Amigo Secreto</div>
              <div class="text-[11px] opacity-90 mt-0.5">Sorteo 1 a 1 secreto</div>
            </button>
            <button
              type="button"
              class="p-2.5 rounded-xl border-2 text-left transition-all cursor-pointer"
              :class="
                form.exchange_type === 'ALL_TO_ALL'
                  ? 'bg-[#245842] border-[#183F2F] text-white shadow-sm'
                  : 'bg-white border-[#D8C7B0] text-[#1A241E]'
              "
              @click="form.exchange_type = 'ALL_TO_ALL'"
            >
              <div class="font-extrabold text-xs">🎁 Todos a Todos</div>
              <div class="text-[11px] opacity-90 mt-0.5">Fichas para todos</div>
            </button>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-2.5">
          <div>
            <label class="block text-[11px] font-extrabold text-[#1A241E] uppercase mb-1">
              Presupuesto Mín ($)
            </label>
            <input
              v-model.number="form.budget_min"
              type="number"
              min="0"
              step="1000"
              required
              class="w-full px-3 py-2 rounded-xl bg-white border-2 border-[#D8C7B0] text-xs font-bold focus:outline-none focus:border-[#245842]"
            />
          </div>
          <div>
            <label class="block text-[11px] font-extrabold text-[#1A241E] uppercase mb-1">
              Presupuesto Máx ($)
            </label>
            <input
              v-model.number="form.budget_max"
              type="number"
              min="0"
              step="1000"
              required
              class="w-full px-3 py-2 rounded-xl bg-white border-2 border-[#D8C7B0] text-xs font-bold focus:outline-none focus:border-[#245842]"
            />
          </div>
        </div>

        <div>
          <label class="block text-xs font-extrabold text-[#1A241E] uppercase mb-1">
            Fecha del Evento
          </label>
          <input
            v-model="form.event_date"
            type="date"
            required
            class="w-full px-3.5 py-2.5 rounded-xl bg-white border-2 border-[#D8C7B0] text-sm font-medium focus:outline-none focus:border-[#245842]"
          />
        </div>

        <div>
          <label class="block text-xs font-extrabold text-[#1A241E] uppercase mb-1">
            Nota o Reglas Especiales (Opcional)
          </label>
          <textarea
            v-model="form.description"
            rows="2"
            placeholder="Ej: Nos juntamos a las 21:00 hrs en casa de los abuelos..."
            class="w-full px-3.5 py-2 rounded-xl bg-white border-2 border-[#D8C7B0] text-sm font-medium focus:outline-none focus:border-[#245842]"
          />
        </div>

        <label class="flex items-start gap-2.5 p-3 rounded-xl bg-white border-2 border-[#D8C7B0] cursor-pointer">
          <input
            v-model="form.requires_approval"
            type="checkbox"
            class="w-4 h-4 mt-0.5 accent-[#245842] shrink-0"
          />
          <span class="text-xs text-[#1A241E] font-bold">
            Requerir aprobación del administrador cuando alguien entre por el enlace
          </span>
        </label>

        <p v-if="errorMessage" class="text-xs font-bold text-[#8C1B1D] bg-[#FCE6E6] p-2.5 rounded-xl border border-[#ECA7A8]">
          {{ errorMessage }}
        </p>

        <div class="pt-2 flex items-center justify-end gap-2">
          <button
            type="button"
            class="px-4 py-2.5 rounded-xl border-2 border-[#D8C7B0] text-xs font-extrabold text-[#1A241E] hover:bg-[#EFE8DC] cursor-pointer"
            @click="closeModal"
          >
            Cancelar
          </button>
          <button
            type="submit"
            :disabled="isSubmitting"
            class="px-5 py-2.5 rounded-xl btn-tactile-primary text-xs font-extrabold cursor-pointer disabled:opacity-50"
          >
            {{ isSubmitting ? 'Creando...' : 'Crear Intercambio' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>
