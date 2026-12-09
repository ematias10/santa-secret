<script setup lang="ts">
// Panel de Administración Familiar: Registro rápido por teléfono y envío por WhatsApp
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useAuthStore } from '~/stores/auth'
import { useGroupStore } from '~/stores/groups'
import type { ExchangeGroupItem, GroupMemberSummary, WhatsAppMessageItem } from '~/types'

const props = defineProps<{
  group: ExchangeGroupItem
}>()

const authStore = useAuthStore()
const groupStore = useGroupStore()

// --- Registro individual ---
const singleForm = reactive({
  first_name: '',
  last_name: '',
  phone: ''
})
const addMode = ref<'single' | 'bulk'>('single')
const bulkText = ref('')
const memberError = ref('')
const memberSuccess = ref('')
const isSavingMembers = ref(false)

// --- Edición de miembro ---
const editingMember = ref<GroupMemberSummary | null>(null)
const editForm = reactive({
  first_name: '',
  last_name: '',
  phone: ''
})
const editError = ref('')
const isUpdatingMember = ref(false)

// --- WhatsApp post-sorteo ---
const whatsappItems = ref<WhatsAppMessageItem[]>([])
const isLoadingWhatsapp = ref(false)
const whatsappError = ref('')
const copiedMemberId = ref<string | null>(null)
const regeneratingId = ref<string | null>(null)

const isOpen = computed(() => props.group.status === 'OPEN')
const isDrawn = computed(() => props.group.status === 'DRAWN')

const sentCount = computed(
  () => whatsappItems.value.filter((item) => Boolean(item.whatsapp_sent_at)).length
)
const withPhoneCount = computed(
  () => whatsappItems.value.filter((item) => Boolean(item.phone)).length
)

watch(
  () => props.group.status,
  async (status) => {
    if (status === 'DRAWN') {
      await loadWhatsappMessages()
    }
  }
)

onMounted(async () => {
  if (isDrawn.value) {
    await loadWhatsappMessages()
  }
})

function extractErrorMessage(err: any, fallback: string): string {
  const data = err?.data
  if (!data) return fallback
  if (typeof data.detail === 'string') return data.detail
  if (Array.isArray(data.errors) && data.errors.length > 0) return data.errors[0]
  const firstVal = Object.values(data)[0]
  if (Array.isArray(firstVal) && firstVal.length > 0) return String(firstVal[0])
  if (typeof firstVal === 'string') return firstVal
  return fallback
}

async function handleAddSingleMember() {
  memberError.value = ''
  memberSuccess.value = ''
  if (!singleForm.first_name.trim() || !singleForm.phone.trim()) {
    memberError.value = 'Ingresa al menos el nombre y el número de teléfono.'
    return
  }

  isSavingMembers.value = true
  try {
    const res = await groupStore.bulkAddMembers(props.group.id, [
      {
        first_name: singleForm.first_name.trim(),
        last_name: singleForm.last_name.trim(),
        phone: singleForm.phone.trim()
      }
    ])
    singleForm.first_name = ''
    singleForm.last_name = ''
    singleForm.phone = ''
    memberSuccess.value = res.message || 'Familiar agregado al grupo.'
  } catch (err: any) {
    memberError.value = extractErrorMessage(err, 'No se pudo agregar al familiar.')
  } finally {
    isSavingMembers.value = false
  }
}

function parseBulkLines(raw: string): Array<{ first_name: string; last_name: string; phone: string }> {
  const lines = raw
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter(Boolean)

  const parsed: Array<{ first_name: string; last_name: string; phone: string }> = []

  for (const line of lines) {
    // Soporta: "Nombre Apellido, +56912345678" | "Nombre; Apellido; 912345678" | "Nombre Apellido 912345678"
    const sepMatch = line.split(/[,;\t]+/).map((p) => p.trim()).filter(Boolean)
    if (sepMatch.length >= 3) {
      parsed.push({
        first_name: sepMatch[0],
        last_name: sepMatch[1],
        phone: sepMatch.slice(2).join(' ')
      })
      continue
    }
    if (sepMatch.length === 2) {
      const nameParts = sepMatch[0].split(/\s+/).filter(Boolean)
      parsed.push({
        first_name: nameParts[0] || '',
        last_name: nameParts.slice(1).join(' '),
        phone: sepMatch[1]
      })
      continue
    }

    // Sin separador: tomamos el último bloque numérico como teléfono
    const phoneMatch = line.match(/(\+?[\d\s-]{8,})$/)
    if (phoneMatch) {
      const phone = phoneMatch[1].trim()
      const namePart = line.slice(0, phoneMatch.index).trim()
      const nameParts = namePart.split(/\s+/).filter(Boolean)
      parsed.push({
        first_name: nameParts[0] || '',
        last_name: nameParts.slice(1).join(' '),
        phone
      })
    } else {
      parsed.push({ first_name: line, last_name: '', phone: '' })
    }
  }
  return parsed
}

