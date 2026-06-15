<template>
  <div class="sort-page">
    <div v-if="loading" class="sort-loading">Loading photos...</div>
    <div v-else-if="processingImages" class="sort-loading">
      Processing {{ pendingCount }} photos... (face detection)
      <div class="processing-bar"><div class="processing-fill" :style="{ width: processingPercent + '%' }"></div></div>
    </div>
    <template v-else>
      <div class="sort-sidebar">
        <FaceGroupPanel
          :groups="groups"
          :selected-group-id="selectedGroupId"
          :session-id="sessionId"
          @select="selectGroup"
          @rename="renameGroup"
          @merge="mergeGroups"
          @split="splitGroup"
        />
      </div>
      <div class="sort-body">
        <div class="sort-toolbar">
          <button class="btn" :disabled="batchProcessing" @click="triggerProcessing">
            {{ batchProcessing ? 'Processing...' : 'OCR & Color' }}
          </button>
          <span v-if="batchProcessing" class="process-status">{{ processStatus }}</span>
          <span class="photo-count">{{ filteredPhotos.length }} photos</span>
        </div>
        <div class="sort-main">
          <div v-if="filteredPhotos.length === 0" class="sort-empty">
            No photos found. Upload some photos first.
          </div>
          <GalleryGrid v-else :photos="filteredPhotos" @preview="openPreview" />
        </div>
      </div>
    </template>
    <PreviewModal :visible="previewVisible" :image-url="previewUrl" :photo="previewPhoto" @close="previewVisible = false" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import FaceGroupPanel from '~/components/FaceGroupPanel.vue'
import GalleryGrid from '~/components/GalleryGrid.vue'
import PreviewModal from '~/components/PreviewModal.vue'
import {
  listPhotos,
  getDownloadUrl,
  getApiBase,
  getPhotoStatus,
  triggerBatchProcess,
  getProcessStatus,
} from '~/composables/useApi'

interface Group { groupId: string; name: string; type: string; photoIds: string[] }
interface Photo { fileId: string; filename: string; thumbnailUrl: string; bibNumber?: string; groupName?: string; faces_count?: number; processed?: boolean }

const groups = ref<Group[]>([])
const allPhotos = ref<Photo[]>([])
const selectedGroupId = ref<string>()
const previewVisible = ref(false)
const previewUrl = ref('')
const previewPhoto = ref<any>(null)
const loading = ref(true)
const processingImages = ref(false)
const pendingCount = ref(0)
const processedCount = ref(0)

const apiBase = getApiBase()
const sessionId = localStorage.getItem('currentSessionId') || 'default'
const batchProcessing = ref(false)
const processStatus = ref('')

const processingPercent = computed(() => {
  if (pendingCount.value === 0) return 100
  return Math.round((processedCount.value / pendingCount.value) * 100)
})

const filteredPhotos = computed(() => {
  if (!selectedGroupId.value) return allPhotos.value
  const group = groups.value.find(g => g.groupId === selectedGroupId.value)
  if (!group) return allPhotos.value
  return allPhotos.value.filter(p => group.photoIds.includes(p.fileId))
})

async function waitForFaces() {
  const unprocessed = allPhotos.value.filter(p => !p.processed)
  if (unprocessed.length === 0) return

  processingImages.value = true
  pendingCount.value = unprocessed.length
  processedCount.value = 0

  for (const photo of unprocessed) {
    const done = await pollStatus(photo.fileId)
    if (done) processedCount.value++
  }

  processingImages.value = false
  await loadGroups()
}

async function pollStatus(fileId: string, timeoutMs = 60000): Promise<boolean> {
  const start = Date.now()
  while (Date.now() - start < timeoutMs) {
    try {
      const status = await getPhotoStatus(fileId)
      if (status.processed) return true
    } catch {}
    await new Promise(r => setTimeout(r, 1500))
  }
  return false
}

async function loadGroups() {
  try {
    const res = await fetch(`${apiBase}/api/photos/groups?session_id=${sessionId}`)
    if (res.ok) {
      const data = await res.json()
      groups.value = data.groups || []
    }
  } catch {}
}

