<template>
  <div v-if="items.length" class="fill-answers">
    <div v-for="item in items" :key="item.id" class="fill-row">
      <span class="fill-label">{{ item.label }}</span>
      <el-input v-model="item.answer" placeholder="标准答案" @input="emitChange" />
    </div>
  </div>
  <el-empty v-else description="请在题干中点击「插入填空」" :image-size="48" />
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  blanks: { type: Array, default: () => [] },
  answers: { type: Array, default: () => [] },
})

const emit = defineEmits(['update:answers'])

const items = ref([])

function syncFromProps() {
  const prev = Object.fromEntries(items.value.map((x) => [x.id, x.answer]))
  items.value = props.blanks.map((b) => ({
    id: b.id,
    label: b.label || `填空${b.index}`,
    answer: prev[b.id] ?? props.answers.find((a) => a.id === b.id)?.answer ?? '',
  }))
}

function emitChange() {
  emit(
    'update:answers',
    items.value.map((x) => ({ id: x.id, index: items.value.indexOf(x) + 1, answer: x.answer }))
  )
}

watch(() => props.blanks, syncFromProps, { deep: true, immediate: true })
watch(() => props.answers, syncFromProps, { deep: true })
</script>

<style scoped>
.fill-answers {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.fill-row {
  display: flex;
  align-items: center;
  gap: 12px;
}
.fill-label {
  flex-shrink: 0;
  width: 64px;
  font-weight: 600;
  color: #0d9488;
}
</style>
