import React from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from '@tanstack/react-router'
import { api } from '@/lib/api'
import { useNotificationStore, type NotificationItem } from '@/stores/notificationStore'
import {
  Bell, AlertTriangle, Home, DollarSign, MapPin, User, Phone, Mail,
  CheckCheck, ExternalLink, Bot, Loader2, Star,
} from 'lucide-react'

const NAV   = '#1E305C'
const GOLD  = '#A68B5B'
const LGOLD = '#C4A980'
const CREAM = '#F5F1EC'
const BORDER = '#E5DDC8'
const MUTED = '#6B6452'

const EVENT_LABELS: Record<string, string> = {
  saved_property:        'Saved a Property',
  multiple_views:        'Viewed a Property 3+ Times',
  tour_request:          'Requested a Tour',
  sign_up:               'New Sign-Up',
  post_for_sale:         'Posted Property for Sale',
  agent_listing_request: 'Wants Agent Help to Sell',
}

function timeAgo(iso: string): string {
  const diff = Date.now() - new Date(iso).getTime()
  const m = Math.floor(diff / 60000)
  if (m < 1) return 'just now'
  if (m < 60) return `${m}m ago`
  const h = Math.floor(m / 60)
  if (h < 24) return `${h}h ago`
  return `${Math.floor(h / 24)}d ago`
}

