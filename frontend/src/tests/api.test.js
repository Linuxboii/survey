import { describe, it, expect, vi, beforeEach } from 'vitest'
import { sendMessage, submitComplete } from '../api'

function makeStreamResponse(chunks) {
  const encoder = new TextEncoder()
  const stream = new ReadableStream({
    start(controller) {
      for (const chunk of chunks) {
        controller.enqueue(encoder.encode(chunk))
      }
      controller.close()
    },
  })
  return new Response(stream, {
    headers: { 'Content-Type': 'text/event-stream' },
  })
}

beforeEach(() => {
  vi.restoreAllMocks()
})

describe('sendMessage', () => {
  it('calls onChunk for each content event', async () => {
    const chunks = [
      'data: {"content":"Hello","done":false}\n\n',
      'data: {"content":"","done":true,"conversation_complete":false}\n\n',
    ]
    global.fetch = vi.fn().mockResolvedValue(makeStreamResponse(chunks))

    const onChunk = vi.fn()
    const onDone = vi.fn()
    await sendMessage('sid', [], 'hi', onChunk, onDone)

    expect(onChunk).toHaveBeenCalledWith('Hello')
    expect(onDone).toHaveBeenCalledWith(false)
  })

  it('calls onDone with true when conversation_complete', async () => {
    const chunks = [
      'data: {"content":"Thanks!","done":false}\n\n',
      'data: {"content":"","done":true,"conversation_complete":true}\n\n',
    ]
    global.fetch = vi.fn().mockResolvedValue(makeStreamResponse(chunks))

    const onDone = vi.fn()
    await sendMessage('sid', [], 'done', vi.fn(), onDone)

    expect(onDone).toHaveBeenCalledWith(true)
  })
})

describe('submitComplete', () => {
  it('posts history to /complete and returns status', async () => {
    global.fetch = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ status: 'report_sent' }), {
        headers: { 'Content-Type': 'application/json' },
      })
    )

    const result = await submitComplete('sid', [{ role: 'user', content: 'hi' }])

    expect(fetch).toHaveBeenCalledWith(
      expect.stringContaining('/complete'),
      expect.objectContaining({ method: 'POST' })
    )
    expect(result.status).toBe('report_sent')
  })
})
