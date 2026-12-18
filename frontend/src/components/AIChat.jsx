import { useState } from 'react'
import { Bot, Send, Sparkles, LoaderCircle } from 'lucide-react'
import { askAgent, generateReport } from '../services/api'

export default function AIChat() {
  const [messages, setMessages] = useState([])
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)

  const suggestions = [
    'Analyze current inventory shortages.',
    'Which emergency requests should we prioritize?',
    'How many volunteers are available?',
    'Analyze shelter capacity.'
  ]

  async function submit(text, report = false) {
    if (!text.trim() || loading) return

    setQuestion('')
    setLoading(true)

    setMessages(previous => [
      ...previous,
      { role: 'user', text }
    ])

    try {
      const result = report
        ? await generateReport()
        : await askAgent(text)

      setMessages(previous => [
        ...previous,
        {
          role: 'assistant',
          text: result.answer,
          time: result.response_time_seconds,
          model: result.model
        }
      ])
    } catch (error) {
      setMessages(previous => [
        ...previous,
        {
          role: 'error',
          text: error.response?.data?.detail ||
            'AI agent unavailable. Check Ollama.'
        }
      ])
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="panel">
      <div className="section-heading">
        <div>
          <h2 className="flex items-center gap-2">
            <Bot color="#22d3ee" />
            Rescue Intelligence Assistant
          </h2>
          <p>AWS Strands Agents SDK · Local Ollama</p>
        </div>

        <button
          disabled={loading}
          onClick={() =>
            submit('Generate situation report', true)
          }
        >
          <Sparkles size={16} />
          Generate Report
        </button>
      </div>

      <div className="chat-window">
        {messages.length === 0 && (
          <div className="chat-empty">
            <Bot size={48} color="#22d3ee" />
            <h2>How can I assist you?</h2>
            <p>
              Ask about emergency requests, shelters,
              volunteers and inventory.
            </p>

            <div className="suggestions">
              {suggestions.map(text => (
                <button
                  key={text}
                  onClick={() => submit(text)}
                >
                  {text}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((message, index) => (
          <div
            key={index}
            className={`message ${message.role}`}
          >
            <small>
              {message.role === 'user'
                ? 'Coordinator'
                : message.role === 'error'
                  ? 'System'
                  : 'WinterRescue AI'}
            </small>

            <div className="message-text">
              {message.text}
            </div>

            {message.time != null && (
              <small>
                {message.model} · {message.time}s
              </small>
            )}
          </div>
        ))}

        {loading && (
          <div className="thinking">
            <LoaderCircle className="animate-spin" />
            Analyzing simulation data...
          </div>
        )}
      </div>

      <form
        className="chat-input"
        onSubmit={e => {
          e.preventDefault()
          submit(question)
        }}
      >
        <input
          value={question}
          onChange={e => setQuestion(e.target.value)}
          placeholder="Ask WinterRescue AI..."
          maxLength={2000}
          disabled={loading}
        />

        <button
          className="primary"
          disabled={loading || !question.trim()}
          type="submit"
        >
          <Send size={18} />
        </button>
      </form>

      <p className="muted">
        AI-generated recommendations may contain errors.
        Verify against dashboard statistics.
        Simulation only.
      </p>
    </section>
  )
}