async function triggerProcessing() {
  batchProcessing.value = true
  processStatus.value = 'Starting...'
  try {
    await triggerBatchProcess(sessionId)
    processStatus.value = 'Processing...'
    const startTime = Date.now()
    const poll = setInterval(async () => {
      if (!batchProcessing.value) { clearInterval(poll); return }
      if (Date.now() - startTime > 120000) {
        clearInterval(poll)
        batchProcessing.value = false
        processStatus.value = 'Timeout'
        return
      }
      const done = await checkAllProcessed()
      if (done) {
        clearInterval(poll)
        batchProcessing.value = false
        processStatus.value = 'Done'
        window.location.reload()
      }
    }, 2000)
  } catch (e) {
    batchProcessing.value = false
    processStatus.value = 'Failed'
    console.error('Batch process failed', e)
  }
}

async function checkAllProcessed(): Promise<boolean> {
  for (const p of allPhotos.value) {
    try {
      const status = await getProcessStatus(p.fileId)
      if (status.status === 'error') return true
      if (status.status !== 'done') return false
    } catch {
      return false
    }
  }
  return true
}

onMounted(async () => {
  try {
    const photos = await listPhotos(sessionId)
    allPhotos.value = photos.map((p: any) => ({
      fileId: p.photo_id,
      filename: p.file_name,
      faces_count: p.faces_count || 0,
      processed: p.processed || p.faces_count > 0,
      thumbnailUrl: `${apiBase}/api/photos/${p.photo_id}/thumbnail?session_id=${sessionId}`,
    }))

    await waitForFaces()
    await loadGroups()
  } catch (e) {
    console.error('Failed to load photos', e)
  } finally {
    loading.value = false
  }
})

function selectGroup(group: Group) {
  selectedGroupId.value = group.groupId
}

function renameGroup(groupId: string, name: string) {
  const g = groups.value.find(x => x.groupId === groupId)
  if (g) g.name = name
}

function mergeGroups(fromId: string, toId: string) {
  const from = groups.value.find(g => g.groupId === fromId)
  const to = groups.value.find(g => g.groupId === toId)
  if (from && to) {
    to.photoIds.push(...from.photoIds)
    groups.value = groups.value.filter(g => g.groupId !== fromId)
  }
}

function splitGroup(groupId: string) {
  const g = groups.value.find(x => x.groupId === groupId)
  if (g && g.photoIds.length > 1) {
    const half = Math.ceil(g.photoIds.length / 2)
    const splitIds = g.photoIds.splice(0, half)
    groups.value.push({ groupId: `split_${Date.now()}`, name: 'Split', type: 'face', photoIds: splitIds })
  }
}

function openPreview(photo: any) {
  previewPhoto.value = photo
  previewUrl.value = getDownloadUrl(photo.fileId, sessionId, photo.filename)
  previewVisible.value = true
}
</script>

<style scoped>
.sort-page { display: flex; height: 100vh; }
.sort-loading { margin: auto; font-size: 18px; color: #888; text-align: center; }
.sort-body { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.sort-empty { margin: auto; text-align: center; font-size: 16px; color: #888; padding: 40px; }
.sort-sidebar { width: 300px; border-right: 1px solid #eee; overflow-y: auto; }
.sort-main { flex: 1; overflow: hidden; display: flex; }
.sort-toolbar { padding: 8px 16px; border-bottom: 1px solid #eee; display: flex; align-items: center; gap: 8px; }
.process-status { font-size: 12px; color: #888; }
.photo-count { margin-left: auto; font-size: 13px; color: #888; }
.btn { padding: 6px 12px; border: 1px solid #ccc; background: #fff; border-radius: 4px; cursor: pointer; font-size: 13px; }
.btn:disabled { opacity: 0.5; cursor: not-allowed; }
.processing-bar { width: 200px; height: 8px; background: #e0e0e0; border-radius: 4px; overflow: hidden; margin: 12px auto; }
.processing-fill { height: 100%; background: #4a90d9; transition: width 0.3s; }
</style>
