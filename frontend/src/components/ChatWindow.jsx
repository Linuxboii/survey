import { useState, useEffect } from 'react'
import { sendMessage } from '../api'

const TOTAL = 8

function parseMessage(content) {
  const lines = content.split('\n')
  const idx = lines.findLastIndex(l => l.trimStart().startsWith('OPTIONS:'))
  if (idx === -1) return { text: content.trim(), options: [] }
  const raw = lines[idx]
  const options = raw
    .slice(raw.indexOf('OPTIONS:') + 'OPTIONS:'.length)
    .split('|')
    .map(o => o.trim())
    .filter(Boolean)
  return { text: lines.slice(0, idx).join('\n').trim(), options }
}

export default function ChatWindow({ sessionId, onConversationComplete }) {
  const [messages, setMessages]         = useState([])
  const [isTyping, setIsTyping]         = useState(false)
  const [isSending, setIsSending]       = useState(false)
  const [selected, setSelected]         = useState(new Set())
  const [showOther, setShowOther]       = useState(false)
  const [otherText, setOtherText]       = useState('')
  const [questionKey, setQuestionKey]   = useState(0)

  useEffect(() => { triggerTurn([], '__START__') }, [])

  async function triggerTurn(history, userMsg) {
    setIsTyping(true)
    setSelected(new Set())
    setShowOther(false)
    setOtherText('')
    let content = ''
    let first = true

    await sendMessage(
      sessionId, history, userMsg,
      (chunk) => {
        content += chunk
        if (first) { first = false; setIsTyping(false) }
        setMessages(prev => {
          const last = prev[prev.length - 1]
          if (last?.role === 'assistant' && last.streaming)
            return [...prev.slice(0, -1), { role: 'assistant', content, streaming: true }]
          return [...prev, { role: 'assistant', content, streaming: true }]
        })
      },
      (complete) => {
        setIsTyping(false)
        setQuestionKey(k => k + 1)
        setMessages(prev => {
          const last = prev[prev.length - 1]
          if (last?.streaming)
            return [...prev.slice(0, -1), { role: 'assistant', content: last.content }]
          return prev
        })
        if (complete) {
          const entry = userMsg !== '__START__' ? [{ role: 'user', content: userMsg }] : []
          onConversationComplete([...history, ...entry, { role: 'assistant', content }])
        }
      }
    )
  }

  async function submit(text) {
    const history = messages
      .filter(m => !m.streaming)
      .map(({ streaming: _, ...m }) => ({
        role: m.role,
        content: parseMessage(m.content).text || m.content,
      }))
    setMessages(prev => [...prev, { role: 'user', content: text }])
    setIsSending(true)
    await triggerTurn(history, text)
    setIsSending(false)
  }

  function toggleChip(opt) {
    if (isSending) return
    if (opt === 'Other') { setShowOther(p => !p); return }
    setSelected(prev => {
      const next = new Set(prev)
      next.has(opt) ? next.delete(opt) : next.add(opt)
      return next
    })
  }

  async function handleContinue() {
    const parts = [...selected]
    if (showOther && otherText.trim()) parts.push(otherText.trim())
    if (!parts.length) return
    await submit(parts.join(', '))
  }

  // Build answered pairs for history display
  const done = messages.filter(m => !m.streaming)
  const pairs = []
  for (let i = 0; i < done.length - 1; i++) {
    if (done[i].role === 'assistant' && done[i + 1]?.role === 'user') {
      pairs.push({ q: parseMessage(done[i].content).text, a: done[i + 1].content })
    }
  }

  const lastMsg = messages[messages.length - 1]
  const isStreaming = !!lastMsg?.streaming
  const { text: currentQ, options } = lastMsg?.role === 'assistant'
    ? parseMessage(lastMsg.content)
    : { text: '', options: [] }

  const showOptions  = !isTyping && !isStreaming && options.length > 0
  const showFallback = !isTyping && !isStreaming && options.length === 0 && currentQ
  const canContinue = selected.size > 0 || (showOther && otherText.trim())
  const progress = Math.min(pairs.length / TOTAL, 1)
  const qNum = pairs.length + 1

  return (
    <div className="wizard-wrap">
      {/* Progress rail */}
      <div className="progress-rail">
        <div className="progress-fill" style={{ width: `${progress * 100}%` }} />
      </div>

      {/* Header */}
      <div className="wizard-header">
        {!isTyping && currentQ && (
          <span className="q-label">{qNum} / {TOTAL}</span>
        )}
      </div>

      {/* History */}
      {pairs.length > 0 && (
        <div className="history">
          {pairs.map((p, i) => (
            <div key={i} className="history-row">
              <span className="h-question">{p.q}</span>
              <span className="h-arrow">→</span>
              <span className="h-answer">{p.a}</span>
            </div>
          ))}
        </div>
      )}

      {/* Question stage */}
      <div className="question-stage">
        {isTyping ? (
          <div className="typing-dots">
            <span /><span /><span />
          </div>
        ) : isStreaming ? (
          <p className="question-stream">{currentQ}</p>
        ) : (
          <h2 key={questionKey} className="question-text">{currentQ}</h2>
        )}
      </div>

      {/* Fallback text input when AI omits OPTIONS */}
      {showFallback && (
        <div className="options-wrap">
          <textarea
            className="other-input"
            value={otherText}
            onChange={e => setOtherText(e.target.value)}
            placeholder="Type your answer…"
            rows={2}
            autoFocus
            disabled={isSending}
            onKeyDown={e => {
              if (e.key === 'Enter' && !e.shiftKey && otherText.trim()) {
                e.preventDefault()
                submit(otherText.trim())
                setOtherText('')
              }
            }}
          />
          {otherText.trim() && (
            <button
              className="continue-btn"
              onClick={() => { submit(otherText.trim()); setOtherText('') }}
              disabled={isSending}
            >
              {isSending ? 'Processing…' : 'Continue →'}
            </button>
          )}
        </div>
      )}

      {/* Options */}
      {showOptions && (
        <div className="options-wrap">
          <div key={questionKey} className="options-grid">
            {options.map((opt, i) => {
              const isSel = opt === 'Other' ? showOther : selected.has(opt)
              return (
                <button
                  key={opt}
                  className={`chip${isSel ? ' sel' : ''}`}
                  style={{ animationDelay: `${i * 55}ms` }}
                  onClick={() => toggleChip(opt)}
                  disabled={isSending}
                >
                  {isSel && opt !== 'Other' && <span className="chip-tick">✓</span>}
                  {opt}
                </button>
              )
            })}
          </div>

          {showOther && (
            <textarea
              className="other-input"
              value={otherText}
              onChange={e => setOtherText(e.target.value)}
              placeholder="Describe your answer…"
              rows={2}
              autoFocus
              disabled={isSending}
              onKeyDown={e => {
                if (e.key === 'Enter' && !e.shiftKey && canContinue) {
                  e.preventDefault()
                  handleContinue()
                }
              }}
            />
          )}

          {canContinue && (
            <button
              className="continue-btn"
              onClick={handleContinue}
              disabled={isSending}
            >
              {isSending ? 'Processing…' : 'Continue →'}
            </button>
          )}
        </div>
      )}
    </div>
  )
}
