import { useState, useRef, useEffect } from 'react'
import { analyzeFile } from '../api'
import './QAPanel.css'

export default function QAPanel({ file }) {
  const [messages, setMessages] = useState([
    { role: 'system', text: 'Ask me anything about your data. I\'ll analyze it and answer directly.' }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef()

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const SUGGESTIONS = [
    'Which region has the highest revenue?',
    'What is the average discount?',
    'Who is the top sales rep?',
    'What are the total units sold?',
  ]

  async function send(text) {
    const q = text || input.trim()
    if (!q || loading) return
    setInput('')
    setMessages(m => [...m, { role: 'user', text: q }])
    setLoading(true)
    try {
      const result = await analyzeFile(file, q)
      const answer = result.answer ||
        (result.insights?.length ? result.insights[0] : 'I could not find a specific answer. Try rephrasing.')
      setMessages(m => [...m, { role: 'assistant', text: answer, engine: result.engine }])
    } catch (e) {
      setMessages(m => [...m, { role: 'assistant', text: `Error: ${e.message}`, error: true }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="qa-panel">
      <div className="qa-messages">
        {messages.map((msg, i) => (
          <div key={i} className={`msg msg-${msg.role}`}>
            {msg.role === 'system' && (
              <div className="msg-system">{msg.text}</div>
            )}
            {msg.role === 'user' && (
              <div className="msg-bubble msg-user">{msg.text}</div>
            )}
            {msg.role === 'assistant' && (
              <div className={`msg-bubble msg-assistant ${msg.error ? 'msg-error' : ''}`}>
                <div className="msg-meta">
                  <span className="dot dot-accent" />
                  <span className="mono">DataMind</span>
                  {msg.engine && <span className="engine-mini">{msg.engine}</span>}
                </div>
                {msg.text}
              </div>
            )}
          </div>
        ))}
        {loading && (
          <div className="msg msg-assistant">
            <div className="msg-bubble msg-assistant">
              <div className="thinking">
                <span /><span /><span />
              </div>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Suggestions */}
      {messages.length <= 1 && (
        <div className="suggestions">
          {SUGGESTIONS.map((s, i) => (
            <button key={i} className="suggestion-btn" onClick={() => send(s)}>
              {s}
            </button>
          ))}
        </div>
      )}

      <div className="qa-input-row">
        <input
          className="qa-input"
          placeholder="Ask a question about your data…"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && send()}
          disabled={loading}
        />
        <button className="qa-send" onClick={() => send()} disabled={!input.trim() || loading}>
          →
        </button>
      </div>
    </div>
  )
}
