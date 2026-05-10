const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function sendMessage(sessionId, history, message, onChunk, onDone) {
  const response = await fetch(`${API_URL}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId, history, message }),
  })

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop()

    for (const line of lines) {
      if (!line.startsWith('data: ')) continue
      const data = JSON.parse(line.slice(6))
      if (data.done) {
        onDone(data.conversation_complete)
      } else if (data.content) {
        onChunk(data.content)
      }
    }
  }
}

export async function submitComplete(sessionId, history, name, phone) {
  const response = await fetch(`${API_URL}/complete`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId, history, name, phone }),
  })
  return response.json()
}
