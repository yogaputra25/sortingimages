let _apiBase = 'http://localhost:8000'

try {
  if (typeof window !== 'undefined') {
    const nuxt = (window as any).__NUXT__
    if (nuxt?.config?.public?.apiBaseUrl) {
      _apiBase = nuxt.config.public.apiBaseUrl
    }
  }
} catch {}

export function getApiBase() {
  return _apiBase
}

export async function uploadFile(file: File, sessionId: string, onProgress?: (pct: number) => void) {
  const url = `${_apiBase}/api/upload/upload`
  const form = new FormData()
  form.append('file', file)
  form.append('session_id', sessionId)
  return new Promise<{ fileId: string; filename: string; size: number; faces_detected: number }>((resolve, reject) => {
    const xhr = new XMLHttpRequest()
    xhr.upload.onprogress = (e) => {
      if (e.total && onProgress) onProgress(Math.round((e.loaded / e.total) * 100))
    }
    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) resolve(JSON.parse(xhr.responseText))
      else reject(new Error(xhr.statusText))
    }
    xhr.onerror = () => reject(new Error('Network error'))
    xhr.open('POST', url)
    xhr.send(form)
  })
}

export async function listPhotos(sessionId: string) {
  const res = await fetch(`${_apiBase}/api/photos?session_id=${encodeURIComponent(sessionId)}`)
  const data = await res.json()
  return data.data || data.photos || []
}

export async function getPhotoStatus(photoId: string) {
  const res = await fetch(`${_apiBase}/api/photos/${photoId}/status`)
  return res.json()
}

export async function waitForPhotoProcessed(photoId: string, timeoutMs = 30000): Promise<boolean> {
  const start = Date.now()
  while (Date.now() - start < timeoutMs) {
    const status = await getPhotoStatus(photoId)
    if (status.processed) return true
    await new Promise(r => setTimeout(r, 1000))
  }
  return false
}

export function getDownloadUrl(fileId: string, sessionId: string, filename = 'photo.jpg') {
  return `${_apiBase}/api/photos/${fileId}/download?session_id=${encodeURIComponent(sessionId)}&filename=${encodeURIComponent(filename)}`
}

export async function deletePhoto(fileId: string, sessionId: string) {
  const res = await fetch(`${_apiBase}/api/photos/${fileId}?session_id=${encodeURIComponent(sessionId)}`, { method: 'DELETE' })
  return res.json()
}

export async function triggerBatchProcess(sessionId: string) {
  await fetch(`${_apiBase}/api/process/batch?session_id=${encodeURIComponent(sessionId)}`, { method: 'POST' })
}

export async function getProcessStatus(fileId: string) {
  const res = await fetch(`${_apiBase}/api/process/status/${fileId}`)
  return res.json()
}

export async function searchByBib(q: string, sessionId: string) {
  const res = await fetch(`${_apiBase}/api/search/bib?q=${encodeURIComponent(q)}&session_id=${encodeURIComponent(sessionId)}`)
  const data = await res.json()
  return data.results || []
}

export async function searchByFace(file: File, sessionId: string) {
  const form = new FormData()
  form.append('file', file)
  const res = await fetch(`${_apiBase}/api/search/face?session_id=${encodeURIComponent(sessionId)}`, {
    method: 'POST',
    body: form,
  })
  const data = await res.json()
  return data.data || data.results || []
}

export async function exportZip(groups: Record<string, string[]>, sessionId: string) {
  const res = await fetch(`${_apiBase}/api/export/zip?session_id=${encodeURIComponent(sessionId)}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ groups }),
  })
  const blob = await res.blob()
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `photos_${sessionId}.zip`
  a.click()
  URL.revokeObjectURL(url)
}
