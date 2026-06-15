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
    <div v-if="processingCount > 0" class="processing-banner">
      Processing {{ processingCount }} photos... (face detection)
      <div class="processing-bar"><div class="processing-fill" :style="{ width: processingPercent + '%' }"></div></div>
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
import { ref, computed } from 'vue'
import UploadZone from '~/components/UploadZone.vue'
import GalleryGrid from '~/components/GalleryGrid.vue'
import PreviewModal from '~/components/PreviewModal.vue'
import { uploadFile as apiUploadFile, getDownloadUrl, getApiBase, getPhotoStatus } from '~/composables/useApi'

const apiBase = getApiBase()
const sessionId = `session_${Date.now()}`
localStorage.setItem('currentSessionId', sessionId)
const uploadQueue = ref<{ file: File; progress: number; status: string }[]>([])
const photos = ref<any[]>([])
const completedCount = ref(0)
const processingItems = ref<Set<string>>(new Set())
const previewVisible = ref(false)
const previewUrl = ref('')
const previewPhoto = ref<any>(null)

const processingCount = computed(() => processingItems.value.size)
const processingPercent = computed(() => {
  if (photos.value.length === 0) return 100
  return Math.round(((photos.value.length - processingItems.value.size) / photos.value.length) * 100)
})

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
    const fileId = result.fileId
    processingItems.value.add(fileId)
    photos.value.push({
      fileId,
      filename: result.filename,
      thumbnailUrl: `${apiBase}/api/photos/${fileId}/thumbnail?session_id=${sessionId}`,
      status: 'processing',
    })
    completedCount.value++
    pollProcessing(fileId)
  } catch (e) {
    item.status = 'failed'
  }
}

async function pollProcessing(fileId: string) {
  try {
    const status = await getPhotoStatus(fileId)
    if (status.processed) {
      processingItems.value.delete(fileId)
      const photo = photos.value.find(p => p.fileId === fileId)
      if (photo) photo.status = 'done'
      return
    }
  } catch {}
  setTimeout(() => pollProcessing(fileId), 2000)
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
.processing-banner { margin-top: 8px; padding: 8px 16px; background: #f0f6ff; border: 1px solid #d0e0f0; border-radius: 6px; font-size: 14px; text-align: center; }
.processing-bar { width: 200px; height: 8px; background: #e0e0e0; border-radius: 4px; overflow: hidden; margin: 8px auto; }
.processing-fill { height: 100%; background: #4a90d9; transition: width 0.3s; }
</style>
