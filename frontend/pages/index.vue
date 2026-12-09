<script setup lang="ts">
// Vista de Inicio — Alto Contraste, Tarjetas Claras, Flexbox Robusto y sin Desbordes
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '~/stores/auth'
import { useGroupStore } from '~/stores/groups'

const authStore = useAuthStore()
const groupStore = useGroupStore()
const router = useRouter()

const authMode = ref<'login' | 'register'>('login')
const authError = ref('')
const isSubmittingAuth = ref(false)

const authForm = reactive({
  email: '',
  name: '',
  password: ''
})

const showInviteCodeInput = ref(false)
const inviteCodeInput = ref('')
const inviteCodeError = ref('')

const showCreateGroupModal = ref(false)
const showProfileWizardModal = ref(false)

const daysUntilChristmas = computed(() => {
  const now = new Date()
  const year = now.getMonth() === 11 && now.getDate() > 24 ? now.getFullYear() + 1 : now.getFullYear()
  const christmas = new Date(year, 11, 24)
  const diffTime = christmas.getTime() - now.getTime()
  return Math.max(0, Math.ceil(diffTime / (1000 * 60 * 60 * 24)))
})

watch(
  () => authStore.isAuthenticated,
  async (loggedIn) => {
    if (loggedIn) {
      await groupStore.fetchMyGroups()
    }
  },
  { immediate: true }
)

onMounted(async () => {
  if (authStore.isAuthenticated) {
    await groupStore.fetchMyGroups()
  }
})

async function handleAuthSubmit() {
  authError.value = ''
  isSubmittingAuth.value = true
  try {
    if (authMode.value === 'login') {
      await authStore.login({
        email: authForm.email.trim(),
        password: authForm.password
      })
    } else {
      await authStore.register({
        email: authForm.email.trim(),
        name: authForm.name.trim(),
        password: authForm.password
      })
      showProfileWizardModal.value = true
    }
    await groupStore.fetchMyGroups()
  } catch (err: any) {
    const data = err?.data
    authError.value =
      data?.non_field_errors?.[0] ||
      data?.email?.[0] ||
      data?.password?.[0] ||
      data?.detail ||
      'No pudimos procesar tu solicitud. Verifica tus datos.'
  } finally {
    isSubmittingAuth.value = false
  }
}

function handleOpenInviteCode() {
  inviteCodeError.value = ''
  let raw = inviteCodeInput.value.trim()
  if (!raw) {
    inviteCodeError.value = 'Ingresa el código o enlace del grupo.'
    return
  }
  if (raw.includes('/invite/')) {
    raw = raw.split('/invite/')[1].replace(/\/$/, '').split('?')[0]
  }
  router.push(`/invite/${encodeURIComponent(raw)}`)
}

function formatCLP(amount: number): string {
  return new Intl.NumberFormat('es-CL', {
    style: 'currency',
    currency: 'CLP',
    maximumFractionDigits: 0
  }).format(amount)
}

function handleGroupCreated(groupId: string) {
  router.push(`/groups/${groupId}`)
}
</script>

