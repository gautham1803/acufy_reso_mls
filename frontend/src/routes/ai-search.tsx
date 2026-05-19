import { createFileRoute, useNavigate } from '@tanstack/react-router'
import { useState, useRef, useEffect } from 'react'
import { Send, Bot, User, Loader2, Sparkles, ArrowRight, History, Trash2, HelpCircle } from 'lucide-react'
import { ListingCard } from '../components/listings/ListingCard'
import { cn } from '../lib/cn'
import { useAuthStore } from '../store/authStore'
import { useAuthModal } from '../store/authModalStore'

const FREE_SEARCH_KEY = 'ai_search_count'
const FREE_SEARCH_LIMIT = 5

function getSearchCount(): number {
  return parseInt(localStorage.getItem(FREE_SEARCH_KEY) ?? '0', 10)
}
function incrementSearchCount() {
  localStorage.setItem(FREE_SEARCH_KEY, String(getSearchCount() + 1))
}

export const Route = createFileRoute('/ai-search')({ component: AISearchPage })

interface Listing {
  id: number
  address: string
  city: string
  state: string
  price: number
  beds: number
  baths: number
  sqft: number
  status: string
  property_type: string
  image_url?: string
}

interface Message {
  role: 'user' | 'assistant'
  content: string
  listings?: Listing[]
  totalCount?: number
  isQuestion?: boolean
  loading?: boolean
}

const HISTORY_KEY = 'ai_search_history'
const MAX_HISTORY = 10

const SUGGESTIONS = [
  '3 bed house in Chicago under $500k',
  'Modern condo in Dallas TX under $350k',
  '4 bedroom home near good schools in Austin',
  '2 bed condo in Lincoln Park Chicago',
  'Single family home in Uptown Dallas with garage',
  'Townhouse in Lakeview Chicago under $600k',
]

function loadHistory(): string[] {
  try { return JSON.parse(localStorage.getItem(HISTORY_KEY) ?? '[]') }
  catch { return [] }
}
function saveToHistory(query: string) {
  const prev = loadHistory().filter((h) => h !== query)
  localStorage.setItem(HISTORY_KEY, JSON.stringify([query, ...prev].slice(0, MAX_HISTORY)))
}
function clearHistory() { localStorage.removeItem(HISTORY_KEY) }

