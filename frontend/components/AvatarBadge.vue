<script setup lang="ts">
// Componente atómico para renderizar un ícono genérico de perfil (sin avatares aleatorios)
import { computed } from 'vue'

const props = withDefaults(
  defineProps<{
    seed?: string
    name?: string
    size?: 'sm' | 'md' | 'lg' | 'xl'
  }>(),
  {
    seed: 'santa-cozy',
    name: 'Participante',
    size: 'md'
  }
)

const sizeClasses = computed(() => {
  switch (props.size) {
    case 'sm':
      return 'w-8 h-8 rounded-full'
    case 'lg':
      return 'w-14 h-14 rounded-2xl'
    case 'xl':
      return 'w-20 h-20 rounded-3xl'
    default:
      return 'w-11 h-11 rounded-2xl'
  }
})

const iconSizeClasses = computed(() => {
  switch (props.size) {
    case 'sm':
      return 'text-[18px]'
    case 'lg':
      return 'text-[30px]'
    case 'xl':
      return 'text-[42px]'
    default:
      return 'text-[24px]'
  }
})
</script>

<template>
  <div
    :class="[
      sizeClasses,
      'relative inline-flex items-center justify-center border border-[#81BFA0] bg-[#DCECE3] text-[#245842] overflow-hidden shrink-0 shadow-sm'
    ]"
    :aria-label="`Perfil de ${name}`"
    role="img"
  >
    <span :class="['material-symbols-outlined select-none', iconSizeClasses]">
      person
    </span>
  </div>
</template>

