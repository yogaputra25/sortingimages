<template>
  <div v-if="enabled" class="watermark-overlay">{{ text }}</div>
</template>

<script setup lang="ts">
defineProps<{
  enabled: boolean
  text: string
}>()
</script>

<style scoped>
.watermark-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: rgba(255,255,255,0.5);
  font-size: 24px;
  font-weight: bold;
  pointer-events: none;
  text-shadow: 0 1px 3px rgba(0,0,0,0.5);
  transform: rotate(-30deg);
}
</style>