const parsedBulkPreview = computed(() => parseBulkLines(bulkText.value))

async function handleBulkSubmit() {
  memberError.value = ''
  memberSuccess.value = ''
  const items = parsedBulkPreview.value
  if (items.length === 0) {
    memberError.value = 'Pega al menos una línea con nombre y teléfono.'
    return
  }

  isSavingMembers.value = true
  try {
    const res = await groupStore.bulkAddMembers(props.group.id, items)
    bulkText.value = ''
    memberSuccess.value = res.message || `Se agregaron ${items.length} familiares.`
  } catch (err: any) {
    memberError.value = extractErrorMessage(err, 'Revisa los datos de la lista.')
  } finally {
    isSavingMembers.value = false
  }
}

function startEditMember(member: GroupMemberSummary) {
  editingMember.value = member
  editForm.first_name = member.name || ''
  editForm.last_name = member.last_name || ''
  editForm.phone = member.admin_info?.phone || ''
  editError.value = ''
}

async function handleSaveEditMember() {
  if (!editingMember.value) return
  editError.value = ''
  isUpdatingMember.value = true
  try {
    await groupStore.updateManagedMember(props.group.id, editingMember.value.public_id, {
      first_name: editForm.first_name.trim(),
      last_name: editForm.last_name.trim(),
      phone: editForm.phone.trim()
    })
    editingMember.value = null
  } catch (err: any) {
    editError.value = extractErrorMessage(err, 'No se pudo actualizar el familiar.')
  } finally {
    isUpdatingMember.value = false
  }
}

async function handleRemoveMember(member: GroupMemberSummary) {
  if (typeof window !== 'undefined') {
    const ok = window.confirm(`¿Quitar a ${member.name} del grupo?`)
    if (!ok) return
  }
  memberError.value = ''
  try {
    await groupStore.removeGroupMember(props.group.id, member.public_id)
  } catch (err: any) {
    memberError.value = extractErrorMessage(err, 'No se pudo quitar al participante.')
  }
}

async function loadWhatsappMessages() {
  whatsappError.value = ''
  isLoadingWhatsapp.value = true
  try {
    const data = await groupStore.fetchWhatsAppMessages(props.group.id)
    whatsappItems.value = data.members
  } catch (err: any) {
    whatsappError.value = extractErrorMessage(
      err,
      'No se pudieron cargar los mensajes de WhatsApp.'
    )
  } finally {
    isLoadingWhatsapp.value = false
  }
}

async function handleSendWhatsApp(item: WhatsAppMessageItem) {
  if (!item.whatsapp_url) return
  if (typeof window !== 'undefined') {
    window.open(item.whatsapp_url, '_blank', 'noopener,noreferrer')
  }
  try {
    const res = await groupStore.markWhatsAppSent(props.group.id, item.public_id, true)
    item.whatsapp_sent_at = res.whatsapp_sent_at
  } catch {
    // Si falla el marcado silencioso, no bloqueamos el envío en WhatsApp
  }
}

async function handleRegenerateAndSend(item: WhatsAppMessageItem) {
  regeneratingId.value = item.public_id
  whatsappError.value = ''
  try {
    const updated = await groupStore.regenerateWhatsAppMessage(props.group.id, item.public_id)
    const idx = whatsappItems.value.findIndex((m) => m.public_id === item.public_id)
    if (idx !== -1) {
      whatsappItems.value[idx] = updated
    }
    if (updated.whatsapp_url && typeof window !== 'undefined') {
      window.open(updated.whatsapp_url, '_blank', 'noopener,noreferrer')
    }
    const res = await groupStore.markWhatsAppSent(props.group.id, item.public_id, true)
    if (idx !== -1) {
      whatsappItems.value[idx].whatsapp_sent_at = res.whatsapp_sent_at
    }
  } catch (err: any) {
    whatsappError.value = extractErrorMessage(err, 'No se pudo regenerar el mensaje.')
  } finally {
    regeneratingId.value = null
  }
}

async function handleCopyMessage(item: WhatsAppMessageItem) {
  if (!item.message || typeof navigator === 'undefined') return
  try {
    await navigator.clipboard.writeText(item.message)
    copiedMemberId.value = item.public_id
    setTimeout(() => {
      if (copiedMemberId.value === item.public_id) copiedMemberId.value = null
    }, 3000)
  } catch {
    // Ignorar si clipboard no está disponible
  }
}
</script>

