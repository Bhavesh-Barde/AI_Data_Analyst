const BASE = 'http://localhost:8000/api'
 
export async function uploadFile(file) {
  const form = new FormData()
  form.append('file', file)
  const res = await fetch(`${BASE}/upload`, { method: 'POST', body: form })
  if (!res.ok) throw new Error((await res.json()).detail || 'Upload failed')
  return res.json()
}
 
export async function analyzeFile(file, question = '') {
  const form = new FormData()
  form.append('file', file)
  if (question) form.append('question', question)
  const res = await fetch(`${BASE}/analyze`, { method: 'POST', body: form })
  if (!res.ok) throw new Error((await res.json()).detail || 'Analysis failed')
  return res.json()
}
 
export function downloadCleanUrl() {
  return `${BASE}/download-clean`
}
 