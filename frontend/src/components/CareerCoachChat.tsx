import { useEffect, useState, type FormEvent } from 'react'
import { Bot, MessageCircle, Plus, Send, User } from 'lucide-react'
import api from '../api/client'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

type CVOption = {
  id: string
  original_filename: string
}

type Conversation = {
  id: string
  cv_id: string
  title: string
  model: string
  created_at: string
  updated_at: string
}

type ChatMessage = {
  id: string
  role: 'user' | 'assistant'
  content: string
  created_at: string
}

type ConversationDetail = Conversation & {
  messages: ChatMessage[]
}

type SendMessageResponse = {
  conversation_id: string
  model: string
  user_message: ChatMessage
  assistant_message: ChatMessage
}

function errorMessage(error: unknown) {
  const e = error as {
    response?: { data?: { detail?: string } }
    message?: string
  }
  return e.response?.data?.detail || e.message || 'Something went wrong. Please try again.'
}

export default function CareerCoachChat({
  cvs,
  selectedCv,
}: {
  cvs: CVOption[]
  selectedCv: string
}) {
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [activeConversation, setActiveConversation] = useState<ConversationDetail | null>(null)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [draft, setDraft] = useState('')
  const [loadingHistory, setLoadingHistory] = useState(true)
  const [loadingConversation, setLoadingConversation] = useState(false)
  const [sending, setSending] = useState(false)
  const [creating, setCreating] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    let mounted = true

    async function loadConversations() {
      setLoadingHistory(true)
      try {
        const response = await api.get<Conversation[]>('/api/v1/ai/chat/conversations')
        if (mounted) setConversations(response.data)
      } catch (e) {
        if (mounted) setError(errorMessage(e))
      } finally {
        if (mounted) setLoadingHistory(false)
      }
    }

    void loadConversations()
    return () => {
      mounted = false
    }
  }, [])

  async function openConversation(id: string) {
    setError('')
    setLoadingConversation(true)
    try {
      const response = await api.get<ConversationDetail>(
        `/api/v1/ai/chat/conversations/${id}`,
      )
      setActiveConversation(response.data)
      setMessages(response.data.messages || [])
    } catch (e) {
      setError(errorMessage(e))
    } finally {
      setLoadingConversation(false)
    }
  }

  async function createConversation() {
    if (!selectedCv) {
      setError('Choose a saved CV in the career-plan section before starting a chat.')
      return
    }

    setError('')
    setCreating(true)
    try {
      const response = await api.post<Conversation>(
        '/api/v1/ai/chat/conversations',
        { cv_id: selectedCv },
      )
      const conversation = response.data
      setConversations(current => [
        conversation,
        ...current.filter(item => item.id !== conversation.id),
      ])
      setActiveConversation({ ...conversation, messages: [] })
      setMessages([])
      setDraft('')
    } catch (e) {
      setError(errorMessage(e))
    } finally {
      setCreating(false)
    }
  }

  async function sendMessage(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const content = draft.trim()

    if (!content || !activeConversation || sending) return

    setError('')
    setSending(true)
    try {
      const response = await api.post<SendMessageResponse>(
        `/api/v1/ai/chat/conversations/${activeConversation.id}/messages`,
        { content },
      )

      setMessages(current => [
        ...current,
        response.data.user_message,
        response.data.assistant_message,
      ])
      setDraft('')
      setActiveConversation(current =>
        current ? { ...current, model: response.data.model } : current,
      )

      setConversations(current =>
        current.map(item =>
          item.id === activeConversation.id
            ? { ...item, title: content.slice(0, 70), model: response.data.model }
            : item,
        ),
      )
    } catch (e) {
      setError(errorMessage(e))
    } finally {
      setSending(false)
    }
  }

  const activeCv = cvs.find(cv => cv.id === activeConversation?.cv_id)

  return (
    <section className="overflow-hidden rounded-2xl border border-violet-100 bg-white shadow-sm">
      <div className="border-b border-violet-100 bg-gradient-to-r from-violet-50 to-white p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-violet-100 p-2.5 text-violet-700">
              <MessageCircle size={21} />
            </div>
            <div>
              <h2 className="font-semibold text-slate-900">Chat with your AI Career Coach</h2>
              <p className="mt-1 text-xs text-slate-500">
                Ask questions about your CV, career direction and skills development.
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => void createConversation()}
            disabled={creating || !selectedCv}
            className="inline-flex items-center gap-2 rounded-xl bg-violet-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-violet-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Plus size={16} />
            {creating ? 'Starting...' : 'New chat'}
          </button>
        </div>
        <p className="mt-3 text-xs text-slate-500">
          New chats use the selected CV. Previous conversations keep their original CV context.
        </p>
      </div>

      <div className="grid min-h-[480px] md:grid-cols-[220px_minmax(0,1fr)]">
        <aside className="border-b border-slate-100 bg-slate-50/70 p-3 md:border-b-0 md:border-r">
          <h3 className="px-2 py-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
            Your conversations
          </h3>
          {loadingHistory ? (
            <p className="px-2 py-3 text-xs text-slate-500">Loading conversations...</p>
          ) : conversations.length === 0 ? (
            <p className="px-2 py-3 text-xs leading-5 text-slate-500">
              Your conversations will appear here.
            </p>
          ) : (
            <div className="max-h-64 space-y-1 overflow-y-auto md:max-h-[420px]">
              {conversations.map(conversation => (
                <button
                  type="button"
                  key={conversation.id}
                  onClick={() => void openConversation(conversation.id)}
                  className={`w-full rounded-xl px-3 py-2.5 text-left text-xs transition ${
                    activeConversation?.id === conversation.id
                      ? 'bg-violet-100 text-violet-900'
                      : 'text-slate-600 hover:bg-white'
                  }`}
                >
                  <span className="block truncate font-medium">
                    {conversation.title || 'Career conversation'}
                  </span>
                  <span className="mt-1 block text-[11px] text-slate-400">
                    {new Date(conversation.updated_at).toLocaleDateString()}
                  </span>
                </button>
              ))}
            </div>
          )}
        </aside>

        <div className="flex min-w-0 flex-col">
          <div className="flex items-center justify-between gap-3 border-b border-slate-100 px-4 py-3">
            <div className="min-w-0">
              <p className="truncate text-sm font-semibold text-slate-800">
                {activeConversation?.title || 'Your career conversation'}
              </p>
              <p className="mt-1 truncate text-xs text-slate-500">
                {activeConversation
                  ? `CV: ${activeCv?.original_filename || 'Previously selected CV'}`
                  : 'Start a new conversation to begin'}
              </p>
            </div>
            {activeConversation?.model && (
              <span className="shrink-0 rounded-full bg-violet-50 px-2.5 py-1 text-[10px] font-medium text-violet-700">
                {activeConversation.model}
              </span>
            )}
          </div>

          <div className="flex-1 space-y-4 overflow-y-auto p-4">
            {loadingConversation ? (
              <p className="py-10 text-center text-sm text-slate-500">
                Loading conversation...
              </p>
            ) : !activeConversation ? (
              <div className="mx-auto flex max-w-sm flex-col items-center py-12 text-center">
                <div className="rounded-2xl bg-violet-50 p-4 text-violet-600">
                  <Bot size={30} />
                </div>
                <h3 className="mt-4 font-semibold text-slate-800">
                  Your personal career coach
                </h3>
                <p className="mt-2 text-sm leading-6 text-slate-500">
                  Start a conversation to ask about your experience, career options,
                  interview preparation or the skills you should develop next.
                </p>
                <button
                  type="button"
                  onClick={() => void createConversation()}
                  disabled={creating || !selectedCv}
                  className="mt-4 rounded-xl bg-violet-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-violet-700 disabled:opacity-50"
                >
                  {creating ? 'Starting...' : 'Start a conversation'}
                </button>
                {!selectedCv && (
                  <p className="mt-3 text-xs text-amber-700">
                    Select a saved CV above to start chatting.
                  </p>
                )}
              </div>
            ) : messages.length === 0 ? (
              <div className="py-12 text-center">
                <Bot className="mx-auto text-violet-500" size={30} />
                <p className="mt-3 text-sm font-medium text-slate-700">
                  What would you like help with?
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  Ask your first question below.
                </p>
              </div>
            ) : (
              messages.map(message => (
                <div
                  key={message.id}
                  className={`flex items-start gap-2.5 ${
                    message.role === 'user' ? 'flex-row-reverse' : ''
                  }`}
                >
                  <div className={`shrink-0 rounded-full p-2 ${
                    message.role === 'user'
                      ? 'bg-violet-100 text-violet-700'
                      : 'bg-slate-100 text-slate-600'
                  }`}>
                    {message.role === 'user' ? <User size={15} /> : <Bot size={15} />}
                  </div>
                  <div className={`max-w-[85%] rounded-2xl px-4 py-3 ${
                    message.role === 'user'
                      ? 'bg-violet-600 text-white'
                      : 'border border-slate-100 bg-slate-50 text-slate-700'
                  }`}>
                    <div className="space-y-2 text-sm leading-6 [&_p]:mb-2 [&_ul]:list-disc [&_ul]:space-y-1 [&_ul]:pl-5 [&_ol]:list-decimal [&_ol]:space-y-1 [&_ol]:pl-5">
                      <ReactMarkdown
                        remarkPlugins={[remarkGfm]}
                        components={{
                          h1: ({ children }) => <h1 className="text-lg font-bold text-slate-900">{children}</h1>,
                          h2: ({ children }) => <h2 className="text-base font-bold text-slate-900">{children}</h2>,
                          h3: ({ children }) => <h3 className="font-bold text-slate-900">{children}</h3>,
                          strong: ({ children }) => <strong className="font-bold text-slate-900">{children}</strong>,
                          blockquote: ({ children }) => <blockquote className="border-l-2 border-violet-300 pl-3 italic text-slate-600">{children}</blockquote>,
                          code: ({ children }) => <code className="rounded bg-violet-100 px-1 py-0.5 text-xs text-violet-800">{children}</code>,
                          a: ({ children, href }) => <a href={href} target="_blank" rel="noreferrer" className="text-violet-700 underline">{children}</a>,
                          table: ({ children }) => <table className="w-full border-collapse text-left text-xs">{children}</table>,
                          th: ({ children }) => <th className="border border-slate-200 bg-violet-50 p-2 font-semibold">{children}</th>,
                          td: ({ children }) => <td className="border border-slate-200 p-2">{children}</td>,
                        }}
                      >
                        {message.content.replace(/\\\*/g, '*').replace(/\\\./g, '.')}
                      </ReactMarkdown>
                    </div>
                    <p className={`mt-2 text-[10px] ${
                      message.role === 'user' ? 'text-violet-200' : 'text-slate-400'
                    }`}>
                      {new Date(message.created_at).toLocaleString()}
                    </p>
                  </div>
                </div>
              ))
            )}

            {sending && (
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <Bot size={16} className="text-violet-600" />
                Your career coach is thinking...
              </div>
            )}
          </div>

          {error && (
            <div role="alert" className="mx-4 mb-2 rounded-xl border border-red-100 bg-red-50 px-3 py-2 text-xs text-red-700">
              {error}
            </div>
          )}

          <form onSubmit={sendMessage} className="border-t border-slate-100 p-3">
            <div className="flex items-end gap-2">
              <textarea
                value={draft}
                onChange={event => setDraft(event.target.value)}
                onKeyDown={event => {
                  if (event.key === 'Enter' && !event.shiftKey) {
                    event.preventDefault()
                    event.currentTarget.form?.requestSubmit()
                  }
                }}
                rows={2}
                maxLength={4000}
                disabled={!activeConversation || sending || loadingConversation}
                placeholder={
                  activeConversation
                    ? 'Ask your career coach a question...'
                    : 'Start a new chat to send a message...'
                }
                className="min-h-12 flex-1 resize-y rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm text-slate-800 outline-none focus:border-violet-400 focus:ring-2 focus:ring-violet-100 disabled:bg-slate-50"
              />
              <button
                type="submit"
                disabled={!activeConversation || !draft.trim() || sending || loadingConversation}
                className="inline-flex h-12 items-center justify-center gap-2 rounded-xl bg-violet-600 px-4 text-sm font-semibold text-white hover:bg-violet-700 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <Send size={16} />
                <span className="hidden sm:inline">Send</span>
              </button>
            </div>
            <p className="mt-2 text-[10px] text-slate-400">
              Enter to send · Shift + Enter for a new line · Your chat is saved to your account.
            </p>
          </form>
        </div>
      </div>
    </section>
  )
}