<template>
  <div class="gallery-grid" ref="container" @scroll="onScroll">
    <div class="gallery-inner" :style="{ height: totalHeight + 'px' }">
      <div
        v-for="item in visibleItems"
        :key="item.fileId"
        class="gallery-item"
        :style="{
          position: 'absolute',
          top: item.top + 'px',
          width: itemSize + 'px',
          height: itemSize + 'px',
        }"
        @click="$emit('preview', item)"
      >
        <img
          :src="item.thumbnailUrl"
          :alt="item.filename"
          loading="lazy"
          class="gallery-thumb"
        />
        <div class="gallery-info" v-if="item.bibNumber">
          <span class="bib-badge">{{ item.bibNumber }}</span>
        </div>
        <div class="gallery-group" v-if="item.groupName">
          {{ item.groupName }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'

interface PhotoItem {
  fileId: string
  filename: string
  thumbnailUrl: string
  bibNumber?: string
  groupName?: string
}

const props = defineProps<{
  photos: PhotoItem[]
}>()

defineEmits<{
  (e: 'preview', item: PhotoItem): void
}>()

const itemSize = 220
const gap = 8
const container = ref<HTMLElement>()
const scrollTop = ref(0)
const containerHeight = ref(800)

const cols = computed(() => Math.max(1, Math.floor((containerWidth.value) / (itemSize + gap))))
const containerWidth = ref(1200)

const rows = computed(() => Math.ceil(props.photos.length / cols.value))
const totalHeight = computed(() => rows.value * (itemSize + gap))

const visibleItems = computed(() => {
  const startRow = Math.floor(scrollTop.value / (itemSize + gap))
  const endRow = Math.ceil((scrollTop.value + containerHeight.value) / (itemSize + gap))
  const buffer = 2
  const firstRow = Math.max(0, startRow - buffer)
  const lastRow = Math.min(rows.value, endRow + buffer)
  const result: (PhotoItem & { top: number })[] = []
  for (let r = firstRow; r < lastRow; r++) {
    for (let c = 0; c < cols.value; c++) {
      const idx = r * cols.value + c
      if (idx >= props.photos.length) break
      result.push({ ...props.photos[idx], top: r * (itemSize + gap) })
    }
  }
  return result
})

function onScroll() {
  if (container.value) {
    scrollTop.value = container.value.scrollTop
  }
}

let resizeObserver: ResizeObserver
onMounted(() => {
  if (container.value) {
    containerHeight.value = container.value.clientHeight
    containerWidth.value = container.value.clientWidth
    resizeObserver = new ResizeObserver(() => {
      if (container.value) {
        containerHeight.value = container.value.clientHeight
        containerWidth.value = container.value.clientWidth
      }
    })
    resizeObserver.observe(container.value)
  }
})
onUnmounted(() => resizeObserver?.disconnect())
</script>

<style scoped>
.gallery-grid {
  height: 100%;
  overflow-y: auto;
  position: relative;
}
.gallery-inner { position: relative; }
.gallery-item {
  padding: 4px;
  cursor: pointer;
}
.gallery-thumb {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 6px;
}
.gallery-info {
  position: absolute;
  bottom: 8px;
  left: 8px;
}
.bib-badge {
  background: rgba(0,0,0,0.7);
  color: #fff;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: bold;
}
.gallery-group {
  position: absolute;
  top: 8px;
  left: 8px;
  background: rgba(74,144,217,0.8);
  color: #fff;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
}
</style>
