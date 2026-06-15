<template>
  <div class="search-bar">
    <div class="search-tabs">
      <button :class="{ active: mode === 'bib' }" @click="mode = 'bib'">By Bib Number</button>
      <button :class="{ active: mode === 'face' }" @click="mode = 'face'">By Face Sample</button>
    </div>

    <div v-if="mode === 'bib'" class="bib-search">
      <input
        v-model="query"
        type="text"
        placeholder="Search bib number..."
        @input="onBibInput"
        @keydown.enter="onBibSearch"
      />
      <div v-if="suggestions.length > 0" class="suggestions">
        <div
          v-for="s in suggestions"
          :key="s.fileId"
          class="suggestion-item"
          @click="selectSuggestion(s)"
        >
          <img :src="s.thumbnailUrl" class="suggestion-thumb" />
          <span>Bib {{ s.bibNumber }} ({{ s.groupName || 'ungrouped' }})</span>
        </div>
      </div>
    </div>

    <div v-else class="face-search">
      <div
        class="face-dropzone"
        @drop.prevent="onFaceDrop"
        @dragover.prevent
        @click="faceInput?.click()"
      >
        <input ref="faceInput" type="file" accept="image/*" hidden @change="onFaceFile" />
        <span v-if="!searching">Drop a face photo or click to search</span>
        <span v-else>Searching...</span>
      </div>
    </div>

    <div v-if="results.length > 0" class="search-results">
      <h4>Results ({{ results.length }})</h4>
      <div class="results-grid">
        <div v-for="r in results" :key="r.fileId" class="result-item" @click="$emit('select', r)">
          <img :src="r.thumbnailUrl" class="result-thumb" />
          <div class="result-info">
            <span v-if="r.bibNumber" class="result-bib">{{ r.bibNumber }}</span>
            <span v-if="r.similarity" class="result-sim">{{ (r.similarity * 100).toFixed(0) }}%</span>
          </div>
          <span v-if="r.groupName" class="result-group">{{ r.groupName }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { searchByBib, searchByFace, getDownloadUrl } from '~/composables/useApi'

defineEmits<{ (e: 'select', item: any): void }>()

const mode = ref<'bib' | 'face'>('bib')
const query = ref('')
const suggestions = ref<any[]>([])
const results = ref<any[]>([])
const searching = ref(false)
const faceInput = ref<HTMLInputElement>()

let debounceTimer: ReturnType<typeof setTimeout> | null = null

function onBibInput() {
  if (debounceTimer) clearTimeout(debounceTimer)
  if (query.value.length < 1) { suggestions.value = []; return }
  debounceTimer = setTimeout(() => {
    searchByBib(query.value, 'default').then(r => { suggestions.value = r.slice(0, 10) })
  }, 300)
}

async function onBibSearch() {
  results.value = await searchByBib(query.value, 'default')
  suggestions.value = []
}

function selectSuggestion(s: any) {
  results.value = [s]
  suggestions.value = []
}

async function onFaceDrop(e: DragEvent) {
  const file = e.dataTransfer?.files[0]
  if (file) await doFaceSearch(file)
}

async function onFaceFile(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (file) await doFaceSearch(file)
}

async function doFaceSearch(file: File) {
  searching.value = true
  results.value = await searchByFace(file, 'default')
  searching.value = false
}
</script>

<style scoped>
.search-bar { padding: 12px; border-bottom: 1px solid #eee; }
.search-tabs { display: flex; gap: 4px; margin-bottom: 8px; }
.search-tabs button { padding: 6px 14px; border: 1px solid #ddd; background: #fff; border-radius: 4px; cursor: pointer; font-size: 13px; }
.search-tabs button.active { background: #4a90d9; color: #fff; border-color: #4a90d9; }
.bib-search input { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; }
.suggestions { position: absolute; background: #fff; border: 1px solid #ddd; border-radius: 6px; max-height: 200px; overflow-y: auto; z-index: 100; width: 300px; }
.suggestion-item { display: flex; align-items: center; gap: 8px; padding: 6px; cursor: pointer; }
.suggestion-item:hover { background: #f0f0f0; }
.suggestion-thumb { width: 40px; height: 40px; object-fit: cover; border-radius: 4px; }
.face-dropzone { border: 2px dashed #ccc; border-radius: 8px; padding: 20px; text-align: center; cursor: pointer; color: #888; }
.results-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(120px, 1fr)); gap: 8px; margin-top: 8px; }
.result-item { position: relative; cursor: pointer; }
.result-thumb { width: 100%; aspect-ratio: 1; object-fit: cover; border-radius: 6px; }
.result-info { position: absolute; bottom: 4px; left: 4px; display: flex; gap: 4px; }
.result-bib, .result-sim { background: rgba(0,0,0,0.7); color: #fff; padding: 1px 6px; border-radius: 3px; font-size: 11px; }
.result-group { position: absolute; top: 4px; left: 4px; background: rgba(74,144,217,0.8); color: #fff; padding: 1px 6px; border-radius: 3px; font-size: 10px; }
</style>
