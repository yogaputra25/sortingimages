<template>
  <div
    class="upload-zone"
    :class="{ 'drag-over': isDragOver, 'has-files': files.length > 0 }"
    @drop.prevent="onDrop"
    @dragover.prevent="isDragOver = true"
    @dragleave.prevent="isDragOver = false"
    @click="openFilePicker"
  >
    <input
      ref="fileInput"
      type="file"
      multiple
      accept="image/jpeg,image/png,image/webp"
      hidden
      @change="onFilePicked"
    />
    <input
      ref="folderInput"
      type="file"
      webkitdirectory
      accept="image/jpeg,image/png,image/webp"
      hidden
      @change="onFilePicked"
    />

    <div v-if="!isDragOver" class="upload-prompt">
      <div class="upload-icon">📁</div>
      <p class="upload-text">Drop photos or folder here</p>
      <p class="upload-sub">or click to select files</p>
      <div class="upload-buttons">
        <button type="button" class="btn btn-primary" @click.stop="openFilePicker">Select Files</button>
        <button type="button" class="btn btn-secondary" @click.stop="openFolderPicker">Select Folder</button>
      </div>
    </div>

    <div v-else class="upload-prompt drag-active">
      <div class="upload-icon">📂</div>
      <p class="upload-text">Release to upload</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const emit = defineEmits<{
  (e: 'files-added', files: File[]): void
}>()

const isDragOver = ref(false)
const fileInput = ref<HTMLInputElement>()
const folderInput = ref<HTMLInputElement>()
const files = ref<File[]>([])

async function onDrop(event: DragEvent) {
  isDragOver.value = false
  const items = event.dataTransfer?.items
  if (!items) return

  const allFiles: File[] = []
  for (const item of items) {
    const entry = item.webkitGetAsEntry()
    if (entry) {
      await traverseEntry(entry, allFiles)
    }
  }
  if (allFiles.length > 0) {
    files.value = allFiles
    emit('files-added', allFiles)
  }
}

async function traverseEntry(entry: FileSystemEntry, result: File[]) {
  if (entry.isFile) {
    const file = await new Promise<File>((resolve) => (entry as FileSystemFileEntry).file(resolve))
    if (file.type.startsWith('image/')) {
      result.push(file)
    }
  } else if (entry.isDirectory) {
    const reader = (entry as FileSystemDirectoryEntry).createReader()
    const entries = await new Promise<FileSystemEntry[]>((resolve) => reader.readEntries(resolve))
    for (const child of entries) {
      await traverseEntry(child, result)
    }
  }
}

function openFilePicker() {
  fileInput.value?.click()
}

function openFolderPicker() {
  folderInput.value?.click()
}

function onFilePicked(event: Event) {
  const input = event.target as HTMLInputElement
  if (input.files) {
    const picked = Array.from(input.files).filter(f => f.type.startsWith('image/'))
    if (picked.length > 0) {
      files.value = picked
      emit('files-added', picked)
    }
  }
}
</script>

<style scoped>
.upload-zone {
  border: 2px dashed #ccc;
  border-radius: 12px;
  padding: 60px 20px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
  background: #fafafa;
}
.upload-zone.drag-over {
  border-color: #4a90d9;
  background: #e8f0fe;
}
.upload-icon { font-size: 48px; margin-bottom: 12px; }
.upload-text { font-size: 18px; font-weight: 600; color: #333; }
.upload-sub { font-size: 14px; color: #888; margin-top: 4px; }
.upload-buttons { margin-top: 16px; display: flex; gap: 8px; justify-content: center; }
.btn { padding: 10px 20px; border: none; border-radius: 6px; cursor: pointer; font-size: 14px; }
.btn-primary { background: #4a90d9; color: #fff; }
.btn-secondary { background: #e0e0e0; color: #333; }
</style>