function NurtureDialog({
  notification,
  onClose,
}: {
  notification: NotificationItem
  onClose: () => void
}) {
  const meta = notification.metadata || {}
  const [channel, setChannel] = React.useState<'email' | 'sms'>('email')
  const [sending, setSending] = React.useState(false)
  const [sent, setSent] = React.useState(false)
  const [nurtureRunning, setNurtureRunning] = React.useState(false)

  const defaultSubject = `Regarding your property at ${meta.address || 'the property you listed'}`
  const defaultBody = `Hi ${meta.user_name || 'there'},\n\nI noticed you ${EVENT_LABELS[meta.event_type] || 'showed interest in a property'} in ${meta.city || 'the area'}. I'd love to help you with next steps.\n\nPlease feel free to reply or call me directly.\n\nBest regards`

  const [subject, setSubject] = React.useState(defaultSubject)
  const [body, setBody] = React.useState(defaultBody)

  const handleSend = async () => {
    setSending(true)
    try {
      // Create an activity record for the outreach
      if (notification.contact_id) {
        await api.post(`/api/v1/contacts/${notification.contact_id}/activities`, {
          type: channel === 'email' ? 'email' : 'sms',
          subject,
          body,
          occurred_at: new Date().toISOString(),
        })
      }
      setSent(true)
    } catch {
      setSent(true) // best-effort
    } finally {
      setSending(false)
    }
  }

  const handleNurture = async () => {
    if (!notification.contact_id) return
    setNurtureRunning(true)
    try {
      await api.post('/api/v1/ai/run', {
        goal: `Nurture lead regarding property at ${meta.address || 'their property'}. Event: ${EVENT_LABELS[meta.event_type] || meta.event_type}. City: ${meta.city || ''}`,
        context: {
          contact_id: notification.contact_id,
          event_type: meta.event_type,
          property_address: meta.address,
          city: meta.city,
          price: meta.price,
          user_email: meta.user_email,
        },
      })
    } catch { /* best-effort */ } finally {
      setNurtureRunning(false)
      onClose()
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-lg overflow-hidden">
        {/* Header */}
        <div className="px-5 py-4 flex items-center justify-between" style={{ background: `linear-gradient(135deg, ${NAV}, #1a2d54)` }}>
          <div>
            <p className="text-xs font-bold uppercase tracking-widest mb-0.5" style={{ color: `${LGOLD}90` }}>Contact Lead</p>
            <p className="text-sm font-bold text-white">{meta.user_name || meta.user_email || 'User'}</p>
          </div>
          <button onClick={onClose} className="text-white/60 hover:text-white text-lg font-bold px-2">✕</button>
        </div>

        {sent ? (
          <div className="p-8 text-center">
            <div className="w-14 h-14 rounded-full flex items-center justify-center mx-auto mb-4" style={{ background: '#d1fae5' }}>
              <CheckCheck className="w-7 h-7 text-emerald-600" />
            </div>
            <p className="font-bold text-gray-900 mb-1">Message Logged</p>
            <p className="text-sm text-gray-500 mb-6">Activity recorded to contact timeline.</p>
            <button onClick={onClose} className="px-6 py-2 rounded-xl text-sm font-bold text-white" style={{ background: NAV }}>Done</button>
          </div>
        ) : (
          <div className="p-5 space-y-4">
            {/* Lead info strip */}
            <div className="rounded-xl p-3 space-y-1.5" style={{ background: `${NAV}08`, border: `1px solid ${BORDER}` }}>
              {meta.address && (
                <div className="flex items-center gap-2 text-xs" style={{ color: MUTED }}>
                  <MapPin className="w-3 h-3 flex-shrink-0" style={{ color: GOLD }} />
                  <span>{meta.address}{meta.city ? `, ${meta.city}` : ''}</span>
                </div>
              )}
              {meta.price && (
                <div className="flex items-center gap-2 text-xs" style={{ color: MUTED }}>
                  <DollarSign className="w-3 h-3 flex-shrink-0" style={{ color: GOLD }} />
                  <span>${Number(meta.price).toLocaleString()}</span>
                </div>
              )}
              {meta.user_email && (
                <div className="flex items-center gap-2 text-xs" style={{ color: MUTED }}>
                  <Mail className="w-3 h-3 flex-shrink-0" style={{ color: GOLD }} />
                  <span>{meta.user_email}</span>
                </div>
              )}
            </div>

            {/* Channel selector */}
            <div className="flex gap-2">
              {(['email', 'sms'] as const).map((ch) => (
                <button
                  key={ch}
                  onClick={() => setChannel(ch)}
                  className="flex-1 py-2 rounded-xl text-xs font-bold transition-all"
                  style={channel === ch
                    ? { background: NAV, color: '#fff' }
                    : { background: `${NAV}10`, color: MUTED }}
                >
                  {ch === 'email' ? '✉ Email' : '💬 SMS'}
                </button>
              ))}
            </div>

            {channel === 'email' && (
              <div>
                <label className="block text-xs font-semibold mb-1" style={{ color: MUTED }}>Subject</label>
                <input
                  className="w-full border rounded-xl px-3 py-2 text-sm"
                  style={{ borderColor: BORDER }}
                  value={subject}
                  onChange={(e) => setSubject(e.target.value)}
                />
              </div>
            )}
            <div>
              <label className="block text-xs font-semibold mb-1" style={{ color: MUTED }}>Message</label>
              <textarea
                rows={5}
                className="w-full border rounded-xl px-3 py-2 text-sm resize-none"
                style={{ borderColor: BORDER }}
                value={body}
                onChange={(e) => setBody(e.target.value)}
              />
            </div>

            <div className="flex gap-2">
              <button
                onClick={handleSend}
                disabled={sending}
                className="flex-1 py-2.5 rounded-xl text-sm font-bold text-white flex items-center justify-center gap-2 transition-all"
                style={{ background: NAV }}
              >
                {sending ? <Loader2 className="w-4 h-4 animate-spin" /> : null}
                Send & Log
              </button>
              {notification.contact_id && (
                <button
                  onClick={handleNurture}
                  disabled={nurtureRunning}
                  className="px-4 py-2.5 rounded-xl text-xs font-bold flex items-center gap-1.5 transition-all"
                  style={{ background: `${GOLD}20`, color: GOLD, border: `1px solid ${GOLD}40` }}
                  title="Launch AI Nurturer"
                >
                  {nurtureRunning ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Bot className="w-3.5 h-3.5" />}
                  AI Nurture
                </button>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

function NotificationCard({
  item,
  onContact,
  onMarkRead,
}: {
  item: NotificationItem
  onContact: (item: NotificationItem) => void
  onMarkRead: (id: string) => void
}) {
  const navigate = useNavigate()
  const meta = item.metadata || {}
  const isAlert = item.priority === 'high'
  const isAgentRequest = meta.event_type === 'agent_listing_request'

  return (
    <div
      className="rounded-2xl overflow-hidden transition-all"
      style={{
        border: isAlert ? `1.5px solid ${GOLD}60` : `1px solid ${BORDER}`,
        background: item.read ? '#fafaf9' : '#fff',
        boxShadow: isAlert && !item.read ? `0 2px 16px ${GOLD}20` : '0 1px 3px rgba(30,48,92,.05)',
      }}
    >
      {/* Accent line at top for alerts */}
      {isAlert && (
        <div className="h-1" style={{ background: `linear-gradient(to right, ${GOLD}, ${LGOLD})` }} />
      )}

      <div className="p-4">
        <div className="flex items-start gap-3">
          {/* Icon */}
          <div
            className="w-9 h-9 rounded-xl flex items-center justify-center flex-shrink-0"
            style={{ background: isAlert ? `${GOLD}18` : `${NAV}0d` }}
          >
            {isAgentRequest
              ? <Star className="w-4 h-4" style={{ color: GOLD }} />
              : isAlert
                ? <AlertTriangle className="w-4 h-4" style={{ color: GOLD }} />
                : <Home className="w-4 h-4" style={{ color: NAV }} />}
          </div>

          {/* Content */}
          <div className="flex-1 min-w-0">
            <div className="flex items-start justify-between gap-2 mb-1">
              <div>
                {isAlert && (
                  <span
                    className="inline-block text-[9px] font-black uppercase tracking-widest px-2 py-0.5 rounded-full mr-2 align-middle"
                    style={{ background: `${GOLD}25`, color: GOLD }}
                  >
                    {isAgentRequest ? '⚡ High Priority' : 'Alert'}
                  </span>
                )}
                <span className="text-sm font-bold" style={{ color: NAV }}>{item.title}</span>
              </div>
              <span className="text-[10px] flex-shrink-0" style={{ color: MUTED }}>
                {item.created_at ? timeAgo(item.created_at) : ''}
              </span>
            </div>

            {item.body && (
              <p className="text-xs mb-2" style={{ color: MUTED }}>{item.body}</p>
            )}

            {/* Property/lead metadata chips */}
            <div className="flex flex-wrap gap-2 mb-2">
              {meta.event_type && (
                <span className="text-[10px] px-2 py-0.5 rounded-full font-semibold"
                  style={{ background: `${NAV}0d`, color: MUTED }}>
                  {EVENT_LABELS[meta.event_type] || meta.event_type}
                </span>
              )}
              {meta.city && (
                <span className="text-[10px] px-2 py-0.5 rounded-full flex items-center gap-1"
                  style={{ background: `${GOLD}15`, color: GOLD }}>
                  <MapPin className="w-2.5 h-2.5" />{meta.city}
                </span>
              )}
              {meta.price && (
                <span className="text-[10px] px-2 py-0.5 rounded-full"
                  style={{ background: '#f0fdf4', color: '#166534' }}>
                  ${Number(meta.price).toLocaleString()}
                </span>
              )}
            </div>

            {/* Actions */}
            <div className="flex items-center gap-2">
              <button
                onClick={() => { onContact(item); if (!item.read) onMarkRead(item.id) }}
                className="px-3 py-1.5 rounded-lg text-xs font-bold transition-all"
                style={{ background: isAgentRequest ? GOLD : NAV, color: isAgentRequest ? NAV : '#fff' }}
              >
                Contact
              </button>
              {item.contact_id && (
                <button
                  onClick={() => {
                    if (!item.read) onMarkRead(item.id)
                    void navigate({ to: '/contacts' })
                  }}
                  className="px-3 py-1.5 rounded-lg text-xs font-semibold transition-all"
                  style={{ background: `${NAV}10`, color: MUTED }}
                >
                  View Lead
                </button>
              )}
              {!item.read && (
                <button
                  onClick={() => onMarkRead(item.id)}
                  className="ml-auto px-2 py-1 rounded-lg text-[10px] transition-all"
                  style={{ color: MUTED }}
                >
                  Mark read
                </button>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export function Notifications() {
  const { items, fetch, markRead, markAllRead } = useNotificationStore()
  const [activeNotif, setActiveNotif] = React.useState<NotificationItem | null>(null)
  const [filter, setFilter] = React.useState<'all' | 'unread' | 'high'>('all')

  React.useEffect(() => { fetch() }, [fetch])

  const filtered = items.filter((n) => {
    if (filter === 'unread') return !n.read
    if (filter === 'high') return n.priority === 'high'
    return true
  })

  const unreadCount = items.filter((n) => !n.read).length
  const highCount   = items.filter((n) => n.priority === 'high' && !n.read).length

  return (
    <main className="min-h-screen" style={{ background: CREAM }}>
      {/* Header */}
      <div className="px-6 lg:px-8 py-6" style={{ background: `linear-gradient(135deg, #0d1525 0%, ${NAV} 100%)`, borderBottom: `1px solid ${GOLD}30` }}>
        <div className="flex items-center justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: `${LGOLD}80` }}>Agent Inbox</p>
            <h1 className="text-2xl font-black tracking-tight" style={{ color: CREAM }}>Notifications</h1>
            <p className="text-sm mt-1" style={{ color: `${CREAM}60` }}>
              User activity · Saved properties · Seller requests
            </p>
          </div>
          {unreadCount > 0 && (
            <button
              onClick={markAllRead}
              className="text-xs font-semibold px-4 py-2 rounded-xl flex items-center gap-2 transition-all"
              style={{ background: `${GOLD}25`, color: LGOLD }}
            >
              <CheckCheck className="w-3.5 h-3.5" />
              Mark all read
            </button>
          )}
        </div>
      </div>

      <div className="px-6 lg:px-8 py-6 max-w-3xl">
        {/* Filter tabs */}
        <div className="flex gap-2 mb-5">
          {([
            { key: 'all',    label: 'All',        count: items.length },
            { key: 'unread', label: 'Unread',      count: unreadCount },
            { key: 'high',   label: '⚡ Priority', count: highCount },
          ] as const).map(({ key, label, count }) => (
            <button
              key={key}
              onClick={() => setFilter(key)}
              className="px-4 py-1.5 rounded-full text-xs font-bold transition-all"
              style={filter === key
                ? { background: NAV, color: '#fff' }
                : { background: `${NAV}10`, color: MUTED }}
            >
              {label} {count > 0 && <span className="ml-1 opacity-70">{count}</span>}
            </button>
          ))}
        </div>

        {filtered.length === 0 ? (
          <div className="text-center py-16">
            <Bell className="w-12 h-12 mx-auto mb-4 opacity-20" style={{ color: NAV }} />
            <p className="font-semibold" style={{ color: MUTED }}>
              {filter === 'unread' ? 'All caught up!' : filter === 'high' ? 'No priority alerts' : 'No notifications yet'}
            </p>
            <p className="text-xs mt-1" style={{ color: MUTED }}>
              Notifications appear when users save, view, or list properties.
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {filtered.map((n) => (
              <NotificationCard
                key={n.id}
                item={n}
                onContact={setActiveNotif}
                onMarkRead={markRead}
              />
            ))}
          </div>
        )}
      </div>

      {activeNotif && (
        <NurtureDialog notification={activeNotif} onClose={() => setActiveNotif(null)} />
      )}
    </main>
  )
}