function AISearchPage() {
  const { user } = useAuthStore()
  const { openModal } = useAuthModal()
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [streaming, setStreaming] = useState(false)
  const [history, setHistory] = useState<string[]>(loadHistory)
  const bottomRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)
  const navigate = useNavigate()

  useEffect(() => {
    // Only auto-scroll once a message exists — otherwise the page-level body
    // scroll would advance to the bottom on mount, exposing the footer.
    if (messages.length === 0) return
    bottomRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' })
  }, [messages])

  const handleSend = async (text?: string) => {
    const query = (text ?? input).trim()
    if (!query || streaming) return

    if (!user && getSearchCount() >= FREE_SEARCH_LIMIT) {
      openModal('general')
      return
    }

    setInput('')
    if (!user) incrementSearchCount()
    saveToHistory(query)
    setHistory(loadHistory())

    const userMsg: Message = { role: 'user', content: query }
    const loadingMsg: Message = { role: 'assistant', content: '', loading: true }

    setMessages((prev) => [...prev, userMsg, loadingMsg])
    setStreaming(true)

    const historyForRequest = messages
      .filter((m) => !m.loading)
      .map((m) => ({ role: m.role, content: m.content }))
    historyForRequest.push({ role: 'user', content: query })

    try {
      const res = await fetch('/api/v1/ai-chat/conversation', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages: historyForRequest }),
      })

      const reader = res.body?.getReader()
      const decoder = new TextDecoder()
      let assistantText = ''
      let foundListings: Listing[] = []
      let totalCount = 0
      let isQuestion = false

      if (reader) {
        while (true) {
          const { done, value } = await reader.read()
          if (done) break

          const lines = decoder.decode(value).split('\n').filter((l) => l.startsWith('data: '))
          for (const line of lines) {
            try {
              const event = JSON.parse(line.slice(6))

              if (event.type === 'listings') {
                foundListings = event.data ?? []
                totalCount = event.total ?? 0
                setMessages((prev) => {
                  const updated = [...prev]
                  updated[updated.length - 1] = {
                    ...updated[updated.length - 1],
                    listings: foundListings,
                    totalCount,
                    loading: false,
                  }
                  return updated
                })
              } else if (event.type === 'question') {
                isQuestion = true
                assistantText = event.content
                setMessages((prev) => {
                  const updated = [...prev]
                  updated[updated.length - 1] = {
                    role: 'assistant',
                    content: assistantText,
                    isQuestion: true,
                    loading: false,
                  }
                  return updated
                })
              } else if (event.type === 'token') {
                assistantText += event.content
                setMessages((prev) => {
                  const updated = [...prev]
                  updated[updated.length - 1] = {
                    ...updated[updated.length - 1],
                    content: assistantText,
                    loading: false,
                  }
                  return updated
                })
              }
            } catch { /* skip malformed events */ }
          }
        }
      }

      if (!assistantText && !isQuestion && foundListings.length === 0) {
        setMessages((prev) => {
          const updated = [...prev]
          updated[updated.length - 1] = {
            role: 'assistant',
            content: 'I couldn\'t find properties matching that description. Try adjusting your criteria or asking about a specific city.',
            loading: false,
          }
          return updated
        })
      }
    } catch {
      setMessages((prev) => {
        const updated = [...prev]
        updated[updated.length - 1] = {
          role: 'assistant',
          content: 'Something went wrong. Please try again.',
          loading: false,
        }
        return updated
      })
    } finally {
      setStreaming(false)
      setTimeout(() => inputRef.current?.focus(), 100)
    }
  }

  const handleClearHistory = () => { clearHistory(); setHistory([]) }
  const handleClearConversation = () => setMessages([])

  const isEmpty = messages.length === 0

  return (
    <div className="h-[calc(100vh-6rem)] bg-bg text-text flex flex-col overflow-hidden">
      {/* Floating "New chat" affordance only while there's a conversation */}
      {messages.length > 0 && (
        <div className="absolute top-24 right-6 z-20">
          <button
            onClick={handleClearConversation}
            className="text-[11px] font-mono uppercase tracking-[0.10em] text-muted hover:text-red-light flex items-center gap-1.5 transition-colors bg-card/85 backdrop-blur-md border border-line rounded-full px-3 py-1.5"
          >
            <Trash2 className="w-3.5 h-3.5" strokeWidth={1.6} /> New chat
          </button>
        </div>
      )}

      {/* Messages area */}
      <div className="flex-1 overflow-y-auto">
        <div className="max-w-3xl mx-auto px-4 py-6 space-y-6">

          {/* Empty state */}
          {isEmpty && (
            <div className="text-center pt-10 pb-4">
              <div className="w-16 h-16 bg-gold-glow border border-line-warm rounded-md flex items-center justify-center mx-auto mb-6 shadow-gold">
                <Bot className="w-8 h-8 text-gold" strokeWidth={1.5} />
              </div>
              <h2 className="text-h2 font-display text-text mb-3">Find your perfect home</h2>
              <p className="text-muted max-w-sm mx-auto text-sm leading-relaxed">
                Describe what you're looking for in plain English — I'll search the MLS and ask follow-up questions to narrow down the best matches.
              </p>

              {/* Search history */}
              {history.length > 0 && (
                <div className="mt-8 max-w-xl mx-auto text-left">
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-[10px] font-mono uppercase tracking-[0.14em] text-dim flex items-center gap-1.5">
                      <History className="w-3 h-3" strokeWidth={1.6} /> Recent searches
                    </span>
                    <button onClick={handleClearHistory} className="text-[10px] font-mono uppercase tracking-[0.10em] text-muted hover:text-red-light flex items-center gap-1 transition-colors">
                      <Trash2 className="w-3 h-3" strokeWidth={1.6} /> Clear
                    </button>
                  </div>
                  <div className="space-y-1.5">
                    {history.slice(0, 5).map((h) => (
                      <button key={h} onClick={() => handleSend(h)}
                        className="w-full flex items-center gap-3 px-4 py-2.5 bg-card rounded-md border border-line hover:border-line-warm hover:bg-gold-glow/40 text-left transition-all group">
                        <History className="w-3.5 h-3.5 text-muted group-hover:text-gold shrink-0 transition-colors" strokeWidth={1.6} />
                        <span className="text-sm text-muted group-hover:text-text truncate">{h}</span>
                        <ArrowRight className="w-3.5 h-3.5 text-muted group-hover:text-gold ml-auto shrink-0 transition-colors" strokeWidth={1.6} />
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {/* Suggestions */}
              <div className="mt-6 grid grid-cols-1 sm:grid-cols-2 gap-3 text-left max-w-xl mx-auto">
                {history.length === 0 && (
                  <p className="col-span-2 text-[10px] font-mono uppercase tracking-[0.14em] text-dim mb-1 flex items-center gap-1.5">
                    <Sparkles className="w-3 h-3 text-gold" strokeWidth={1.6} /> Try these searches
                  </p>
                )}
                {SUGGESTIONS.map((s) => (
                  <button key={s} onClick={() => handleSend(s)}
                    className="flex items-center gap-2.5 p-4 bg-card rounded-md border border-line hover:border-line-warm hover:bg-gold-glow/40 text-left transition-all group">
                    <div className="w-8 h-8 bg-gold-glow border border-line-warm rounded-md flex items-center justify-center shrink-0 transition-colors">
                      <ArrowRight className="w-3.5 h-3.5 text-gold" strokeWidth={1.6} />
                    </div>
                    <span className="text-sm text-text leading-snug">{s}</span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Message thread */}
          {messages.map((msg, i) => (
            <div key={i} className={cn('flex gap-3', msg.role === 'user' && 'flex-row-reverse')}>
              <div className={cn(
                'w-8 h-8 rounded-full flex items-center justify-center shrink-0 mt-0.5 border',
                msg.role === 'assistant'
                  ? msg.isQuestion
                    ? 'bg-[rgba(200,100,40,0.15)] border-[rgba(200,100,40,0.35)]'
                    : 'bg-gold-glow border-line-warm'
                  : 'bg-bg-2 border-line',
              )}>
                {msg.role === 'assistant'
                  ? msg.isQuestion
                    ? <HelpCircle className="w-4 h-4 text-orange-light" strokeWidth={1.6} />
                    : <Bot className="w-4 h-4 text-gold" strokeWidth={1.6} />
                  : <User className="w-4 h-4 text-muted" strokeWidth={1.6} />}
              </div>

              <div className={cn('flex flex-col gap-3 max-w-[85%]', msg.role === 'user' && 'items-end')}>
                {(msg.content || msg.loading) && (
                  <div className={cn(
                    'px-4 py-3 rounded-lg text-sm leading-relaxed',
                    msg.role === 'user'
                      ? 'bg-gold text-bg rounded-tr-sm'
                      : msg.isQuestion
                        ? 'bg-[rgba(200,100,40,0.10)] border border-[rgba(200,100,40,0.30)] text-text rounded-tl-sm'
                        : 'bg-card border border-line text-text rounded-tl-sm',
                  )}>
                    {msg.loading ? (
                      <div className="flex items-center gap-2 text-muted">
                        <Loader2 className="w-4 h-4 animate-spin" />
                        <span>Analyzing your request…</span>
                      </div>
                    ) : (
                      <span className="whitespace-pre-wrap">{msg.content}</span>
                    )}
                  </div>
                )}

                {msg.isQuestion && !msg.loading && (
                  <p className="text-[11px] font-mono uppercase tracking-[0.10em] text-orange-light ml-1 flex items-center gap-1">
                    <HelpCircle className="w-3 h-3" strokeWidth={1.6} /> Type your answer below to continue
                  </p>
                )}

                {msg.listings && msg.listings.length > 0 && (
                  <div className="w-full">
                    <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-dim mb-2 ml-1">
                      Found {msg.totalCount ?? msg.listings.length} matching · showing {Math.min(msg.listings.length, 8)}
                    </p>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                      {msg.listings.slice(0, 8).map((l) => (
                        <ListingCard key={l.id} listing={l as any}
                          onClick={() => navigate({ to: '/listings/$id', params: { id: String(l.id) } })} />
                      ))}
                    </div>
                    {(msg.totalCount ?? 0) > 8 && (
                      <button onClick={() => navigate({ to: '/buy' })}
                        className="mt-3 text-[11px] font-mono uppercase tracking-[0.12em] text-gold hover:text-gold-light flex items-center gap-1">
                        View all {msg.totalCount} results <ArrowRight className="w-3.5 h-3.5" strokeWidth={1.6} />
                      </button>
                    )}
                  </div>
                )}

                {msg.listings && msg.listings.length === 0 && !msg.loading && !msg.isQuestion && msg.role === 'assistant' && (
                  <div className="text-[11px] font-mono uppercase tracking-[0.10em] text-dim bg-bg-2 border border-line px-3 py-2 rounded-md">
                    No matching listings found. Try a different area or adjusting your price range.
                  </div>
                )}
              </div>
            </div>
          ))}

          <div ref={bottomRef} />
        </div>
      </div>

      {/* Input bar */}
      <div className="bg-glass backdrop-blur-xl border-t border-line-warm">
        <div className="max-w-3xl mx-auto px-4 py-4">
          <div className="flex gap-3 items-end">
            <div className="flex-1 bg-card border border-line rounded-full overflow-hidden focus-within:border-line-warm focus-within:shadow-[0_0_0_3px_rgba(200,160,80,0.10)] transition-all">
              <input
                ref={inputRef}
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && void handleSend()}
                placeholder={streaming ? 'Waiting for response…' : 'Describe your ideal home or answer a question…'}
                disabled={streaming}
                className="w-full px-5 py-3.5 bg-transparent outline-none text-sm text-text placeholder:text-dim disabled:opacity-60"
              />
            </div>
            <button
              onClick={() => void handleSend()}
              disabled={streaming || !input.trim()}
              aria-label="Send"
              className={cn(
                'w-12 h-12 rounded-full flex items-center justify-center transition-all shrink-0',
                streaming || !input.trim()
                  ? 'bg-bg-2 border border-line text-dim cursor-not-allowed'
                  : 'bg-gold hover:bg-gold-light text-bg hover:shadow-gold active:scale-95',
              )}
            >
              {streaming ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" strokeWidth={1.6} />}
            </button>
          </div>
          <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-center text-dim mt-3">
            Searches live MLS data · Multi-turn conversation supported
          </p>
        </div>
      </div>
    </div>
  )
}
