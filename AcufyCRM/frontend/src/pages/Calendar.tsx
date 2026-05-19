import React from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '@/lib/api'
import { Button } from '@/components/shared'
import { CalendarDays, Link, CheckCircle2, Circle, ChevronLeft, ChevronRight } from 'lucide-react'

const TASKS_PER_PAGE = 8

const HOURS = Array.from({ length: 24 }, (_, i) => i)
const DAY_NAMES = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']

function getWeekStart(d: Date) {
  const s = new Date(d)
  s.setDate(s.getDate() - s.getDay())
  s.setHours(0, 0, 0, 0)
  return s
}

function isSameDay(a: Date, b: Date) {
  return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate()
}

function toLocalDatetimeValue(d: Date) {
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}

export function Calendar() {
  const [currentDate, setCurrentDate] = React.useState(new Date())
  const [viewMode, setViewMode] = React.useState<'month' | 'week' | 'day'>('month')
  const [isCreateOpen, setIsCreateOpen] = React.useState(false)
  const [creating, setCreating] = React.useState(false)
  const [connecting, setConnecting] = React.useState(false)
  const [taskPage, setTaskPage] = React.useState(1)
  const [eventForm, setEventForm] = React.useState({
    title: '',
    start_time: toLocalDatetimeValue(new Date()),
    end_time: toLocalDatetimeValue(new Date(Date.now() + 3600000)),
    description: '',
    attendee_emails: '',
  })
  const queryClient = useQueryClient()

  // ── Check if Google Calendar is connected ─────────────────────────────────
  const { data: integrations = [], refetch: refetchIntegrations } = useQuery<any[]>({
    queryKey: ['calendar-integrations'],
    queryFn: () => api.get('/api/v1/calendar/integrations').then((r: any) => Array.isArray(r) ? r : []),
  })
  const isConnected = integrations.some((i: any) => i.provider === 'google')

  // ── Compute query date range based on current view ─────────────────────────
  const { rangeStart, rangeEnd } = React.useMemo(() => {
    if (viewMode === 'month') {
      const s = new Date(currentDate.getFullYear(), currentDate.getMonth(), 1)
      const e = new Date(currentDate.getFullYear(), currentDate.getMonth() + 1, 0, 23, 59, 59)
      return { rangeStart: s, rangeEnd: e }
    } else if (viewMode === 'week') {
      const s = getWeekStart(currentDate)
      const e = new Date(s.getTime() + 7 * 86400000 - 1)
      return { rangeStart: s, rangeEnd: e }
    } else {
      const s = new Date(currentDate); s.setHours(0, 0, 0, 0)
      const e = new Date(currentDate); e.setHours(23, 59, 59, 999)
      return { rangeStart: s, rangeEnd: e }
    }
  }, [viewMode, currentDate])

  // ── Fetch events (only when connected) ────────────────────────────────────
  const { data: events = [] } = useQuery<any[]>({
    queryKey: ['calendar-events', rangeStart.toISOString(), rangeEnd.toISOString()],
    enabled: isConnected,
    queryFn: async () => {
      const res = await api.get(
        `/api/v1/calendar/events?start=${encodeURIComponent(rangeStart.toISOString())}&end=${encodeURIComponent(rangeEnd.toISOString())}`
      )
      return Array.isArray(res) ? res : (res as any)?.items ?? []
    },
  })

  // ── Tasks ──────────────────────────────────────────────────────────────────
  const { data: tasksPage } = useQuery<any>({
    queryKey: ['calendar-tasks'],
    queryFn: () => api.get('/api/v1/tasks?limit=200&sort_by=due_at&sort_dir=asc'),
    refetchInterval: 30_000,
  })
  const allTasks: any[] = tasksPage?.items ?? []
  const totalPages = Math.max(1, Math.ceil(allTasks.length / TASKS_PER_PAGE))
  const pagedTasks = allTasks.slice((taskPage - 1) * TASKS_PER_PAGE, taskPage * TASKS_PER_PAGE)

  const completeMutation = useMutation({
    mutationFn: (id: string) => api.post(`/api/v1/tasks/${id}/complete`, {}),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['calendar-tasks'] }),
  })
  const uncompleteMutation = useMutation({
    mutationFn: (id: string) => api.post(`/api/v1/tasks/${id}/uncomplete`, {}),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['calendar-tasks'] }),
  })

  const toggleTask = (task: any) => {
    if (task.completed_at) {
      uncompleteMutation.mutate(task.id)
    } else {
      completeMutation.mutate(task.id)
    }
  }

  // ── OAuth popup flow ───────────────────────────────────────────────────────
  const handleConnectGoogle = async () => {
    setConnecting(true)
    try {
      const data: any = await api.get('/api/v1/calendar/auth/google')
      const authUrl: string = data?.url ?? data
      const popup = window.open(authUrl, 'google_calendar_auth', 'width=600,height=700,scrollbars=yes')

      const onMessage = (event: MessageEvent) => {
        const payload = event.data
        const type = typeof payload === 'string' ? payload : payload?.type
        if (type === 'google_calendar_connected') {
          window.removeEventListener('message', onMessage)
          void refetchIntegrations()
          void queryClient.invalidateQueries({ queryKey: ['calendar-events'] })
          setConnecting(false)
        } else if (type === 'google_calendar_error') {
          window.removeEventListener('message', onMessage)
          alert('Failed to connect Google Calendar. Please try again.')
          setConnecting(false)
        }
      }
      window.addEventListener('message', onMessage)

      // Fallback: if popup is closed without postMessage
      const pollClosed = setInterval(() => {
        if (popup?.closed) {
          clearInterval(pollClosed)
          window.removeEventListener('message', onMessage)
          void refetchIntegrations()
          setConnecting(false)
        }
      }, 500)
    } catch (err) {
      console.error('Connect Google error', err)
      setConnecting(false)
    }
  }

  const handleDisconnectGoogle = async () => {
    if (!confirm('Disconnect Google Calendar?')) return
    try {
      await api.delete('/api/v1/calendar/integrations/google')
      void refetchIntegrations()
      void queryClient.invalidateQueries({ queryKey: ['calendar-events'] })
    } catch (err) { console.error('Disconnect error', err) }
  }

  // ── Create event ───────────────────────────────────────────────────────────
  const handleCreateEvent = async (e: React.FormEvent) => {
    e.preventDefault()
    setCreating(true)
    try {
      await api.post('/api/v1/calendar/events', {
        title: eventForm.title,
        description: eventForm.description || null,
        start: new Date(eventForm.start_time).toISOString(),
        end: new Date(eventForm.end_time).toISOString(),
        attendee_emails: eventForm.attendee_emails
          ? eventForm.attendee_emails.split(',').map((s) => s.trim()).filter(Boolean)
          : [],
      })
      await queryClient.invalidateQueries({ queryKey: ['calendar-events'] })
      setIsCreateOpen(false)
      setEventForm({
        title: '',
        start_time: toLocalDatetimeValue(new Date()),
        end_time: toLocalDatetimeValue(new Date(Date.now() + 3600000)),
        description: '',
        attendee_emails: '',
      })
    } catch (err) { console.error('Create event error', err) }
    finally { setCreating(false) }
  }

  const nav = (delta: number) => {
    if (viewMode === 'month') setCurrentDate(new Date(currentDate.getFullYear(), currentDate.getMonth() + delta))
    else if (viewMode === 'week') setCurrentDate(new Date(currentDate.getTime() + delta * 7 * 86400000))
    else setCurrentDate(new Date(currentDate.getTime() + delta * 86400000))
  }

  const headerLabel = () => {
    if (viewMode === 'month') return currentDate.toLocaleString('default', { month: 'long', year: 'numeric' })
    if (viewMode === 'week') {
      const ws = getWeekStart(currentDate)
      const we = new Date(ws.getTime() + 6 * 86400000)
      return `${ws.toLocaleDateString('default', { month: 'short', day: 'numeric' })} – ${we.toLocaleDateString('default', { month: 'short', day: 'numeric', year: 'numeric' })}`
    }
    return currentDate.toLocaleDateString('default', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' })
  }

  // ── Month view ─────────────────────────────────────────────────────────────
  const renderMonth = () => {
    const daysInMonth = new Date(currentDate.getFullYear(), currentDate.getMonth() + 1, 0).getDate()
    const firstDay = new Date(currentDate.getFullYear(), currentDate.getMonth(), 1).getDay()
    const today = new Date()
    const emptyDays = Array.from({ length: firstDay }, () => null)
    const days = Array.from({ length: daysInMonth }, (_, i) => i + 1)
    return (
      <>
        <div className="grid grid-cols-7 gap-1 mb-2">
          {DAY_NAMES.map(d => <div key={d} className="text-center text-xs font-semibold text-text-muted py-2">{d}</div>)}
        </div>
        <div className="grid grid-cols-7 gap-1">
          {emptyDays.map((_, i) => <div key={`e${i}`} />)}
          {days.map(day => {
            const isToday = today.getDate() === day && today.getMonth() === currentDate.getMonth() && today.getFullYear() === currentDate.getFullYear()
            const dayDate = new Date(currentDate.getFullYear(), currentDate.getMonth(), day)
            const dayEvents = events.filter(ev => isSameDay(new Date(ev.start ?? ev.start_time), dayDate))
            return (
              <div key={day} className={`min-h-[72px] p-1 rounded-lg border ${isToday ? 'border-accent-primary bg-accent-primary/10' : 'border-bg-tertiary hover:bg-bg-tertiary'} cursor-pointer transition-colors`}>
                <p className={`text-xs font-semibold ${isToday ? 'text-accent-primary' : 'text-text-primary'}`}>{day}</p>
                {dayEvents.slice(0, 2).map((ev: any) => (
                  <div key={ev.id} className="mt-0.5 text-[10px] bg-accent-primary/20 text-accent-primary rounded px-1 truncate">{ev.title}</div>
                ))}
                {dayEvents.length > 2 && <div className="text-[10px] text-text-muted mt-0.5">+{dayEvents.length - 2} more</div>}
              </div>
            )
          })}
        </div>
      </>
    )
  }

  // ── Week view ──────────────────────────────────────────────────────────────
  const renderWeek = () => {
    const ws = getWeekStart(currentDate)
    const cols = Array.from({ length: 7 }, (_, i) => new Date(ws.getTime() + i * 86400000))
    const today = new Date()
    return (
      <div className="overflow-auto max-h-[70vh]">
        <div className="grid grid-cols-[56px_repeat(7,1fr)] border-b border-bg-tertiary mb-0">
          <div />
          {cols.map(d => (
            <div key={d.toISOString()} className={`text-center py-2 text-xs font-semibold ${isSameDay(d, today) ? 'text-accent-primary' : 'text-text-muted'}`}>
              {DAY_NAMES[d.getDay()]}<br />
              <span className={`text-sm font-bold ${isSameDay(d, today) ? 'text-accent-primary' : 'text-text-primary'}`}>{d.getDate()}</span>
            </div>
          ))}
        </div>
        {HOURS.map(h => (
          <div key={h} className="grid grid-cols-[56px_repeat(7,1fr)] border-b border-bg-tertiary/50">
            <div className="text-[10px] text-text-muted text-right pr-2 pt-1 select-none">{h === 0 ? '' : `${h}:00`}</div>
            {cols.map(d => {
              const cellEvents = events.filter(ev => {
                const s = new Date(ev.start ?? ev.start_time)
                return isSameDay(s, d) && s.getHours() === h
              })
              return (
                <div key={d.toISOString()} className="min-h-[32px] border-l border-bg-tertiary/30 relative p-0.5">
                  {cellEvents.map((ev: any) => (
                    <div key={ev.id} className="text-[10px] bg-accent-primary/20 text-accent-primary rounded px-1 truncate">{ev.title}</div>
                  ))}
                </div>
              )
            })}
          </div>
        ))}
      </div>
    )
  }

  // ── Day view ───────────────────────────────────────────────────────────────
  const renderDay = () => {
    const today = new Date()
    return (
      <div className="overflow-auto max-h-[70vh]">
        {HOURS.map(h => {
          const cellEvents = events.filter(ev => {
            const s = new Date(ev.start ?? ev.start_time)
            return isSameDay(s, currentDate) && s.getHours() === h
          })
          return (
            <div key={h} className="grid grid-cols-[56px_1fr] border-b border-bg-tertiary/50">
              <div className="text-[10px] text-text-muted text-right pr-2 pt-1 select-none">{h === 0 ? '' : `${h}:00`}</div>
              <div className="min-h-[48px] border-l border-bg-tertiary/30 relative p-1">
                {h === today.getHours() && isSameDay(currentDate, today) && (
                  <div className="absolute left-0 right-0 h-0.5 bg-red-400" style={{ top: `${(today.getMinutes() / 60) * 100}%` }} />
                )}
                {cellEvents.map((ev: any) => (
                  <div key={ev.id} className="text-xs bg-accent-primary/20 text-accent-primary rounded px-2 py-1 mb-1">{ev.title}</div>
                ))}
              </div>
            </div>
          )
        })}
      </div>
    )
  }

  return (
    <main className="p-8 bg-bg-primary min-h-screen">
      <div className="mb-6">
        <div className="flex items-center justify-between mb-4">
          <h1 className="text-3xl font-bold text-text-primary">Calendar</h1>
          <div className="flex items-center gap-3">
            {isConnected ? (
              <>
                <span className="text-xs text-accent-success font-medium">✓ Google Calendar connected</span>
                <button
                  onClick={handleDisconnectGoogle}
                  className="text-xs text-text-muted underline hover:text-accent-danger"
                >
                  Disconnect
                </button>
                <Button variant="primary" className="gap-2" onClick={() => setIsCreateOpen(true)}>
                  <span>+</span> Schedule Event
                </Button>
              </>
            ) : (
              <Button variant="primary" onClick={handleConnectGoogle} disabled={connecting}>
                {connecting ? 'Connecting…' : <><Link className="w-3.5 h-3.5 mr-1.5 inline" /> Connect Google Calendar</>}
              </Button>
            )}
          </div>
        </div>

        {/* Not connected banner */}
        {!isConnected && (
          <div className="mb-4 p-4 rounded-lg bg-accent-primary/10 border border-accent-primary/30 flex items-center justify-between">
            <div>
              <p className="font-medium text-text-primary">Connect Google Calendar to schedule meetings</p>
              <p className="text-sm text-text-secondary mt-0.5">
                Click "Connect Google Calendar" above to sign in with your Google account and enable event scheduling.
              </p>
            </div>
          </div>
        )}

        <div className="flex gap-2 bg-bg-secondary rounded-lg p-1 w-fit">
          {(['month', 'week', 'day'] as const).map((mode) => (
            <button
              key={mode}
              onClick={() => setViewMode(mode)}
              className={`px-4 py-2 rounded text-sm font-medium transition-colors ${
                viewMode === mode ? 'bg-accent-primary text-white' : 'text-text-secondary hover:text-text-primary'
              }`}
            >
              {mode.charAt(0).toUpperCase() + mode.slice(1)}
            </button>
          ))}
        </div>
      </div>

      <div className="card p-6">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-semibold text-text-primary">{headerLabel()}</h2>
          <div className="flex gap-2">
            <button onClick={() => nav(-1)} className="p-2 hover:bg-bg-tertiary rounded transition-colors">←</button>
            <button onClick={() => { setCurrentDate(new Date()) }} className="px-3 py-1 text-sm hover:bg-bg-tertiary rounded transition-colors">Today</button>
            <button onClick={() => nav(1)} className="p-2 hover:bg-bg-tertiary rounded transition-colors">→</button>
          </div>
        </div>

        {!isConnected ? (
          <div className="flex flex-col items-center justify-center py-16 text-center">
            <div className="w-16 h-16 rounded-2xl bg-accent-primary/10 flex items-center justify-center mb-4 mx-auto">
              <CalendarDays className="w-8 h-8 text-accent-primary" />
            </div>
            <p className="text-text-primary font-medium mb-2">No calendar connected</p>
            <p className="text-sm text-text-secondary mb-6">Connect your Google Calendar to view and schedule meetings.</p>
            <Button variant="primary" onClick={handleConnectGoogle} disabled={connecting}>
              {connecting ? 'Connecting…' : <><Link className="w-3.5 h-3.5 mr-1.5 inline" /> Connect Google Calendar</>}
            </Button>
          </div>
        ) : (
          <>
            {viewMode === 'month' && renderMonth()}
            {viewMode === 'week' && renderWeek()}
            {viewMode === 'day' && renderDay()}
          </>
        )}
      </div>

      {/* ── TASKS ─────────────────────────────────────────────────────────── */}
      <div className="mt-10">
        <h2 className="text-3xl font-extrabold text-text-primary tracking-tight mb-6">TASKS</h2>

        {allTasks.length === 0 ? (
          <div className="card p-10 text-center text-text-muted text-sm">No tasks yet</div>
        ) : (
          <div className="card overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-bg-tertiary bg-bg-secondary">
                  <th className="w-10 px-4 py-3" />
                  <th className="px-4 py-3 text-left font-semibold text-text-muted uppercase text-xs tracking-wide">Task</th>
                  <th className="px-4 py-3 text-left font-semibold text-text-muted uppercase text-xs tracking-wide">Priority</th>
                  <th className="px-4 py-3 text-left font-semibold text-text-muted uppercase text-xs tracking-wide">Due</th>
                  <th className="px-4 py-3 text-left font-semibold text-text-muted uppercase text-xs tracking-wide">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-bg-tertiary">
                {pagedTasks.map((task: any) => {
                  const done = !!task.completed_at
                  const priority: string = task.priority ?? 'medium'
                  const priorityColors: Record<string, string> = {
                    high: 'text-red-600 bg-red-50',
                    medium: 'text-amber-600 bg-amber-50',
                    low: 'text-green-600 bg-green-50',
                  }
                  const busy = completeMutation.isPending || uncompleteMutation.isPending
                  return (
                    <tr key={task.id} className={`transition-colors hover:bg-bg-secondary ${done ? 'opacity-60' : ''}`}>
                      <td className="px-4 py-3">
                        <button
                          onClick={() => !busy && toggleTask(task)}
                          disabled={busy}
                          className="flex items-center justify-center"
                          aria-label={done ? 'Mark incomplete' : 'Mark complete'}
                        >
                          {done
                            ? <CheckCircle2 className="w-5 h-5 text-accent-success hover:text-text-muted transition-colors" />
                            : <Circle className="w-5 h-5 text-text-muted hover:text-accent-primary transition-colors" />}
                        </button>
                      </td>
                      <td className="px-4 py-3">
                        <span className={`font-medium ${done ? 'line-through text-text-muted' : 'text-text-primary'}`}>
                          {task.title}
                        </span>
                        {task.description && (
                          <p className="text-xs text-text-muted mt-0.5 truncate max-w-xs">{task.description}</p>
                        )}
                      </td>
                      <td className="px-4 py-3">
                        <span className={`text-xs font-bold uppercase px-2 py-0.5 rounded ${priorityColors[priority] ?? priorityColors.medium}`}>
                          {priority}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-text-secondary whitespace-nowrap">
                        {task.due_at
                          ? new Date(task.due_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
                          : '—'}
                      </td>
                      <td className="px-4 py-3">
                        {done
                          ? <span className="text-xs text-accent-success font-medium">Completed</span>
                          : <span className="text-xs text-accent-warning font-medium">Pending</span>}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="flex items-center justify-between px-4 py-3 border-t border-bg-tertiary bg-bg-secondary">
                <p className="text-xs text-text-muted">
                  Page {taskPage} of {totalPages} · {allTasks.length} tasks
                </p>
                <div className="flex items-center gap-1">
                  <button
                    onClick={() => setTaskPage((p) => Math.max(1, p - 1))}
                    disabled={taskPage === 1}
                    className="p-1.5 rounded hover:bg-bg-tertiary disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                  >
                    <ChevronLeft className="w-4 h-4 text-text-secondary" />
                  </button>
                  {Array.from({ length: totalPages }, (_, i) => i + 1).map((p) => (
                    <button
                      key={p}
                      onClick={() => setTaskPage(p)}
                      className={`w-7 h-7 rounded text-xs font-medium transition-colors ${
                        p === taskPage
                          ? 'bg-accent-primary text-white'
                          : 'text-text-secondary hover:bg-bg-tertiary'
                      }`}
                    >
                      {p}
                    </button>
                  ))}
                  <button
                    onClick={() => setTaskPage((p) => Math.min(totalPages, p + 1))}
                    disabled={taskPage === totalPages}
                    className="p-1.5 rounded hover:bg-bg-tertiary disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                  >
                    <ChevronRight className="w-4 h-4 text-text-secondary" />
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Schedule Event Modal */}
      {isCreateOpen && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-bg-secondary rounded-xl p-6 w-full max-w-md shadow-xl">
            <h2 className="text-lg font-bold text-text-primary mb-4">Schedule Event</h2>
            <form onSubmit={handleCreateEvent} className="space-y-4">
              <div>
                <label className="text-sm font-medium text-text-primary block mb-1">Title *</label>
                <input className="input w-full" required value={eventForm.title} onChange={e => setEventForm(f => ({ ...f, title: e.target.value }))} />
              </div>
              <div>
                <label className="text-sm font-medium text-text-primary block mb-1">Start *</label>
                <input type="datetime-local" className="input w-full" required value={eventForm.start_time} onChange={e => setEventForm(f => ({ ...f, start_time: e.target.value }))} />
              </div>
              <div>
                <label className="text-sm font-medium text-text-primary block mb-1">End *</label>
                <input type="datetime-local" className="input w-full" required value={eventForm.end_time} onChange={e => setEventForm(f => ({ ...f, end_time: e.target.value }))} />
              </div>
              <div>
                <label className="text-sm font-medium text-text-primary block mb-1">Description</label>
                <textarea className="input w-full" rows={2} value={eventForm.description} onChange={e => setEventForm(f => ({ ...f, description: e.target.value }))} />
              </div>
              <div>
                <label className="text-sm font-medium text-text-primary block mb-1">Attendees (comma-separated emails)</label>
                <input className="input w-full" placeholder="alice@example.com, bob@example.com" value={eventForm.attendee_emails} onChange={e => setEventForm(f => ({ ...f, attendee_emails: e.target.value }))} />
              </div>
              <div className="flex gap-2 pt-2">
                <Button type="submit" variant="primary" disabled={creating}>{creating ? 'Saving…' : 'Create Event'}</Button>
                <Button type="button" variant="secondary" onClick={() => setIsCreateOpen(false)}>Cancel</Button>
              </div>
            </form>
          </div>
        </div>
      )}
    </main>
  )
}

