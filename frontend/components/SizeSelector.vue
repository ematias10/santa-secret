<script setup lang="ts">
// Selector táctil de tallas con opción "Otra" para especificar manualmente
import { ref, watch } from 'vue'

const props = withDefaults(
  defineProps<{
    modelValue: string
    label: string
    options: string[]
    placeholder?: string
  }>(),
  {
    placeholder: 'Escribe tu talla aquí...'
  }
)

const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void
}>()

const isOtherSelected = ref(
  Boolean(props.modelValue && !props.options.includes(props.modelValue))
)

watch(
  () => props.modelValue,
  (val) => {
    if (val && !props.options.includes(val)) {
      isOtherSelected.value = true
    } else if (val && props.options.includes(val)) {
      isOtherSelected.value = false
    }
  }
)

function selectPreset(option: string) {
  isOtherSelected.value = false
  emit('update:modelValue', props.modelValue === option ? '' : option)
}

function selectOther() {
  if (isOtherSelected.value) {
    isOtherSelected.value = false
    emit('update:modelValue', '')
  } else {
    isOtherSelected.value = true
    if (props.options.includes(props.modelValue)) {
      emit('update:modelValue', '')
    }
  }
}

function onCustomInput(event: Event) {
  const target = event.target as HTMLInputElement
  emit('update:modelValue', target.value)
}
</script>

<template>
  <div class="space-y-2">
    <label class="block text-xs font-extrabold text-[#1A241E] uppercase">
      {{ label }}
    </label>
    <div class="flex flex-wrap gap-2">
      <button
        v-for="option in options"
        :key="option"
        type="button"
        class="px-3.5 py-2.5 rounded-xl text-xs sm:text-sm font-extrabold border-2 transition-all cursor-pointer"
        :class="
          !isOtherSelected && modelValue === option
            ? 'bg-[#245842] border-[#183F2F] text-white shadow-md scale-105'
            : 'bg-white border-[#D8C7B0] text-[#1A241E] hover:bg-[#EFE8DC]'
        "
        @click="selectPreset(option)"
      >
        {{ option }}
      </button>
      <button
        type="button"
        class="px-3.5 py-2.5 rounded-xl text-xs sm:text-sm font-extrabold border-2 transition-all cursor-pointer"
        :class="
          isOtherSelected
            ? 'bg-[#245842] border-[#183F2F] text-white shadow-md scale-105'
            : 'bg-[#FCFAF5] border-[#D8C7B0] text-[#844322] hover:bg-[#EFE8DC]'
        "
        @click="selectOther"
      >
        Otra
      </button>
    </div>

    <input
      v-if="isOtherSelected"
      :value="modelValue"
      type="text"
      maxlength="30"
      :placeholder="placeholder"
      class="w-full px-3.5 py-2.5 rounded-xl bg-white border-2 border-[#245842] text-sm font-bold text-[#1A241E] focus:outline-none"
      @input="onCustomInput"
    />
  </div>
</template>
