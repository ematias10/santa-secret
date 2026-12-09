<script setup lang="ts">
// Badge semántico de completitud de la ficha — Alto Contraste y Relieve
withDefaults(
  defineProps<{
    isComplete: boolean
    compact?: boolean
  }>(),
  {
    compact: false
  }
)
</script>

<template>
  <span
    v-if="isComplete"
    class="inline-flex items-center gap-1.5 rounded-full font-extrabold uppercase tracking-wide bg-[#D2EBDC] text-[#14422E] border-2 border-[#81BFA0] shadow-sm shrink-0 whitespace-nowrap"
    :class="compact ? 'px-2 py-0.5 text-[11px]' : 'px-3 py-1 text-xs'"
  >
    <span class="w-2 h-2 rounded-full bg-[#185339] animate-pulse shrink-0" />
    <template v-if="compact">
      <span class="hidden sm:inline">Lista para regalar</span>
      <span class="sm:hidden">Lista</span>
      🎄
    </template>
    <template v-else>
      Lista para regalar 🎄
    </template>
  </span>
  <span
    v-else
    class="inline-flex items-center gap-1.5 rounded-full font-extrabold uppercase tracking-wide bg-[#FCE6E6] text-[#8C1B1D] border-2 border-[#ECA7A8] shadow-sm shrink-0 whitespace-nowrap"
    :class="compact ? 'px-2 py-0.5 text-[11px]' : 'px-3 py-1 text-xs'"
  >
    <span class="material-symbols-outlined text-[13px] shrink-0 font-bold">priority_high</span>
    <template v-if="compact">
      <span class="hidden sm:inline">Faltan tus tallas</span>
      <span class="sm:hidden">Faltan tallas</span>
      🎁
    </template>
    <template v-else>
      Faltan tus tallas 🎁
    </template>
  </span>
</template>

