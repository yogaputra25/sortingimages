<template>
  <div class="nav-container">
    <nav class="nav-bar">
      <div class="nav-links">
        <NuxtLink to="/upload" class="nav-link" :class="{ active: $route.path === '/upload' }">
          <span class="step">1</span> Upload
        </NuxtLink>
        <span class="nav-arrow">→</span>
        <NuxtLink to="/sort" class="nav-link" :class="{ active: $route.path === '/sort' }">
          <span class="step">2</span> Sort
        </NuxtLink>
        <span class="nav-arrow">→</span>
        <NuxtLink to="/export" class="nav-link" :class="{ active: $route.path === '/export' }">
          <span class="step">3</span> Export
        </NuxtLink>
      </div>
      <div class="nav-search">
        <SearchBar @select="onSearchSelect" />
      </div>
    </nav>
    <main class="nav-content">
      <NuxtPage />
    </main>
  </div>
</template>

<script setup lang="ts">
import SearchBar from '~/components/SearchBar.vue'

function onSearchSelect(item: any) {
  navigateTo(`/sort?highlight=${item.fileId}`)
}
</script>

<style scoped>
.nav-container { display: flex; flex-direction: column; height: 100vh; }
.nav-bar {
  display: flex;
  align-items: center;
  padding: 8px 16px;
  background: #fff;
  border-bottom: 1px solid #e0e0e0;
  gap: 16px;
  z-index: 100;
}
.nav-links { display: flex; align-items: center; gap: 8px; }
.nav-link {
  display: flex; align-items: center; gap: 4px;
  padding: 6px 12px;
  border-radius: 6px;
  text-decoration: none;
  color: #555;
  font-size: 14px;
  font-weight: 500;
}
.nav-link.active {
  background: #4a90d9;
  color: #fff;
}
.step {
  display: inline-flex; align-items: center; justify-content: center;
  width: 20px; height: 20px;
  border-radius: 50%;
  background: currentColor;
  color: #fff;
  font-size: 11px;
  font-weight: bold;
}
.nav-link.active .step { background: #fff; color: #4a90d9; }
.nav-arrow { color: #ccc; font-size: 16px; }
.nav-search { flex: 1; max-width: 400px; margin-left: auto; }
.nav-content { flex: 1; overflow: hidden; }
</style>
