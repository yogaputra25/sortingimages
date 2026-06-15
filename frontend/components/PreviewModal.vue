<template>
  <Teleport to="body">
    <div v-if="visible" class="modal-overlay" @click.self="$emit('close')">
      <div class="modal-content">
        <button class="modal-close" @click="$emit('close')">✕</button>
        <img :src="imageUrl" class="preview-image" :alt="photo?.filename" />
        <div class="modal-info">
          <p><strong>{{ photo?.filename }}</strong></p>
          <p v-if="photo?.bibNumber">Bib: {{ photo.bibNumber }}</p>
          <p v-if="photo?.groupName">Group: {{ photo.groupName }}</p>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
defineProps<{
  visible: boolean
  imageUrl: string
  photo?: any
}>()

defineEmits<{
  (e: 'close'): void
}>()
</script>

<style scoped>
.modal-overlay {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.85);
  display: flex; align-items: center; justify-content: center;
  z-index: 1000;
}
.modal-content {
  position: relative;
  max-width: 90vw;
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.preview-image {
  max-width: 100%;
  max-height: 80vh;
  object-fit: contain;
  border-radius: 8px;
}
.modal-close {
  position: absolute;
  top: -32px;
  right: 0;
  background: none;
  border: none;
  color: #fff;
  font-size: 24px;
  cursor: pointer;
}
.modal-info {
  color: #fff;
  text-align: center;
  margin-top: 8px;
}
</style>
