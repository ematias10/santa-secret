<script setup lang="ts">
// Componente atómico para renderizar avatares ilustrados tipo DiceBear / Cozy Pastel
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
      return 'w-8 h-8 text-xs'
    case 'lg':
      return 'w-14 h-14 text-lg'
    case 'xl':
      return 'w-20 h-20 text-2xl'
    default:
      return 'w-11 h-11 text-sm'
  }
})

const avatarUrl = computed(() => {
  const safeSeed = encodeURIComponent(props.seed || props.name || 'santa')
  return `https://api.dicebear.com/9.x/adventurer/svg?seed=${safeSeed}&backgroundColor=d8efe3,ffe4e6,fef3c7,f4efe6`
})
</script>

<template>
  <div
    :class="[
      sizeClasses,
      'relative inline-flex items-center justify-center rounded-2xl border border-snow-border bg-snow-oat overflow-hidden shrink-0 shadow-sm'
    ]"
  >
    <img
      :src="avatarUrl"
      :alt="`Avatar de ${name}`"
      class="w-full h-full object-cover"
      loading="lazy"
    />
  </div>
</template>

