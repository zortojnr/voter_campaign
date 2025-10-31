const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function getSummary() {
  const res = await fetch(`${API_URL}/signals/summary`)
  if (!res.ok) throw new Error('Failed to load summary')
  return res.json()
}

export async function getMessages(limit = 50) {
  const res = await fetch(`${API_URL}/messages/history?limit=${limit}`)
  if (!res.ok) throw new Error('Failed to load messages')
  return res.json()
}

export async function sendMessage(payload) {
  const res = await fetch(`${API_URL}/send`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })
  if (!res.ok) throw new Error('Failed to send message')
  return res.json()
}