<template>
  <div class="space-y-6 w-full">
    <!-- SALUDO & ESTAMPILLA DE CUENTA REGRESIVA CON VOLUMEN -->
    <section class="card-elevated rounded-2xl p-4 bg-white flex flex-row items-center justify-between gap-3 w-full">
      <div class="flex-1 min-w-0 space-y-1">
        <span class="inline-flex items-center gap-1.5 px-3 py-0.5 rounded-full text-xs font-extrabold uppercase tracking-wide bg-[#D2EBDC] text-[#14422E] border border-[#81BFA0]">
          🎄 Edición Familiar 2026
        </span>
        <h1 class="text-xl sm:text-2xl font-extrabold text-[#1A241E] leading-tight break-words">
          {{ authStore.currentUser ? `¡Hola, ${authStore.currentUser.name}!` : '¡Amigo Secreto!' }}
        </h1>
        <p class="text-xs font-semibold text-[#4E5E55] leading-snug">
          Organiza tus regalos y descubre tu Amigo Secreto.
        </p>
      </div>

      <!-- Estampilla de cuenta regresiva con borde doble y sombra fija -->
      <div class="bg-[#FCFAF5] border-2 border-dashed border-[#C99742] rounded-xl py-2 px-3 shadow-md flex flex-col items-center justify-center w-24 shrink-0 text-center">
        <span class="text-[10px] uppercase font-black text-[#844322] border-b border-[#EED8A1] pb-0.5 w-full">
          FALTAN
        </span>
        <span class="text-2xl sm:text-3xl font-black leading-tight text-[#245842] my-0.5">
          {{ daysUntilChristmas }}
        </span>
        <span class="text-[11px] font-black text-[#1A241E] leading-none">DÍAS</span>
        <span class="text-[9px] font-bold text-[#C99742] tracking-tighter mt-0.5">★ 24 DIC ★</span>
      </div>
    </section>

    <!-- BLOQUE DESTACADO: ¿TIENES CÓDIGO DE INVITACIÓN? -->
    <div class="card-elevated rounded-2xl p-4 bg-[#FCFAF5] space-y-3 w-full">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-xl bg-[#C99742]/20 text-[#844322] border-2 border-[#C99742] flex items-center justify-center shrink-0">
            <span class="material-symbols-outlined text-[24px]">mail</span>
          </div>
          <div class="min-w-0">
            <h2 class="text-sm font-extrabold text-[#1A241E] leading-tight">
              ¿Tienes un código de grupo?
            </h2>
            <p class="text-xs font-medium text-[#4E5E55]">
              Únete al intercambio de tu familia o amigos
            </p>
          </div>
        </div>
        <button
          type="button"
          class="w-full sm:w-auto px-4 py-2 rounded-xl bg-white border-2 border-[#D8C7B0] font-extrabold text-xs text-[#245842] shadow-sm hover:bg-[#F2ECE1] transition-all cursor-pointer text-center"
          @click="showInviteCodeInput = !showInviteCodeInput"
        >
          {{ showInviteCodeInput ? 'Ocultar' : 'Ingresar código' }}
        </button>
      </div>

      <form
        v-if="showInviteCodeInput"
        class="flex flex-row items-center gap-2 pt-1"
        @submit.prevent="handleOpenInviteCode"
      >
        <input
          v-model="inviteCodeInput"
          type="text"
          placeholder="Pega el código o link aquí..."
          class="flex-1 min-w-0 px-3.5 py-2.5 rounded-xl bg-white border-2 border-[#D8C7B0] text-sm font-medium focus:outline-none focus:border-[#245842]"
        />
        <button
          type="submit"
          class="px-4 py-2.5 rounded-xl btn-tactile-primary text-xs font-extrabold shrink-0 cursor-pointer"
        >
          Ir →
        </button>
      </form>
      <p v-if="inviteCodeError" class="text-xs font-bold text-[#8C1B1D]">
        {{ inviteCodeError }}
      </p>
    </div>

    <!-- ACCESO PARA NO AUTENTICADOS (FORMULARIO CON BOTONES GRANDES Y CLAROS) -->
    <section
      v-if="!authStore.isAuthenticated"
      class="card-elevated rounded-2xl p-5 space-y-4 w-full"
    >
      <div class="text-center space-y-1">
        <h2 class="text-xl font-extrabold text-[#1A241E]">
          Ingresa a tu Amigo Secreto
        </h2>
        <p class="text-xs font-medium text-[#4E5E55]">
          Inicia sesión para ver tu grupo o crear uno nuevo para tu familia.
        </p>
      </div>

      <!-- Selector tipo pestañas visibles con borde -->
      <div class="grid grid-cols-2 p-1 rounded-xl bg-[#EFE8DC] border-2 border-[#D8C7B0] gap-1">
        <button
          type="button"
          class="py-2.5 rounded-lg text-xs font-extrabold transition-all cursor-pointer text-center"
          :class="
            authMode === 'login'
              ? 'bg-[#245842] text-white shadow-sm'
              : 'text-[#4E5E55] hover:text-[#1A241E]'
          "
          @click="authMode = 'login'"
        >
          Ya tengo cuenta
        </button>
        <button
          type="button"
          class="py-2.5 rounded-lg text-xs font-extrabold transition-all cursor-pointer text-center"
          :class="
            authMode === 'register'
              ? 'bg-[#245842] text-white shadow-sm'
              : 'text-[#4E5E55] hover:text-[#1A241E]'
          "
          @click="authMode = 'register'"
        >
          Crear cuenta nueva
        </button>
      </div>

      <form class="space-y-3.5" @submit.prevent="handleAuthSubmit">
        <div v-if="authMode === 'register'">
          <label class="block text-xs font-extrabold text-[#1A241E] uppercase mb-1">
            Tu Nombre Completo
          </label>
          <input
            v-model="authForm.name"
            type="text"
            required
            placeholder="Ej: Matías Aguilar"
            class="w-full px-3.5 py-3 rounded-xl bg-white border-2 border-[#D8C7B0] text-sm font-medium focus:border-[#245842] focus:outline-none"
          />
        </div>

        <div>
          <label class="block text-xs font-extrabold text-[#1A241E] uppercase mb-1">
            Tu Correo Electrónico
          </label>
          <input
            v-model="authForm.email"
            type="email"
            required
            placeholder="ejemplo@correo.com"
            class="w-full px-3.5 py-3 rounded-xl bg-white border-2 border-[#D8C7B0] text-sm font-medium focus:border-[#245842] focus:outline-none"
          />
        </div>

        <div>
          <label class="block text-xs font-extrabold text-[#1A241E] uppercase mb-1">
            Contraseña
          </label>
          <input
            v-model="authForm.password"
            type="password"
            required
            minlength="6"
            placeholder="Al menos 6 letras o números"
            class="w-full px-3.5 py-3 rounded-xl bg-white border-2 border-[#D8C7B0] text-sm font-medium focus:border-[#245842] focus:outline-none"
          />
        </div>

        <p
          v-if="authError"
          class="text-xs font-bold text-[#8C1B1D] bg-[#FCE6E6] p-3 rounded-xl border-2 border-[#ECA7A8]"
        >
          {{ authError }}
        </p>

        <button
          type="submit"
          :disabled="isSubmittingAuth"
          class="w-full py-3.5 rounded-xl btn-tactile-primary font-extrabold text-sm flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
        >
          <span>{{ authMode === 'login' ? 'Entrar a mis Grupos' : 'Registrarme' }}</span>
          <span class="material-symbols-outlined text-[18px]">arrow_forward</span>
        </button>
      </form>

      <div class="pt-3 border-t-2 border-[#EFE8DC] text-center space-y-2">
        <p class="text-xs font-semibold text-[#4E5E55]">
          ¿Te llegó un mensaje por WhatsApp sin correo?
        </p>
        <NuxtLink
          to="/entrar"
          class="w-full py-3 rounded-xl bg-[#FDF9F0] border-2 border-[#C99742] text-xs font-black text-[#844322] flex items-center justify-center gap-2 hover:bg-[#EFE8DC] transition-colors"
        >
          <span>📱 Entrar con mi teléfono y PIN</span>
        </NuxtLink>
      </div>
    </section>

    <!-- VISTA PRINCIPAL CON SESIÓN INICIADA -->
    <template v-else>
      <!-- ALERTA SI FALTA COMPLETAR LA FICHA -->
      <div
        v-if="!authStore.currentUser?.is_profile_complete"
        class="card-elevated rounded-2xl p-4 bg-[#FCE6E6] border-2 border-[#ECA7A8] flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-sm w-full"
      >
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-xl bg-[#9E2A2B] text-white flex items-center justify-center shrink-0">
            <span class="material-symbols-outlined text-[24px]">edit_note</span>
          </div>
          <div class="min-w-0">
            <h3 class="text-sm font-extrabold text-[#8C1B1D] leading-tight">
              Faltan tus tallas y deseos
            </h3>
            <p class="text-xs font-medium text-[#1A241E]">
              Completa tu ficha para que acierten en tu regalo
            </p>
          </div>
        </div>
        <button
          type="button"
          class="w-full sm:w-auto px-4 py-2.5 rounded-xl btn-tactile-danger text-xs font-extrabold shrink-0 cursor-pointer text-center"
          @click="showProfileWizardModal = true"
        >
          Llenar ahora
        </button>
      </div>

      <!-- ENCABEZADO DE MIS GRUPOS CON BOTÓN DESTACADO -->
      <div class="flex items-center justify-between pt-1 w-full">
        <div>
          <h2 class="text-xl font-extrabold text-[#1A241E] leading-none">
            Mis Grupos
          </h2>
          <p class="text-xs font-medium text-[#4E5E55] mt-1">
            Intercambios donde participas
          </p>
        </div>
        <button
          type="button"
          class="px-3.5 py-2 rounded-xl btn-tactile-primary text-xs font-extrabold flex items-center gap-1.5 cursor-pointer shrink-0"
          @click="showCreateGroupModal = true"
        >
          <span class="text-sm font-black">+</span>
          <span>Crear Grupo</span>
        </button>
      </div>

      <!-- LISTADO DE GRUPOS CON TARJETAS DE ALTO RELIEVE -->
      <div v-if="groupStore.isLoading && groupStore.groups.length === 0" class="card-elevated rounded-2xl p-6 text-center text-sm font-bold text-[#4E5E55] w-full">
        Cargando grupos...
      </div>

      <div v-else-if="groupStore.groups.length === 0" class="card-elevated rounded-2xl p-6 text-center space-y-3 w-full">
        <div class="w-14 h-14 mx-auto rounded-2xl bg-[#D2EBDC] text-[#245842] flex items-center justify-center text-3xl border-2 border-[#81BFA0]">
          🎁
        </div>
        <h3 class="text-lg font-extrabold text-[#1A241E]">
          Aún no tienes ningún grupo
        </h3>
        <p class="text-xs font-medium text-[#4E5E55] max-w-[280px] mx-auto">
          Crea un grupo para tu familia o pídele al organizador que te envíe el código.
        </p>
        <button
          type="button"
          class="px-5 py-3 rounded-xl btn-tactile-primary text-xs font-extrabold cursor-pointer"
          @click="showCreateGroupModal = true"
        >
          Crear mi primer grupo
        </button>
      </div>

      <div v-else class="space-y-4 w-full">
        <article
          v-for="group in groupStore.groups"
          :key="group.id"
          class="card-elevated rounded-2xl p-4 sm:p-5 space-y-3.5 w-full"
        >
          <div class="flex flex-col sm:flex-row sm:items-start justify-between gap-2 border-b-2 border-[#D8C7B0] pb-3">
            <div class="min-w-0">
              <div class="flex flex-wrap items-center gap-1.5 mb-1.5">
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
                  v-if="group.my_role === 'ADMIN'"
                  class="px-2 py-0.5 rounded-full text-[11px] font-black bg-[#FDF9F0] text-[#844322] border border-[#EBD7B2]"
                >
                  👑 Eres Administrador
                </span>
              </div>
              <h3 class="text-lg sm:text-xl font-extrabold text-[#1A241E] break-words leading-snug">
                {{ group.name }}
              </h3>
            </div>

            <div class="inline-flex sm:flex-col items-center justify-between sm:justify-center bg-[#EFE8DC] border border-[#D8C7B0] px-3 py-1 sm:py-1.5 rounded-xl text-center self-start sm:self-auto shrink-0 gap-1">
              <span class="text-[10px] font-extrabold text-[#4E5E55] uppercase">Miembros:</span>
              <strong class="text-sm sm:text-base font-extrabold text-[#1A241E]">{{ group.member_count }}</strong>
            </div>
          </div>

          <!-- Datos de fecha y tope con cajas proporcionales -->
          <div class="grid grid-cols-2 gap-2">
            <div class="bg-[#F8F5EE] border-2 border-[#D8C7B0] rounded-xl p-2 sm:p-2.5 min-w-0">
              <span class="block text-[11px] font-extrabold uppercase text-[#4E5E55] truncate">
                📅 Entrega:
              </span>
              <strong class="text-xs sm:text-sm font-extrabold text-[#1A241E] block truncate">
                {{ group.event_date }}
              </strong>
            </div>
            <div class="bg-[#F8F5EE] border-2 border-[#D8C7B0] rounded-xl p-2 sm:p-2.5 min-w-0">
              <span class="block text-[11px] font-extrabold uppercase text-[#4E5E55] truncate">
                💰 Presupuesto:
              </span>
              <strong class="text-xs sm:text-sm font-extrabold text-[#844322] block truncate">
                {{ formatCLP(group.budget_max) }}
              </strong>
            </div>
          </div>

          <!-- BOTÓN DE ENTRADA CON CENTRADO ESTRICTO -->
          <NuxtLink
            :to="`/groups/${group.id}`"
            class="w-full py-3 px-4 rounded-xl btn-tactile-primary flex items-center justify-center gap-2 text-xs sm:text-sm font-extrabold cursor-pointer"
          >
            <span>Ver participantes y sorteo</span>
            <span class="material-symbols-outlined text-[18px]">arrow_forward</span>
          </NuxtLink>
        </article>
      </div>
    </template>

    <!-- Modales -->
    <CreateGroupModal
      v-model:visible="showCreateGroupModal"
      @created="handleGroupCreated"
    />
    <ProfileWizardModal v-model:visible="showProfileWizardModal" />
  </div>
</template>
