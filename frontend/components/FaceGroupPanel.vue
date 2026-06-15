<template>
  <div class="face-group-panel">
    <h3>Groups</h3>
    <div class="group-list">
      <div
        v-for="group in groups"
        :key="group.groupId"
        class="group-item"
        :class="{ active: selectedGroupId === group.groupId }"
        @click="$emit('select', group)"
      >
        <div class="group-header">
          <input
            class="group-name-input"
            :value="group.name"
            @input="e => renameGroup(group.groupId, (e.target as HTMLInputElement).value)"
            @click.stop
          />
          <span class="group-count">{{ group.photoIds.length }}</span>
        </div>
        <div class="group-thumbs">
          <img
            v-for="pid in group.photoIds.slice(0, 5)"
            :key="pid"
            :src="getThumbUrl(pid)"
            class="group-thumb"
          />
        </div>
      </div>
    </div>

    <div v-if="selectedGroupId && groups.length >= 2" class="merge-controls">
      <button class="btn btn-sm" @click="startMerge">Merge with...</button>
      <select v-if="merging" v-model="mergeTarget" class="merge-select">
        <option v-for="g in otherGroups" :key="g.groupId" :value="g.groupId">{{ g.name }}</option>
      </select>
      <button v-if="merging" class="btn btn-sm btn-primary" @click="doMerge">Merge</button>
    </div>

    <button class="btn btn-sm" @click="splitGroup">Split Selected</button>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { getApiBase } from '~/composables/useApi'

interface Group {
  groupId: string
  name: string
  type: string
  photoIds: string[]
}

const props = defineProps<{
  groups: Group[]
  selectedGroupId?: string
  sessionId?: string
}>()

const emit = defineEmits<{
  (e: 'select', group: Group): void
  (e: 'rename', groupId: string, name: string): void
  (e: 'merge', fromId: string, toId: string): void
  (e: 'split', groupId: string): void
}>()

const merging = ref(false)
const mergeTarget = ref('')

const otherGroups = computed(() => props.groups.filter(g => g.groupId !== props.selectedGroupId))

function renameGroup(groupId: string, name: string) {
  emit('rename', groupId, name)
}

function startMerge() {
  merging.value = true
}

function doMerge() {
  if (props.selectedGroupId && mergeTarget.value) {
    emit('merge', props.selectedGroupId, mergeTarget.value)
    merging.value = false
  }
}

function splitGroup() {
  if (props.selectedGroupId) {
    emit('split', props.selectedGroupId)
  }
}

function getThumbUrl(pid: string) {
  const sid = props.sessionId || 'default'
  return `${getApiBase()}/api/photos/${pid}/thumbnail?session_id=${sid}`
}
</script>

<style scoped>
.face-group-panel { padding: 12px; height: 100%; overflow-y: auto; }
h3 { margin: 0 0 12px; font-size: 16px; }
.group-item { padding: 8px; border: 1px solid #eee; border-radius: 6px; margin-bottom: 6px; cursor: pointer; }
.group-item.active { border-color: #4a90d9; background: #f0f6ff; }
.group-header { display: flex; align-items: center; gap: 8px; margin-bottom: 4px; }
.group-name-input { border: none; background: transparent; font-weight: 600; font-size: 14px; flex: 1; }
.group-name-input:focus { outline: 1px solid #4a90d9; border-radius: 2px; }
.group-count { background: #e0e0e0; padding: 1px 8px; border-radius: 10px; font-size: 12px; }
.group-thumbs { display: flex; gap: 2px; }
.group-thumb { width: 32px; height: 32px; object-fit: cover; border-radius: 3px; }
.merge-controls { margin-top: 8px; display: flex; gap: 4px; align-items: center; }
.merge-select { flex: 1; padding: 4px; border: 1px solid #ccc; border-radius: 4px; }
.btn { padding: 6px 12px; border: 1px solid #ccc; background: #fff; border-radius: 4px; cursor: pointer; font-size: 13px; }
.btn-sm { font-size: 12px; padding: 4px 10px; }
.btn-primary { background: #4a90d9; color: #fff; border-color: #4a90d9; }
</style>
