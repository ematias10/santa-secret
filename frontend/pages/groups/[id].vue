<script setup lang="ts">
// Vista de Detalle de Grupo — Accesibilidad Familiar, Jerarquía Clara y Relieve
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '~/stores/auth'
import { useGroupStore } from '~/stores/groups'
import type { GroupMemberSummary, UserGiftProfile } from '~/types'

const route = useRoute()
const authStore = useAuthStore()
const groupStore = useGroupStore()

const groupId = computed(() => String(route.params.id || ''))
const group = computed(() => groupStore.activeGroup)

const shareStatusMessage = ref('')
const drawError = ref('')
const drawSuccess = ref('')
const isExecutingDraw = ref(false)

const showProfileWizard = ref(false)
const showMemberModal = ref(false)
const selectedMemberProfile = ref<UserGiftProfile | null>(null)
const memberModalError = ref('')
const isLoadingMemberProfile = ref(false)

const exclusionForm = reactive({
  giver_public_id: '',
  excluded_receiver_public_id: '',
  bidirectional: true
})
const exclusionFeedback = ref('')

const approvedMembers = computed(() =>
  (group.value?.members || []).filter((m) => m.status === 'APPROVED')
)
const pendingMembers = computed(() =>
  (group.value?.members || []).filter((m) => m.status === 'PENDING')
)
const isAdmin = computed(() => group.value?.my_role === 'ADMIN')
const shortInviteCode = computed(() =>
  group.value?.invite_token ? group.value.invite_token.slice(0, 8) : ''
)

onMounted(async () => {
  await loadGroupPage()
})

async function loadGroupPage() {
  drawError.value = ''
  try {
    const loaded = await groupStore.fetchGroupDetail(groupId.value)
    if (
      loaded.exchange_type === 'SECRET_SANTA' &&
      loaded.status === 'DRAWN'
    ) {
      await groupStore.fetchMyMatch(groupId.value)
    } else {
      groupStore.myMatch = null
    }
  } catch (err: any) {
    drawError.value =
      err?.data?.detail || 'No se pudo cargar la información del grupo.'
  }
}

function formatCLP(amount: number): string {
  return new Intl.NumberFormat('es-CL', {
    style: 'currency',
    currency: 'CLP',
    maximumFractionDigits: 0
  }).format(amount)
}

async function handleShareInvite() {
  if (!group.value || typeof window === 'undefined') return
  const inviteUrl = `${window.location.origin}/invite/${group.value.invite_token}`
  const shareText = `🎄 ¡Únete a nuestro intercambio familiar "${group.value.name}"! Código de grupo: ${shortInviteCode.value}`

  if (navigator.share) {
    try {
      await navigator.share({
        title: `Invitación: ${group.value.name}`,
        text: shareText,
        url: inviteUrl
      })
      return
    } catch {
      // Fallback a clipboard
    }
  }

  try {
    await navigator.clipboard.writeText(inviteUrl)
    shareStatusMessage.value = '¡Enlace copiado! Puedes pegarlo en WhatsApp 📋'
    setTimeout(() => {
      shareStatusMessage.value = ''
    }, 4000)
  } catch {
    shareStatusMessage.value = inviteUrl
  }
}

async function handleExecuteDraw() {
  if (!group.value) return
  drawError.value = ''
  drawSuccess.value = ''
  isExecutingDraw.value = true
  try {
    const res = await groupStore.executeDraw(group.value.id)
    drawSuccess.value = res.message
    await groupStore.fetchMyMatch(group.value.id)
  } catch (err: any) {
    drawError.value =
      err?.data?.detail || 'No fue posible realizar el sorteo.'
  } finally {
    isExecutingDraw.value = false
  }
}

async function handleRevealMatch() {
  if (!group.value) return
  await groupStore.revealMyMatch(group.value.id)
}

async function handleInspectMember(member: GroupMemberSummary) {
  if (!group.value) return
  if (member.public_id === authStore.currentUser?.public_id) {
    showProfileWizard.value = true
    return
  }

  showMemberModal.value = true
  selectedMemberProfile.value = null
  memberModalError.value = ''
  isLoadingMemberProfile.value = true
  try {
    selectedMemberProfile.value = await groupStore.fetchMemberGiftProfile(
      group.value.id,
      member.public_id
    )
  } catch (err: any) {
    memberModalError.value =
      err?.data?.detail ||
      'En Amigo Secreto solo puedes ver la ficha de la persona que te tocó en el sorteo.'
  } finally {
    isLoadingMemberProfile.value = false
  }
}

