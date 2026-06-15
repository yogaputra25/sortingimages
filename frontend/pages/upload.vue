<template>
  <div class="upload-page">
    <UploadZone @files-added="onFilesAdded" />
    <div v-if="uploadQueue.length > 0" class="upload-progress">
      <h3>Uploading... ({{ completedCount }}/{{ uploadQueue.length }})</h3>
      <div class="progress-list">
        <div v-for="item in uploadQueue" :key="item.file.name" class="progress-item">
          <span class="file-name">{{ item.file.name }}</span>
          <div class="progress-bar">
            <div class="progress-fill" :style="{ width: item.progress + '%' }"></div>
          </div>
          <span class="file-status">{{ item.status }}</span>
        </div>
      </div>
    </div>
    <div v-if="photos.length > 0" class="upload-gallery">
      <GalleryGrid :photos="photos" @preview="openPreview" />
    </div>
    <PreviewModal
      :visible="previewVisible"
      :image-url="previewUrl"
      :photo="previewPhoto"
      @close="previewVisible = false"
    />
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import UploadZone from '~/components/UploadZone.vue'
import GalleryGrid from '~/components/GalleryGrid.vue'
import PreviewModal from '~/components/PreviewModal.vue'
import { uploadFile as apiUploadFile, getDownloadUrl, getApiBase } from '~/composables/useApi'

const apiBase = getApiBase()
const sessionId = `session_${Date.now()}`
localStorage.setItem('currentSessionId', sessionId)
const uploadQueue = ref<{ file: File; progress: number; status: string }[]>([])
const photos = ref<any[]>([])
const completedCount = ref(0)
const previewVisible = ref(false)
const previewUrl = ref('')
const previewPhoto = ref<any>(null)

async function onFilesAdded(files: File[]) {
  uploadQueue.value = files.map(f => ({ file: f, progress: 0, status: 'waiting' }))
  completedCount.value = 0
  const concurrency = 5
  for (let i = 0; i < files.length; i += concurrency) {
    const batch = files.slice(i, i + concurrency)
    await Promise.all(batch.map(uploadOneFile))
  }
}

async function uploadOneFile(file: File) {
  const item = uploadQueue.value.find(x => x.file === file)
  if (!item) return
  item.status = 'uploading'
  try {
    const result = await apiUploadFile(file, sessionId, (pct) => { item.progress = pct })
    item.status = 'done'
    item.progress = 100
    photos.value.push({
      fileId: result.fileId,
      filename: result.filename,
      thumbnailUrl: `${apiBase}/api/photos/${result.fileId}/thumbnail?session_id=${sessionId}&filename=${encodeURIComponent(result.filename)}`,
    })
    completedCount.value++
  } catch (e) {
    item.status = 'failed'
  }
}

function openPreview(photo: any) {
  previewPhoto.value = photo
  previewUrl.value = getDownloadUrl(photo.fileId, sessionId, photo.filename)
  previewVisible.value = true
}
</script>

<style scoped>
.upload-page { padding: 24px; height: 100vh; display: flex; flex-direction: column; }
.upload-progress { margin-top: 16px; }
.progress-list { max-height: 200px; overflow-y: auto; }
.progress-item { display: flex; align-items: center; gap: 8px; padding: 4px 0; }
.file-name { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 13px; }
.progress-bar { width: 120px; height: 8px; background: #e0e0e0; border-radius: 4px; overflow: hidden; }
.progress-fill { height: 100%; background: #4a90d9; transition: width 0.3s; }
.file-status { font-size: 12px; color: #666; width: 70px; }
.upload-gallery { flex: 1; margin-top: 16px; overflow: hidden; }
</style>
