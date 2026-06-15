<template>
  <div class="export-page">
    <h2>Export Photos</h2>
    <div class="export-preview">
      <h4>Preview Export Structure</h4>
      <div class="tree">
        <div v-for="(ids, name) in groupConfig" :key="name" class="tree-item">
          <span class="folder-icon">📁</span>
          <span class="folder-name"><input v-model="editableNames[name]" /></span>
          <span class="folder-count">{{ ids.length }} photos</span>
        </div>
      </div>
    </div>

    <div class="export-actions">
      <button class="btn btn-primary" @click="doZipExport">Download ZIP</button>
      <button class="btn btn-secondary" @click="doFsExport">Export to Folder</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, computed } from 'vue'
import { exportZip, getDownloadUrl, getApiBase } from '~/composables/useApi'

const props = defineProps<{
  groups: { groupId: string; name: string; photoIds: string[] }[]
}>()

const apiBase = getApiBase()
const sessionId = localStorage.getItem('currentSessionId') || 'default'

const editableNames = reactive<Record<string, string>>({})

const groupConfig = computed(() => {
  const config: Record<string, string[]> = {}
  for (const g of props.groups) {
    const name = editableNames[g.groupId] || g.name
    config[name] = g.photoIds
  }
  if (Object.keys(config).length === 0) {
    config['unknown'] = []
  }
  return config
})

async function doZipExport() {
  await exportZip(groupConfig.value, sessionId)
}

async function doFsExport() {
  const dir = await (window as any).showDirectoryPicker()
  for (const [name, ids] of Object.entries(groupConfig.value)) {
    const dirHandle = await dir.getDirectoryHandle(name, { create: true })
    for (const fileId of ids) {
      try {
        const url = getDownloadUrl(fileId, sessionId)
        const res = await fetch(url)
        const blob = await res.blob()
        const fileHandle = await dirHandle.getFileHandle(`${fileId}.jpg`, { create: true })
        const writable = await fileHandle.createWritable()
        await writable.write(blob)
        await writable.close()
      } catch (e) {
        console.error('Failed to write', fileId, e)
      }
    }
  }
}
</script>

<style scoped>
.export-page { padding: 24px; max-width: 800px; margin: 0 auto; }
.export-preview { background: #fafafa; border: 1px solid #eee; border-radius: 8px; padding: 16px; margin: 16px 0; }
.tree-item { display: flex; align-items: center; gap: 8px; padding: 6px 0; }
.folder-icon { font-size: 18px; }
.folder-name input { border: 1px solid #ddd; border-radius: 4px; padding: 4px 8px; font-size: 14px; }
.folder-count { color: #888; font-size: 13px; }
.export-actions { display: flex; gap: 12px; }
.btn { padding: 12px 24px; border: none; border-radius: 6px; cursor: pointer; font-size: 15px; }
.btn-primary { background: #4a90d9; color: #fff; }
.btn-secondary { background: #e0e0e0; color: #333; }
</style>