async function handleAddExclusion() {
  if (!group.value) return
  exclusionFeedback.value = ''
  if (
    !exclusionForm.giver_public_id ||
    !exclusionForm.excluded_receiver_public_id
  ) {
    exclusionFeedback.value = 'Selecciona a ambos participantes para crear la regla.'
    return
  }
  try {
    await groupStore.addExclusionRule(group.value.id, {
      giver_public_id: exclusionForm.giver_public_id,
      excluded_receiver_public_id: exclusionForm.excluded_receiver_public_id,
      bidirectional: exclusionForm.bidirectional
    })
    exclusionForm.giver_public_id = ''
    exclusionForm.excluded_receiver_public_id = ''
    exclusionFeedback.value = 'Regla agregada con éxito.'
  } catch (err: any) {
    exclusionFeedback.value =
      err?.data?.detail || 'No se pudo guardar la restricción.'
  }
}

async function handleApproveMember(userPublicId: string) {
  if (!group.value) return
  await groupStore.approvePendingMember(group.value.id, userPublicId)
}
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <NuxtLink
        to="/"
        class="inline-flex items-center gap-1.5 text-xs font-black text-[#1A241E] bg-[#EFE8DC] px-3 py-1.5 rounded-xl border border-[#D8C7B0] hover:bg-[#D8C7B0] transition-colors"
      >
        ← Volver a Mis Grupos
      </NuxtLink>
      <button
        type="button"
        class="text-xs font-black text-[#245842] underline flex items-center gap-1 cursor-pointer"
        @click="showProfileWizard = true"
      >
        <span class="material-symbols-outlined text-[16px]">edit_note</span>
        Editar mis tallas
      </button>
    </div>

    <div
      v-if="groupStore.isLoading && !group"
      class="card-elevated rounded-2xl p-8 text-center text-sm font-bold text-[#4E5E55]"
    >
      Cargando información del grupo...
    </div>

    <template v-else-if="group">
      <!-- CABECERA DEL GRUPO CON RELIEVE Y DETALLES CLAROS -->
      <article class="card-elevated rounded-2xl p-5 space-y-4">
        <div class="flex items-start justify-between gap-2 border-b-2 border-[#D8C7B0] pb-3">
          <div>
            <div class="flex items-center gap-2 mb-1.5">
              <span
                class="px-2.5 py-0.5 rounded-full text-xs font-black uppercase border"
                :class="
                  group.status === 'DRAWN'
                    ? 'bg-[#D2EBDC] text-[#14422E] border-[#81BFA0]'
                    : 'bg-[#EFE8DC] text-[#4E5E55] border-[#D8C7B0]'
                "
              >
                {{ group.status === 'DRAWN' ? '✨ Sorteo Realizado' : '📬 Abierto a Registro' }}
              </span>
              <span
                v-if="isAdmin"
                class="px-2 py-0.5 rounded-full text-[11px] font-black bg-[#FDF9F0] text-[#844322] border border-[#EBD7B2]"
              >
                👑 Administrador
              </span>
            </div>
            <h1 class="text-2xl font-black text-[#1A241E]">
              {{ group.name }}
            </h1>
            <p v-if="group.description" class="text-xs font-medium text-[#4E5E55] mt-1">
              "{{ group.description }}"
            </p>
          </div>
        </div>

        <!-- Cajas de Fecha y Presupuesto -->
        <div class="grid grid-cols-2 gap-2.5">
          <div class="bg-[#F8F5EE] border-2 border-[#D8C7B0] rounded-xl p-3">
            <span class="block text-[11px] font-black uppercase text-[#4E5E55]">
              📅 Entrega de Regalos:
            </span>
            <strong class="text-sm font-black text-[#1A241E]">
              {{ group.event_date }}
            </strong>
          </div>
          <div class="bg-[#F8F5EE] border-2 border-[#D8C7B0] rounded-xl p-3">
            <span class="block text-[11px] font-black uppercase text-[#4E5E55]">
              💰 Presupuesto Máximo:
            </span>
            <strong class="text-sm font-black text-[#844322]">
              {{ formatCLP(group.budget_max) }}
            </strong>
          </div>
        </div>

        <!-- Botón Grande de Compartir Invitación por WhatsApp -->
        <button
          type="button"
          class="w-full h-12 rounded-xl btn-tactile-primary text-xs font-extrabold flex items-center justify-center gap-2 cursor-pointer"
          @click="handleShareInvite"
        >
          <span class="material-symbols-outlined text-[20px]">share</span>
          <span>Compartir link de invitación (Código: {{ shortInviteCode }})</span>
        </button>

        <p v-if="shareStatusMessage" class="text-xs text-center font-black text-[#245842] bg-[#D2EBDC] p-2 rounded-xl border border-[#81BFA0]">
          {{ shareStatusMessage }}
        </p>
      </article>

      <!-- SOBRE DE LACRE ARTESANAL (REVELACIÓN DE SORTEO) -->
      <section
        v-if="
          group.exchange_type === 'SECRET_SANTA' &&
          group.status === 'DRAWN' &&
          groupStore.myMatch
        "
      >
        <SecretRevealCard
          :match="groupStore.myMatch"
          @reveal="handleRevealMatch"
        />
      </section>

      <!-- PANEL FAMILIAR DEL ADMINISTRADOR (REGISTRO SIN CORREO Y ENVÍO POR WHATSAPP) -->
      <FamilyAdminPanel v-if="isAdmin" :group="group" />

      <!-- PANEL DE ADMINISTRACIÓN: REALIZAR SORTEO (SI ES ADMIN) -->
      <section
        v-if="
          isAdmin &&
          group.exchange_type === 'SECRET_SANTA' &&
          group.status === 'OPEN'
        "
        class="card-elevated rounded-2xl p-5 bg-[#FCFAF5] space-y-4"
      >
        <div class="flex items-center justify-between border-b-2 border-[#D8C7B0] pb-2.5">
          <div>
            <span class="text-xs font-black uppercase tracking-wider text-[#9E2A2B] block">
              Panel de Administración
            </span>
            <h2 class="text-lg font-black text-[#1A241E]">
              Sorteo de Amigo Secreto
            </h2>
          </div>
          <span class="text-xs font-extrabold bg-[#EFE8DC] px-2.5 py-1 rounded-full border border-[#D8C7B0]">
            {{ approvedMembers.length }} de 3 mínimos
          </span>
        </div>

        <!-- Reglas de Exclusión con Controles Claros -->
        <div class="p-3.5 bg-white rounded-xl border-2 border-[#D8C7B0] space-y-2.5">
          <h3 class="text-xs font-black text-[#1A241E]">
            Restricciones de Sorteo (Ej: Parejas que no se regalan entre sí):
          </h3>

          <div class="grid grid-cols-2 gap-2">
            <select
              v-model="exclusionForm.giver_public_id"
              class="p-2 rounded-xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-xs font-bold text-[#1A241E]"
            >
              <option value="">Participante 1...</option>
              <option
                v-for="m in approvedMembers"
                :key="m.public_id"
                :value="m.public_id"
              >
                {{ m.name }}
              </option>
            </select>

            <select
              v-model="exclusionForm.excluded_receiver_public_id"
              class="p-2 rounded-xl bg-[#F8F5EE] border-2 border-[#D8C7B0] text-xs font-bold text-[#1A241E]"
            >
              <option value="">Participante 2...</option>
              <option
                v-for="m in approvedMembers"
                :key="m.public_id"
                :value="m.public_id"
              >
                {{ m.name }}
              </option>
            </select>
          </div>

          <div class="flex items-center justify-between gap-2 pt-1">
            <label class="flex items-center gap-1.5 text-xs font-bold text-[#1A241E] cursor-pointer">
              <input
                v-model="exclusionForm.bidirectional"
                type="checkbox"
                class="w-4 h-4 accent-[#245842]"
              />
              Mutuo (ambos)
            </label>
            <button
              type="button"
              class="px-3.5 py-1.5 rounded-xl bg-[#EFE8DC] hover:bg-[#D8C7B0] text-xs font-black text-[#1A241E] border border-[#D8C7B0] cursor-pointer"
              @click="handleAddExclusion"
            >
              + Añadir restricción
            </button>
          </div>

          <p v-if="exclusionFeedback" class="text-xs font-bold text-[#245842]">
            {{ exclusionFeedback }}
          </p>

          <ul
            v-if="group.exclusions && group.exclusions.length > 0"
            class="space-y-1.5 pt-2 border-t-2 border-[#D8C7B0] text-xs font-bold text-[#4E5E55]"
          >
            <li
              v-for="(rule, idx) in group.exclusions"
              :key="idx"
              class="flex items-center gap-1.5 bg-[#F8F5EE] p-2 rounded-lg"
            >
              <span>🚫</span>
              <span><strong>{{ rule.giver_name }}</strong> no le regala a <strong>{{ rule.excluded_receiver_name }}</strong></span>
            </li>
          </ul>
        </div>

        <p v-if="drawError" class="text-xs font-bold text-[#8C1B1D] bg-[#FCE6E6] p-3 rounded-xl border-2 border-[#ECA7A8]">
          {{ drawError }}
        </p>

        <p v-if="drawSuccess" class="text-xs font-bold text-[#14422E] bg-[#D2EBDC] p-3 rounded-xl border-2 border-[#81BFA0]">
          {{ drawSuccess }}
        </p>

        <!-- BOTÓN DE SORTEO GRANDE Y DESTACADO -->
        <button
          type="button"
          :disabled="isExecutingDraw || approvedMembers.length < 3"
          class="w-full h-14 rounded-2xl btn-tactile-danger text-sm font-black flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
          @click="handleExecuteDraw"
        >
          <span class="material-symbols-outlined text-[24px]">casino</span>
          <span>
            {{
              isExecutingDraw
                ? 'Realizando sorteo...'
                : approvedMembers.length < 3
                  ? `Faltan ${3 - approvedMembers.length} participantes para sortear`
                  : '🎲 Realizar Sorteo de Amigo Secreto'
            }}
          </span>
        </button>
      </section>

      <!-- SOLICITUDES PENDIENTES DE APROBACIÓN -->
      <section
        v-if="isAdmin && pendingMembers.length > 0"
        class="card-elevated rounded-2xl p-4 bg-[#FDF9F0] border-2 border-[#EBD7B2] space-y-2.5"
      >
        <h3 class="text-xs font-black uppercase text-[#844322]">
          Solicitudes por Aprobar ({{ pendingMembers.length }})
        </h3>
        <div
          v-for="pending in pendingMembers"
          :key="pending.public_id"
          class="flex items-center justify-between bg-white p-3 rounded-xl border-2 border-[#D8C7B0]"
        >
          <div class="flex items-center gap-2.5">
            <AvatarBadge :seed="pending.avatar_seed" :name="pending.name" size="sm" />
            <span class="text-sm font-extrabold text-[#1A241E]">{{ pending.name }}</span>
          </div>
          <button
            type="button"
            class="px-4 py-2 rounded-xl btn-tactile-primary text-xs font-black cursor-pointer"
            @click="handleApproveMember(pending.public_id)"
          >
            Aprobar
          </button>
        </div>
      </section>

      <!-- LISTA DE PARTICIPANTES (FILAS GRANDES Y LEGIBLES) -->
      <section class="space-y-3">
        <div class="flex items-center justify-between">
          <h2 class="text-xl font-black text-[#1A241E]">
            Participantes ({{ approvedMembers.length }})
          </h2>
          <span class="text-xs font-semibold text-[#4E5E55]">
            Toca a alguien para ver su ficha
          </span>
        </div>

        <div class="space-y-2.5">
          <button
            v-for="member in approvedMembers"
            :key="member.public_id"
            type="button"
            class="w-full text-left rounded-2xl bg-white border-2 border-[#D8C7B0] p-4 shadow-sm hover:border-[#245842] hover:shadow-md transition-all flex items-center justify-between gap-3 cursor-pointer"
            @click="handleInspectMember(member)"
          >
            <div class="flex items-center gap-3 min-w-0">
              <AvatarBadge :seed="member.avatar_seed" :name="member.name" size="md" />
              <div class="truncate">
                <div class="flex items-center gap-2">
                  <span class="font-extrabold text-sm text-[#1A241E] truncate">
                    {{ member.name }}
                  </span>
                  <span
                    v-if="member.public_id === authStore.currentUser?.public_id"
                    class="text-[10px] font-black px-2 py-0.5 rounded-full bg-[#EFE8DC] text-[#1A241E]"
                  >
                    Tú
                  </span>
                  <span
                    v-if="member.role === 'ADMIN'"
                    class="text-[10px] font-black px-2 py-0.5 rounded-full bg-[#FDF9F0] text-[#844322] border border-[#EBD7B2]"
                  >
                    👑 Admin
                  </span>
                </div>
                <span class="text-xs font-medium text-[#4E5E55]">
                  {{
                    member.public_id === authStore.currentUser?.public_id
                      ? 'Toca para editar tus tallas'
                      : group.exchange_type === 'ALL_TO_ALL'
                        ? 'Ver ficha de deseos'
                        : 'Protegido por secreto'
                  }}
                </span>
              </div>
            </div>

            <ProfileStatusBadge :is-complete="member.is_profile_complete" />
          </button>
        </div>
      </section>
    </template>

    <!-- Modales -->
    <ProfileWizardModal
      v-model:visible="showProfileWizard"
      @saved="loadGroupPage"
    />
    <MemberGiftProfileModal
      v-model:visible="showMemberModal"
      :profile="selectedMemberProfile"
      :error-message="memberModalError"
      :is-loading="isLoadingMemberProfile"
    />
  </div>
</template>
