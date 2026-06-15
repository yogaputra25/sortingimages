<template>
  <div class="watermark-settings">
    <h4>Watermark Settings</h4>
    <label>
      <input type="checkbox" v-model="localEnabled" @change="update" />
      Enable Watermark
    </label>
    <label>
      Text:
      <input v-model="localText" @input="update" />
    </label>
    <label>
      Position:
      <select v-model="localPosition" @change="update">
        <option value="center">Center</option>
        <option value="bottom-right">Bottom Right</option>
        <option value="top-left">Top Left</option>
      </select>
    </label>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'

const props = defineProps<{
  enabled: boolean
  text: string
  position: string
}>()

const emit = defineEmits<{
  (e: 'update', settings: { enabled: boolean; text: string; position: string }): void
}>()

const localEnabled = ref(props.enabled)
const localText = ref(props.text)
const localPosition = ref(props.position)

watch(() => props.enabled, v => localEnabled.value = v)
watch(() => props.text, v => localText.value = v)
watch(() => props.position, v => localPosition.value = v)

function update() {
  emit('update', { enabled: localEnabled.value, text: localText.value, position: localPosition.value })
}
</script>

<style scoped>
.watermark-settings { padding: 12px; border: 1px solid #eee; border-radius: 8px; }
.watermark-settings h4 { margin: 0 0 8px; }
.watermark-settings label { display: flex; align-items: center; gap: 8px; margin: 4px 0; font-size: 13px; }
.watermark-settings input[type="text"] { flex: 1; padding: 4px 8px; border: 1px solid #ddd; border-radius: 4px; }
.watermark-settings select { padding: 4px; border: 1px solid #ddd; border-radius: 4px; }
</style>