<template>
  <div class="space-y-4">
    <!-- 1. REGISTRO DE FAMILIARES (ANTES DEL SORTEO) -->
    <section
      v-if="isOpen"
      class="card-elevated rounded-2xl p-5 bg-[#FCFAF5] space-y-4"
    >
      <div class="flex items-start justify-between gap-2 border-b-2 border-[#D8C7B0] pb-2.5">
        <div>
          <span class="text-xs font-black uppercase tracking-wider text-[#245842] block">
            Registro Familiar Sin Correo
          </span>
          <h2 class="text-lg font-black text-[#1A241E]">
            Agregar Familiares por Teléfono
          </h2>
        </div>
        <span class="text-xl">👨‍👩‍👧‍👦</span>
      </div>

      <!-- Selector: Uno por uno vs Pegar lista -->
      <div class="grid grid-cols-2 p-1 rounded-xl bg-[#EFE8DC] border-2 border-[#D8C7B0] gap-1">
        <button
          type="button"
          class="py-2 rounded-lg text-xs font-extrabold transition-all cursor-pointer"
          :class="
            addMode === 'single'
              ? 'bg-[#245842] text-white shadow-sm'
              : 'text-[#4E5E55] hover:text-[#1A241E]'
          "
          @click="addMode = 'single'"
        >
          Uno por uno
        </button>
        <button
          type="button"
          class="py-2 rounded-lg text-xs font-extrabold transition-all cursor-pointer"
          :class="
            addMode === 'bulk'
              ? 'bg-[#245842] text-white shadow-sm'
              : 'text-[#4E5E55] hover:text-[#1A241E]'
          "
          @click="addMode = 'bulk'"
        >
          Pegar lista
        </button>
      </div>

      <!-- Formulario Individual -->
      <form
        v-if="addMode === 'single'"
        class="space-y-3"
        @submit.prevent="handleAddSingleMember"
      >
        <div class="grid grid-cols-2 gap-2.5">
          <div>
            <label class="block text-xs font-extrabold text-[#1A241E] mb-1">
              Nombre *
            </label>
            <input
              v-model="singleForm.first_name"
              type="text"
              placeholder="Ej: Rosa"
              required
              class="w-full px-3 py-2.5 rounded-xl bg-white border-2 border-[#D8C7B0] text-sm font-semibold focus:outline-none focus:border-[#245842]"
            />
          </div>
          <div>
            <label class="block text-xs font-extrabold text-[#1A241E] mb-1">
              Apellido
            </label>
            <input
              v-model="singleForm.last_name"
              type="text"
              placeholder="Ej: Pérez"
              class="w-full px-3 py-2.5 rounded-xl bg-white border-2 border-[#D8C7B0] text-sm font-semibold focus:outline-none focus:border-[#245842]"
            />
          </div>
        </div>

        <div>
          <label class="block text-xs font-extrabold text-[#1A241E] mb-1">
            Teléfono WhatsApp *
          </label>
          <input
            v-model="singleForm.phone"
            type="tel"
            inputmode="tel"
            placeholder="Ej: 9 1234 5678 o +54 9 11 1234 5678"
            required
            class="w-full px-3 py-2.5 rounded-xl bg-white border-2 border-[#D8C7B0] text-sm font-semibold focus:outline-none focus:border-[#245842]"
          />
          <span class="block text-[11px] font-medium text-[#4E5E55] mt-1">
            Chile: 9 1234 5678 (+56 automático). Otro país: incluye el + y código (ej: +54...).
          </span>
        </div>

        <button
          type="submit"
          :disabled="isSavingMembers"
          class="w-full h-12 rounded-xl btn-tactile-primary text-xs font-black flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
        >
          <span>{{ isSavingMembers ? 'Agregando...' : '+ Agregar familiar al grupo' }}</span>
        </button>
      </form>

      <!-- Formulario Pegar Lista -->
      <form v-else class="space-y-3" @submit.prevent="handleBulkSubmit">
        <div>
          <label class="block text-xs font-extrabold text-[#1A241E] mb-1">
            Pega una persona por línea (Nombre Apellido, Teléfono):
          </label>
          <textarea
            v-model="bulkText"
            rows="4"
            placeholder="Rosa Pérez, 912345678&#10;Juan Soto, +56987654321&#10;Tía Carmen 955554444"
            class="w-full px-3 py-2.5 rounded-xl bg-white border-2 border-[#D8C7B0] text-xs font-semibold focus:outline-none focus:border-[#245842]"
          />
          <span class="block text-[11px] font-bold text-[#245842] mt-1">
            {{ parsedBulkPreview.length }} persona(s) detectada(s)
          </span>
        </div>

        <button
          type="submit"
          :disabled="isSavingMembers || parsedBulkPreview.length === 0"
          class="w-full h-12 rounded-xl btn-tactile-primary text-xs font-black cursor-pointer disabled:opacity-50"
        >
          {{ isSavingMembers ? 'Guardando lista...' : `Agregar ${parsedBulkPreview.length} familiar(es)` }}
        </button>
      </form>

      <p
        v-if="memberError"
        class="text-xs font-bold text-[#8C1B1D] bg-[#FCE6E6] p-3 rounded-xl border-2 border-[#ECA7A8]"
      >
        {{ memberError }}
      </p>
      <p
        v-if="memberSuccess"
        class="text-xs font-bold text-[#14422E] bg-[#D2EBDC] p-3 rounded-xl border-2 border-[#81BFA0]"
      >
        {{ memberSuccess }}
      </p>

      <!-- Gestión rápida de teléfonos registrados (editar/quitar) -->
      <div
        v-if="group.members && group.members.length > 0"
        class="pt-2 border-t-2 border-[#D8C7B0] space-y-2"
      >
        <p class="text-xs font-black text-[#4E5E55]">
          Administrar participantes ({{ group.members.length }}):
        </p>
        <div
          v-for="m in group.members"
          :key="m.public_id"
          class="flex items-center justify-between gap-2 bg-white p-2.5 rounded-xl border border-[#D8C7B0]"
        >
          <div class="min-w-0">
            <p class="text-xs font-extrabold text-[#1A241E] truncate">
              {{ m.name }} {{ m.last_name || '' }}
            </p>
            <p class="text-[11px] font-semibold text-[#4E5E55]">
              {{ m.admin_info?.phone || 'Sin teléfono (registrado con correo)' }}
            </p>
          </div>
          <div
            v-if="m.public_id !== authStore.currentUser?.public_id"
            class="flex items-center gap-1.5 shrink-0"
          >
            <button
              v-if="m.admin_info?.is_managed_member"
              type="button"
              class="px-2.5 py-1 rounded-lg bg-[#EFE8DC] hover:bg-[#D8C7B0] text-[11px] font-black text-[#1A241E] cursor-pointer"
              @click="startEditMember(m)"
            >
              Editar
            </button>
            <button
              type="button"
              class="px-2.5 py-1 rounded-lg bg-[#FCE6E6] hover:bg-[#ECA7A8] text-[11px] font-black text-[#8C1B1D] cursor-pointer"
              @click="handleRemoveMember(m)"
            >
              Quitar
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- 2. ENVIAR RESULTADOS POR WHATSAPP (DESPUÉS DEL SORTEO) -->
    <section
      v-if="isDrawn"
      class="card-elevated rounded-2xl p-5 bg-[#FCFAF5] space-y-4"
    >
      <div class="flex items-start justify-between gap-2 border-b-2 border-[#D8C7B0] pb-2.5">
        <div>
          <span class="text-xs font-black uppercase tracking-wider text-[#245842] block">
            Paso Final · WhatsApp
          </span>
          <h2 class="text-lg font-black text-[#1A241E]">
            Enviar Link Personal a la Familia
          </h2>
          <p class="text-xs font-medium text-[#4E5E55] mt-0.5">
            Toca el botón verde de cada familiar para abrir su WhatsApp con el mensaje y link listos.
          </p>
        </div>
        <span class="text-xs font-black px-2.5 py-1 rounded-full bg-[#D2EBDC] text-[#14422E] border border-[#81BFA0] shrink-0">
          {{ sentCount }} / {{ withPhoneCount }} enviados
        </span>
      </div>

      <div v-if="isLoadingWhatsapp" class="text-xs font-bold text-[#4E5E55] py-4 text-center">
        Preparando mensajes de WhatsApp...
      </div>

      <p
        v-if="whatsappError"
        class="text-xs font-bold text-[#8C1B1D] bg-[#FCE6E6] p-3 rounded-xl border-2 border-[#ECA7A8]"
      >
        {{ whatsappError }}
      </p>

      <div v-if="!isLoadingWhatsapp && whatsappItems.length > 0" class="space-y-3">
        <div
          v-for="item in whatsappItems"
          :key="item.public_id"
          class="bg-white rounded-2xl border-2 p-3.5 space-y-2.5"
          :class="item.whatsapp_sent_at ? 'border-[#81BFA0] bg-[#F7FBF9]' : 'border-[#D8C7B0]'"
        >
          <div class="flex items-center justify-between gap-2">
            <div class="min-w-0">
              <p class="text-sm font-black text-[#1A241E] truncate">
                {{ item.name }}
              </p>
              <p class="text-xs font-semibold text-[#4E5E55]">
                {{ item.phone || 'Sin teléfono registrado' }}
              </p>
            </div>
            <span
              v-if="item.whatsapp_sent_at"
              class="text-[11px] font-black px-2.5 py-1 rounded-full bg-[#D2EBDC] text-[#14422E] border border-[#81BFA0] shrink-0"
            >
              ✅ Enviado
            </span>
            <span
              v-else-if="item.phone"
              class="text-[11px] font-black px-2.5 py-1 rounded-full bg-[#FDF9F0] text-[#844322] border border-[#EBD7B2] shrink-0"
            >
              Pendiente
            </span>
          </div>

          <div v-if="item.phone" class="flex flex-wrap items-center gap-2">
            <button
              v-if="item.whatsapp_url && !item.whatsapp_sent_at"
              type="button"
              class="flex-1 min-w-[180px] h-11 px-4 rounded-xl bg-[#1D8F4E] hover:bg-[#16733E] text-white font-black text-xs shadow-sm flex items-center justify-center gap-2 cursor-pointer"
              @click="handleSendWhatsApp(item)"
            >
              <span>📲 Enviar por WhatsApp</span>
            </button>

            <button
              v-else
              type="button"
              :disabled="regeneratingId === item.public_id"
              class="flex-1 min-w-[180px] h-11 px-4 rounded-xl bg-[#EFE8DC] hover:bg-[#D8C7B0] text-[#1A241E] border-2 border-[#D8C7B0] font-black text-xs flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
              @click="handleRegenerateAndSend(item)"
            >
              <span>
                {{ regeneratingId === item.public_id ? 'Generando...' : '🔄 Reenviar con nuevo PIN' }}
              </span>
            </button>

            <button
              v-if="item.message"
              type="button"
              class="h-11 px-3 rounded-xl bg-white border-2 border-[#D8C7B0] hover:bg-[#F2ECE1] text-xs font-extrabold text-[#4E5E55] cursor-pointer"
              @click="handleCopyMessage(item)"
            >
              {{ copiedMemberId === item.public_id ? '¡Copiado!' : 'Copiar' }}
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- MODAL SIMPLE DE EDICIÓN DE FAMILIAR -->
    <div
      v-if="editingMember"
      class="fixed inset-0 z-[100] bg-[#1A241E]/60 backdrop-blur-sm flex items-center justify-center p-4"
    >
      <div class="w-full max-w-[400px] bg-white rounded-2xl border-2 border-[#D8C7B0] p-5 space-y-4 shadow-xl">
        <div class="flex items-center justify-between border-b border-[#D8C7B0] pb-2">
          <h3 class="text-base font-black text-[#1A241E]">Editar Familiar</h3>
          <button
            type="button"
            class="text-sm font-black text-[#4E5E55] px-2 py-1 cursor-pointer"
            @click="editingMember = null"
          >
            ✕
          </button>
        </div>

        <form class="space-y-3" @submit.prevent="handleSaveEditMember">
          <div>
            <label class="block text-xs font-extrabold text-[#1A241E] mb-1">Nombre *</label>
            <input
              v-model="editForm.first_name"
              type="text"
              required
              class="w-full px-3 py-2.5 rounded-xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-sm font-semibold"
            />
          </div>
          <div>
            <label class="block text-xs font-extrabold text-[#1A241E] mb-1">Apellido</label>
            <input
              v-model="editForm.last_name"
              type="text"
              class="w-full px-3 py-2.5 rounded-xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-sm font-semibold"
            />
          </div>
          <div>
            <label class="block text-xs font-extrabold text-[#1A241E] mb-1">Teléfono *</label>
            <input
              v-model="editForm.phone"
              type="tel"
              inputmode="tel"
              required
              class="w-full px-3 py-2.5 rounded-xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-sm font-semibold"
            />
          </div>

          <p v-if="editError" class="text-xs font-bold text-[#8C1B1D]">
            {{ editError }}
          </p>

          <div class="flex gap-2 pt-1">
            <button
              type="button"
              class="flex-1 h-11 rounded-xl bg-[#EFE8DC] text-xs font-black text-[#1A241E] cursor-pointer"
              @click="editingMember = null"
            >
              Cancelar
            </button>
            <button
              type="submit"
              :disabled="isUpdatingMember"
              class="flex-1 h-11 rounded-xl btn-tactile-primary text-xs font-black cursor-pointer"
            >
              {{ isUpdatingMember ? 'Guardando...' : 'Guardar' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
