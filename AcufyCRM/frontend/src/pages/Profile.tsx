import React from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '@/lib/api'
import { useUserStore } from '@/stores/userStore'
import {
  ClipboardCheck, TrendingUp, MessageSquare, CalendarDays,
  Calendar, Phone, Mail, User, Shield,
} from 'lucide-react'

const TIMEZONES = [
  'UTC', 'America/New_York', 'America/Chicago', 'America/Denver', 'America/Los_Angeles',
  'America/Sao_Paulo', 'Europe/London', 'Europe/Paris', 'Europe/Berlin', 'Europe/Moscow',
  'Asia/Dubai', 'Asia/Kolkata', 'Asia/Singapore', 'Asia/Tokyo', 'Australia/Sydney',
]

export function Profile() {
  const user = useUserStore((s) => s.user)
  const setUser = useUserStore((s) => s.setUser)
  const queryClient = useQueryClient()

  const { data: me, isLoading } = useQuery<any>({
    queryKey: ['me'],
    queryFn: () => api.get('/api/v1/auth/me'),
  })

  const { data: integrations = [] } = useQuery<any[]>({
    queryKey: ['calendar-integrations'],
    queryFn: () =>
      api.get('/api/v1/calendar/integrations').then((r: any) => (Array.isArray(r) ? r : [])),
  })
  const isCalendarConnected = integrations.some((i: any) => i.provider === 'google')

  const [form, setForm] = React.useState({
    full_name: '',
    job_title: '',
    phone: '',
    preferred_channel: 'email',
    timezone: 'UTC',
    notify_approvals: true,
    notify_deals: true,
    notify_mentions: true,
    notify_calendar: true,
  })
  const [saved, setSaved] = React.useState(false)
  const [connecting, setConnecting] = React.useState(false)

  React.useEffect(() => {
    if (me) {
      setForm((f) => ({
        ...f,
        full_name:         me.name       ?? me.full_name   ?? user?.name ?? '',
        job_title:         me.job_title  ?? '',
        phone:             me.phone      ?? '',
        preferred_channel: me.preferred_channel ?? 'email',
        timezone:          me.timezone   ?? 'UTC',
        notify_approvals:  me.notify_approvals ?? true,
        notify_deals:      me.notify_deals     ?? true,
        notify_mentions:   me.notify_mentions  ?? true,
        notify_calendar:   me.notify_calendar  ?? true,
      }))
    }
  }, [me])

  const { mutate: save, isPending: saving } = useMutation({
    mutationFn: () =>
      api.patch('/api/v1/auth/me', {
        full_name:         form.full_name,
        job_title:         form.job_title,
        phone:             form.phone,
        preferred_channel: form.preferred_channel,
        timezone:          form.timezone,
        notify_approvals:  form.notify_approvals,
        notify_deals:      form.notify_deals,
        notify_mentions:   form.notify_mentions,
        notify_calendar:   form.notify_calendar,
      }),
    onSuccess: (data: any) => {
      setSaved(true)
      setTimeout(() => setSaved(false), 2500)
      queryClient.invalidateQueries({ queryKey: ['me'] })
      if (data?.name || data?.full_name) {
        setUser({ ...user!, name: data.name ?? data.full_name ?? user!.name })
      }
    },
    onError: (err) => console.error('Profile save error', err),
  })

  const handleConnectGoogle = async () => {
    setConnecting(true)
    try {
      const data: any = await api.get('/api/v1/calendar/auth/google')
      const authUrl: string = data?.url ?? data
      const popup = window.open(authUrl, 'google_calendar_auth', 'width=600,height=700,scrollbars=yes')
      const onMessage = (event: MessageEvent) => {
        const type = typeof event.data === 'string' ? event.data : event.data?.type
        if (type === 'google_calendar_connected' || type === 'google_calendar_error') {
          window.removeEventListener('message', onMessage)
          queryClient.invalidateQueries({ queryKey: ['calendar-integrations'] })
          setConnecting(false)
        }
      }
      window.addEventListener('message', onMessage)
      const poll = setInterval(() => {
        if (popup?.closed) {
          clearInterval(poll)
          window.removeEventListener('message', onMessage)
          queryClient.invalidateQueries({ queryKey: ['calendar-integrations'] })
          setConnecting(false)
        }
      }, 500)
    } catch { setConnecting(false) }
  }

  const handleDisconnectGoogle = async () => {
    if (!confirm('Disconnect Google Calendar?')) return
    await api.delete('/api/v1/calendar/integrations/google')
    queryClient.invalidateQueries({ queryKey: ['calendar-integrations'] })
  }

  const initials = (form.full_name || user?.name || 'U')
    .split(' ').map((n) => n[0]).slice(0, 2).join('').toUpperCase()

  if (isLoading) {
    return (
      <main className="p-8 bg-bg-primary min-h-screen">
        <p className="text-text-muted">Loading…</p>
      </main>
    )
  }

  return (
    <main className="p-8 bg-bg-primary min-h-screen">
      <h1 className="text-3xl font-bold text-text-primary mb-8">Profile</h1>

      <div className="max-w-xl space-y-6">
        {/* Avatar + identity (read-only from Auth0) */}
        <div className="card p-6 flex items-center gap-5">
          <div className="w-16 h-16 rounded-full bg-accent-primary flex items-center justify-center text-white text-2xl font-bold flex-shrink-0">
            {initials}
          </div>
          <div>
            <p className="text-xl font-bold text-text-primary">{form.full_name || user?.name || '—'}</p>
            <p className="text-text-secondary text-sm">{user?.email ?? me?.email ?? '—'}</p>
            <span className="inline-block mt-1 text-xs font-medium bg-accent-primary/15 text-accent-primary px-2 py-0.5 rounded-full capitalize">
              {user?.role ?? me?.role ?? '—'}
            </span>
            <p className="text-xs text-text-muted mt-1 flex items-center gap-1">
              <Shield size={10} />
              Email managed by Auth0 — change via your Auth0 account.
            </p>
          </div>
        </div>

        {/* Personal details */}
        <div className="card p-6 space-y-4">
          <h2 className="text-lg font-semibold text-text-primary mb-2">Personal Details</h2>

          <div>
            <label className="text-sm font-medium text-text-primary block mb-1">Full Name</label>
            <input
              className="input w-full"
              value={form.full_name}
              onChange={(e) => setForm((f) => ({ ...f, full_name: e.target.value }))}
              placeholder="Your full name"
            />
          </div>

          <div>
            <label className="text-sm font-medium text-text-primary block mb-1">Job Title</label>
            <input
              className="input w-full"
              value={form.job_title}
              onChange={(e) => setForm((f) => ({ ...f, job_title: e.target.value }))}
              placeholder="e.g. Account Executive"
            />
          </div>

          <div>
            <label className="text-sm font-medium text-text-primary block mb-1">Timezone</label>
            <select
              className="input w-full"
              value={form.timezone}
              onChange={(e) => setForm((f) => ({ ...f, timezone: e.target.value }))}
            >
              {TIMEZONES.map((tz) => (
                <option key={tz} value={tz}>{tz}</option>
              ))}
            </select>
          </div>
        </div>

        {/* Contact info */}
        <div className="card p-6 space-y-4">
          <h2 className="text-lg font-semibold text-text-primary mb-2">Contact Info</h2>

          <div>
            <label className="text-sm font-medium text-text-primary block mb-1">Phone Number</label>
            <div className="relative">
              <Phone size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted" />
              <input
                className="input w-full pl-9"
                type="tel"
                value={form.phone}
                onChange={(e) => setForm((f) => ({ ...f, phone: e.target.value }))}
                placeholder="+1 (555) 000-0000"
              />
            </div>
            <p className="text-xs text-text-muted mt-1">Used by Twilio for SMS approvals and alerts.</p>
          </div>

          <div>
            <label className="text-sm font-medium text-text-primary block mb-1">Preferred Contact Channel</label>
            <select
              className="input w-full"
              value={form.preferred_channel}
              onChange={(e) => setForm((f) => ({ ...f, preferred_channel: e.target.value }))}
            >
              <option value="email">Email (SendGrid)</option>
              <option value="sms">SMS (Twilio)</option>
              <option value="both">Both Email & SMS</option>
            </select>
          </div>
        </div>

        {/* Notification preferences */}
        <div className="card p-6 space-y-3">
          <h2 className="text-lg font-semibold text-text-primary mb-2">Notification Preferences</h2>
          {(
            [
              { key: 'notify_approvals', label: 'Approval queue events',                  Icon: ClipboardCheck },
              { key: 'notify_deals',     label: 'Stalled deal flags from DealOrchestrator', Icon: TrendingUp    },
              { key: 'notify_mentions',  label: 'Direct mentions',                          Icon: MessageSquare },
              { key: 'notify_calendar',  label: 'Calendar reminders',                       Icon: CalendarDays  },
            ] as { key: keyof typeof form; label: string; Icon: typeof ClipboardCheck }[]
          ).map(({ key, label, Icon }) => (
            <label key={key} className="flex items-center gap-3 cursor-pointer group">
              <input
                type="checkbox"
                checked={!!form[key]}
                onChange={(e) => setForm((f) => ({ ...f, [key]: e.target.checked }))}
                className="w-4 h-4 rounded accent-accent-primary"
              />
              <Icon size={14} className="text-text-muted group-hover:text-accent-primary transition-colors flex-shrink-0" />
              <span className="text-sm text-text-primary">{label}</span>
            </label>
          ))}
        </div>

        {/* Integrations */}
        <div className="card p-6 space-y-4">
          <h2 className="text-lg font-semibold text-text-primary mb-2">Connected Integrations</h2>

          {/* Google Calendar */}
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-lg bg-bg-tertiary flex items-center justify-center">
                <Calendar size={16} className="text-text-secondary" />
              </div>
              <div>
                <p className="font-medium text-text-primary text-sm">Google Calendar</p>
                <p className={`text-xs mt-0.5 ${isCalendarConnected ? 'text-accent-success' : 'text-text-muted'}`}>
                  {isCalendarConnected ? 'Connected' : 'Not connected'}
                </p>
              </div>
            </div>
            {isCalendarConnected ? (
              <button className="text-xs text-accent-danger hover:underline" onClick={handleDisconnectGoogle}>
                Disconnect
              </button>
            ) : (
              <button
                className="btn-secondary text-xs"
                disabled={connecting}
                onClick={handleConnectGoogle}
              >
                {connecting ? 'Connecting…' : 'Connect'}
              </button>
            )}
          </div>

          {/* Gmail */}
          <div className="flex items-center justify-between border-t border-bg-tertiary pt-4">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-lg bg-bg-tertiary flex items-center justify-center">
                <Mail size={16} className="text-text-secondary" />
              </div>
              <div>
                <p className="font-medium text-text-primary text-sm">Gmail</p>
                <p className="text-xs mt-0.5 text-text-muted">Not connected</p>
              </div>
            </div>
            <button className="btn-secondary text-xs">Connect</button>
          </div>

          {/* Account info */}
          <div className="border-t border-bg-tertiary pt-4 grid grid-cols-2 gap-3 text-xs text-text-muted">
            <div>
              <div className="flex items-center gap-1 mb-0.5">
                <User size={10} />
                <span className="font-medium">User ID</span>
              </div>
              <p className="font-mono break-all text-text-secondary">{me?.user_id ?? user?.id ?? '—'}</p>
            </div>
            <div>
              <p className="font-medium mb-0.5">Team ID</p>
              <p className="font-mono break-all text-text-secondary">{me?.team_id ?? '—'}</p>
            </div>
            <div>
              <p className="font-medium mb-0.5">Auth Provider</p>
              <p className="text-text-secondary">{me?.sub?.split('|')[0] ?? 'auth0'}</p>
            </div>
          </div>
        </div>

        {/* Save */}
        <div className="flex items-center gap-3">
          <button className="btn-primary" disabled={saving} onClick={() => save()}>
            {saving ? 'Saving…' : 'Save Changes'}
          </button>
          {saved && (
            <span className="text-sm text-accent-success font-medium">Saved</span>
          )}
        </div>
      </div>
    </main>
  )
}
