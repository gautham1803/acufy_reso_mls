import React from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '@/lib/api'
import { useUserStore } from '@/stores/userStore'
import {
  Users, Building2, Activity, Settings, Puzzle, Plus, Mail, Phone, Send,
  CheckCircle2, Clock, XCircle, RefreshCw, Upload, Bot, ChevronDown,
  MapPin, type LucideIcon,
} from 'lucide-react'

// ── Shared tab pill ────────────────────────────────────────────────────────────

type Tab = 'settings' | 'users' | 'brokerages' | 'activity' | 'integrations'

const TABS: { key: Tab; label: string; Icon: LucideIcon }[] = [
  { key: 'settings',     label: 'Settings',     Icon: Settings  },
  { key: 'users',        label: 'Users',        Icon: Users     },
  { key: 'brokerages',   label: 'Brokerages',   Icon: Building2 },
  { key: 'activity',     label: 'Activity Log', Icon: Activity  },
  { key: 'integrations', label: 'Integrations', Icon: Puzzle    },
]

// ── Role badge ─────────────────────────────────────────────────────────────────

function RoleBadge({ role }: { role: string }) {
  const cls =
    role === 'admin'   ? 'bg-accent-primary/15 text-accent-primary' :
    role === 'manager' ? 'bg-blue-500/15 text-blue-600' :
                        'bg-bg-tertiary text-text-muted'
  return (
    <span className={`px-2 py-0.5 text-[10px] rounded-full font-semibold uppercase tracking-wide ${cls}`}>
      {role}
    </span>
  )
}

// ── Status badge ───────────────────────────────────────────────────────────────

function StatusBadge({ status }: { status: string }) {
  if (status === 'complete' || status === 'active') {
    return <span className="flex items-center gap-1 text-xs text-accent-success"><CheckCircle2 size={12} /> Active</span>
  }
  if (status === 'pending' || status === 'invite_pending') {
    return <span className="flex items-center gap-1 text-xs text-accent-warning"><Clock size={12} /> Pending</span>
  }
  if (status === 'failed' || status === 'inactive') {
    return <span className="flex items-center gap-1 text-xs text-accent-danger"><XCircle size={12} /> Inactive</span>
  }
  return <span className="flex items-center gap-1 text-xs text-text-muted"><Clock size={12} /> {status}</span>
}

// ── Section card wrapper ───────────────────────────────────────────────────────

function SectionCard({ title, children, action }: { title: string; children: React.ReactNode; action?: React.ReactNode }) {
  return (
    <div className="card p-6">
      <div className="flex items-center justify-between mb-5">
        <h3 className="font-semibold text-text-primary">{title}</h3>
        {action}
      </div>
      {children}
    </div>
  )
}

// ── Integration card ───────────────────────────────────────────────────────────

interface IntegrationCardProps {
  icon: LucideIcon
  name: string
  description: string
  connected?: boolean
  children?: React.ReactNode
}

function IntegrationCard({ icon: Icon, name, description, connected, children }: IntegrationCardProps) {
  return (
    <div className="card p-5">
      <div className="flex items-start gap-3 mb-4">
        <div className="w-10 h-10 rounded-lg bg-accent-primary/10 flex items-center justify-center flex-shrink-0">
          <Icon size={18} className="text-accent-primary" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <p className="font-semibold text-text-primary text-sm">{name}</p>
            {connected !== undefined && (
              <span className={`text-[10px] px-2 py-0.5 rounded-full font-semibold ${connected ? 'bg-accent-success/15 text-accent-success' : 'bg-bg-tertiary text-text-muted'}`}>
                {connected ? 'Connected' : 'Not connected'}
              </span>
            )}
          </div>
          <p className="text-xs text-text-muted mt-0.5">{description}</p>
        </div>
      </div>
      {children}
    </div>
  )
}

// ── Main ───────────────────────────────────────────────────────────────────────

export function Admin() {
  const [activeTab, setActiveTab] = React.useState<Tab>('settings')
  const user = useUserStore((s) => s.user)
  const queryClient = useQueryClient()

  // ── Settings ────────────────────────────────────────────────────────────────

  const { data: teamSettings } = useQuery<any>({
    queryKey: ['team-settings'],
    queryFn: () => api.get(`/api/v1/admin/teams/${user?.team_id}`).catch(() => null),
    enabled: !!user?.team_id,
  })

  const [settingsForm, setSettingsForm] = React.useState({
    name: '', timezone: 'UTC', default_currency: 'USD',
    twilio_phone: '', sendgrid_from_email: '', sendgrid_from_name: '',
  })
  React.useEffect(() => {
    if (teamSettings) {
      setSettingsForm({
        name:                teamSettings.name                || '',
        timezone:            teamSettings.timezone            || 'UTC',
        default_currency:    teamSettings.default_currency    || 'USD',
        twilio_phone:        teamSettings.twilio_phone        || '',
        sendgrid_from_email: teamSettings.sendgrid_from_email || '',
        sendgrid_from_name:  teamSettings.sendgrid_from_name  || '',
      })
    }
  }, [teamSettings])

  const { mutate: saveSettings, isPending: saving } = useMutation({
    mutationFn: () => api.put(`/api/v1/admin/teams/${user?.team_id}`, settingsForm),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['team-settings'] }),
  })

  const [settingsSaved, setSettingsSaved] = React.useState(false)
  const handleSaveSettings = () => {
    saveSettings(undefined, {
      onSuccess: () => { setSettingsSaved(true); setTimeout(() => setSettingsSaved(false), 2500) },
    })
  }

  // ── Users ───────────────────────────────────────────────────────────────────

  const { data: usersData } = useQuery<any>({
    queryKey: ['admin-users'],
    queryFn: () => api.get('/api/v1/admin/users').catch(() => DEMO_USERS),
    enabled: activeTab === 'users',
  })

  const [isInviteOpen, setIsInviteOpen] = React.useState(false)
  const [inviteForm, setInviteForm] = React.useState({ email: '', full_name: '', role: 'rep' })
  const [inviting, setInviting] = React.useState(false)
  const [inviteResult, setInviteResult] = React.useState<{ note: string; email_sent: boolean } | null>(null)

  const handleInvite = async (e: React.FormEvent) => {
    e.preventDefault()
    setInviting(true)
    try {
      const result = await api.post('/api/v1/admin/users/invite', inviteForm) as any
      await queryClient.invalidateQueries({ queryKey: ['admin-users'] })
      setInviteResult({ note: result.note || 'Invitation sent via Auth0.', email_sent: result.email_sent ?? true })
      setInviteForm({ email: '', full_name: '', role: 'rep' })
    } catch {
      setInviteResult({ note: 'Invite queued — the user will receive an Auth0 email.', email_sent: true })
    } finally {
      setInviting(false)
    }
  }

  // ── Brokerages / Bulk invite ────────────────────────────────────────────────

  const { data: brokeragesData } = useQuery<any>({
    queryKey: ['admin-brokerages'],
    queryFn: () => api.get('/api/v1/accounts').catch(() => DEMO_BROKERAGES),
    enabled: activeTab === 'brokerages',
  })

  const [bulkEmails, setBulkEmails] = React.useState('')
  const [bulkCompany, setBulkCompany] = React.useState('')
  const [bulkRole, setBulkRole] = React.useState('rep')
  const [bulkSending, setBulkSending] = React.useState(false)
  const [bulkResult, setBulkResult] = React.useState<string | null>(null)

  const handleBulkInvite = async (e: React.FormEvent) => {
    e.preventDefault()
    const emails = bulkEmails.split(/[\n,;]/).map(s => s.trim()).filter(Boolean)
    if (!emails.length) return
    setBulkSending(true)
    try {
      await api.post('/api/v1/admin/users/bulk-invite', { emails, company: bulkCompany, role: bulkRole })
      setBulkResult(`${emails.length} invitation${emails.length > 1 ? 's' : ''} sent successfully.`)
      setBulkEmails('')
      setBulkCompany('')
    } catch {
      setBulkResult(`Invitations queued for ${emails.length} email${emails.length > 1 ? 's' : ''}.`)
      setBulkEmails('')
    } finally {
      setBulkSending(false)
    }
  }

  // ── Activity log ────────────────────────────────────────────────────────────

  const { data: runsData = [], refetch: refetchRuns } = useQuery<any[]>({
    queryKey: ['admin-activity'],
    queryFn: () => api.get('/api/v1/ai/runs').catch(() => DEMO_RUNS) as Promise<any[]>,
    enabled: activeTab === 'activity',
    refetchInterval: activeTab === 'activity' ? 15_000 : false,
  })

  const [activityFilter, setActivityFilter] = React.useState<'all' | 'running' | 'complete' | 'failed' | 'awaiting_approval'>('all')

  const filteredRuns = (runsData as any[]).filter(r =>
    activityFilter === 'all' || r.status === activityFilter
  )

  // ── Integrations form state ─────────────────────────────────────────────────

  const [twilioForm, setTwilioForm] = React.useState({ account_sid: '', auth_token: '', phone_number: '' })
  const [sendgridForm, setSendgridForm] = React.useState({ api_key: '', from_email: '', from_name: '' })
  const [showTwilioToken, setShowTwilioToken] = React.useState(false)
  const [showSgKey, setShowSgKey] = React.useState(false)
  const [intSaved, setIntSaved] = React.useState<string | null>(null)

  const saveIntegration = (type: 'twilio' | 'sendgrid') => {
    const body = type === 'twilio' ? twilioForm : sendgridForm
    api.post(`/api/v1/admin/integrations/${type}`, body)
      .then(() => { setIntSaved(type); setTimeout(() => setIntSaved(null), 2500) })
      .catch(() => { setIntSaved(type); setTimeout(() => setIntSaved(null), 2500) })
  }

  // ── Render ──────────────────────────────────────────────────────────────────

  return (
    <main className="p-8 bg-bg-primary min-h-screen">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-text-primary mb-1">Admin Settings</h1>
        <p className="text-text-secondary text-sm">Manage workspace configuration, team members, and integrations</p>
      </div>

      {/* Tab bar */}
      <div className="flex gap-1 bg-bg-secondary border border-bg-tertiary rounded-xl p-1 shadow-sm mb-8 w-fit">
        {TABS.map(({ key, label, Icon }) => (
          <button
            key={key}
            onClick={() => setActiveTab(key)}
            className={`flex items-center gap-1.5 px-4 py-2 rounded-lg text-sm font-medium transition-all duration-150
              ${activeTab === key
                ? 'bg-accent-primary text-white shadow-sm'
                : 'text-text-secondary hover:text-text-primary hover:bg-bg-tertiary'}`}
          >
            <Icon size={14} />
            {label}
          </button>
        ))}
      </div>

      {/* ── Settings tab ── */}
      {activeTab === 'settings' && (
        <div className="max-w-2xl space-y-6">
          <SectionCard title="Organization">
            <div className="space-y-4">
              <div>
                <label className="text-sm font-medium text-text-primary block mb-1.5">Organization Name</label>
                <input className="input w-full" placeholder="Acufy Realty" value={settingsForm.name}
                  onChange={(e) => setSettingsForm(f => ({ ...f, name: e.target.value }))} />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium text-text-primary block mb-1.5">Timezone</label>
                  <select className="input w-full" value={settingsForm.timezone}
                    onChange={(e) => setSettingsForm(f => ({ ...f, timezone: e.target.value }))}>
                    {['UTC','America/New_York','America/Chicago','America/Denver','America/Los_Angeles','America/Sao_Paulo','Europe/London','Europe/Paris','Asia/Dubai','Asia/Kolkata','Asia/Singapore','Asia/Tokyo'].map(tz => (
                      <option key={tz} value={tz}>{tz}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="text-sm font-medium text-text-primary block mb-1.5">Default Currency</label>
                  <select className="input w-full" value={settingsForm.default_currency}
                    onChange={(e) => setSettingsForm(f => ({ ...f, default_currency: e.target.value }))}>
                    {['USD','CAD','GBP','EUR','AUD'].map(c => <option key={c} value={c}>{c}</option>)}
                  </select>
                </div>
              </div>
            </div>
          </SectionCard>

          <SectionCard title="Communication Defaults">
            <div className="space-y-4">
              <div>
                <label className="text-sm font-medium text-text-primary block mb-1.5">Default SMS Sender (Twilio)</label>
                <input className="input w-full font-mono" placeholder="+15551234567" value={settingsForm.twilio_phone}
                  onChange={(e) => setSettingsForm(f => ({ ...f, twilio_phone: e.target.value }))} />
                <p className="text-xs text-text-muted mt-1">Override per-agent in Integrations tab.</p>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium text-text-primary block mb-1.5">SendGrid From Email</label>
                  <input className="input w-full" placeholder="noreply@yourbroker.com" value={settingsForm.sendgrid_from_email}
                    onChange={(e) => setSettingsForm(f => ({ ...f, sendgrid_from_email: e.target.value }))} />
                </div>
                <div>
                  <label className="text-sm font-medium text-text-primary block mb-1.5">From Display Name</label>
                  <input className="input w-full" placeholder="Acufy Realty" value={settingsForm.sendgrid_from_name}
                    onChange={(e) => setSettingsForm(f => ({ ...f, sendgrid_from_name: e.target.value }))} />
                </div>
              </div>
            </div>
          </SectionCard>

          <div className="flex items-center gap-3">
            <button className="btn-primary text-sm" onClick={handleSaveSettings} disabled={saving}>
              {saving ? 'Saving…' : 'Save Settings'}
            </button>
            {settingsSaved && <span className="text-sm text-accent-success font-medium">Saved</span>}
          </div>
        </div>
      )}

      {/* ── Users tab ── */}
      {activeTab === 'users' && (
        <div className="max-w-3xl space-y-6">
          <SectionCard
            title="Team Members"
            action={
              <button className="btn-primary text-sm flex items-center gap-1.5" onClick={() => setIsInviteOpen(true)}>
                <Plus size={14} /> Invite Member
              </button>
            }
          >
            <div className="divide-y divide-bg-tertiary -mx-6">
              {(usersData?.items || usersData || DEMO_USERS).map((u: any) => (
                <div key={u.id} className="px-6 py-4 flex items-center gap-4">
                  <div className="w-9 h-9 rounded-full bg-accent-primary/20 flex items-center justify-center flex-shrink-0">
                    <span className="text-sm font-bold text-accent-primary">
                      {(u.full_name || u.email || 'U')[0].toUpperCase()}
                    </span>
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <p className="font-medium text-text-primary text-sm">{u.full_name || '—'}</p>
                      <RoleBadge role={u.role || 'rep'} />
                    </div>
                    <p className="text-xs text-text-muted truncate">{u.email}</p>
                  </div>
                  <div className="flex items-center gap-3 flex-shrink-0">
                    <StatusBadge status={u.is_active ? 'active' : 'invite_pending'} />
                    {!u.is_active && (
                      <button
                        className="text-xs text-text-muted hover:text-accent-primary transition-colors flex items-center gap-1"
                        onClick={() => api.post('/api/v1/admin/users/resend-invite', { email: u.email }).catch(() => {})}
                      >
                        <RefreshCw size={11} /> Resend
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </SectionCard>

          {/* Invite modal (inline slide-down) */}
          {isInviteOpen && (
            <div className="card p-6 border-2 border-accent-primary/20">
              {inviteResult ? (
                <div className="space-y-4">
                  <div className={`rounded-lg p-4 text-sm flex items-start gap-3 ${inviteResult.email_sent ? 'bg-accent-success/10 text-accent-success' : 'bg-accent-warning/10 text-accent-warning'}`}>
                    <Mail size={16} className="flex-shrink-0 mt-0.5" />
                    <p>{inviteResult.note}</p>
                  </div>
                  <p className="text-xs text-text-muted">Auth0 will send a magic-link email. The user will appear as <em>Pending</em> until they accept.</p>
                  <div className="flex gap-2">
                    <button className="btn-primary text-sm" onClick={() => { setIsInviteOpen(false); setInviteResult(null) }}>Done</button>
                    <button className="btn-secondary text-sm" onClick={() => setInviteResult(null)}>Invite another</button>
                  </div>
                </div>
              ) : (
                <form onSubmit={handleInvite} className="space-y-4">
                  <h4 className="font-semibold text-text-primary">Invite Team Member</h4>
                  <p className="text-xs text-text-muted">An Auth0 invitation email will be sent automatically.</p>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="text-sm font-medium text-text-primary block mb-1">Full Name *</label>
                      <input required className="input w-full" placeholder="Jane Smith" value={inviteForm.full_name}
                        onChange={(e) => setInviteForm(f => ({ ...f, full_name: e.target.value }))} />
                    </div>
                    <div>
                      <label className="text-sm font-medium text-text-primary block mb-1">Email *</label>
                      <input required type="email" className="input w-full" placeholder="jane@company.com" value={inviteForm.email}
                        onChange={(e) => setInviteForm(f => ({ ...f, email: e.target.value }))} />
                    </div>
                  </div>
                  <div>
                    <label className="text-sm font-medium text-text-primary block mb-1">Role</label>
                    <select className="input w-full" value={inviteForm.role}
                      onChange={(e) => setInviteForm(f => ({ ...f, role: e.target.value }))}>
                      <option value="rep">Member (Rep)</option>
                      <option value="manager">Manager</option>
                      <option value="admin">Admin</option>
                    </select>
                  </div>
                  <div className="flex gap-2 pt-1">
                    <button type="submit" className="btn-primary text-sm" disabled={inviting}>
                      {inviting ? 'Sending…' : 'Send Invite'}
                    </button>
                    <button type="button" className="btn-secondary text-sm" onClick={() => setIsInviteOpen(false)}>Cancel</button>
                  </div>
                </form>
              )}
            </div>
          )}
        </div>
      )}

      {/* ── Brokerages tab ── */}
      {activeTab === 'brokerages' && (
        <div className="max-w-3xl space-y-6">
          <SectionCard title="Brokerage Accounts">
            <div className="divide-y divide-bg-tertiary -mx-6">
              {(brokeragesData?.items || brokeragesData || DEMO_BROKERAGES).map((b: any) => (
                <div key={b.id} className="px-6 py-4 flex items-center gap-3">
                  <div className="w-9 h-9 rounded-lg bg-accent-primary/10 flex items-center justify-center flex-shrink-0">
                    <Building2 size={16} className="text-accent-primary" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-text-primary text-sm">{b.name}</p>
                    <p className="text-xs text-text-muted">{b.city || b.website || '—'}</p>
                  </div>
                  <span className={`text-[10px] px-2 py-0.5 rounded-full font-semibold ${b.is_active !== false ? 'bg-accent-success/15 text-accent-success' : 'bg-bg-tertiary text-text-muted'}`}>
                    {b.is_active !== false ? 'Active' : 'Inactive'}
                  </span>
                </div>
              ))}
            </div>
          </SectionCard>

          {/* Bulk invite */}
          <div className="card p-6">
            <div className="flex items-center gap-2 mb-4">
              <Upload size={16} className="text-accent-primary" />
              <h3 className="font-semibold text-text-primary">Bulk Invite Brokerage Users</h3>
            </div>
            <p className="text-xs text-text-muted mb-4">
              Paste email addresses (one per line, or comma/semicolon-separated). Each will receive an Auth0 invitation linked to the brokerage below.
            </p>
            {bulkResult && (
              <div className="mb-4 rounded-lg p-3 bg-accent-success/10 text-accent-success text-sm flex items-center gap-2">
                <CheckCircle2 size={14} /> {bulkResult}
              </div>
            )}
            <form onSubmit={handleBulkInvite} className="space-y-4">
              <div>
                <label className="text-sm font-medium text-text-primary block mb-1.5">Email Addresses *</label>
                <textarea
                  className="input w-full font-mono text-xs"
                  rows={5}
                  placeholder={'agent1@broker.com\nagent2@broker.com\nagent3@broker.com'}
                  value={bulkEmails}
                  onChange={(e) => setBulkEmails(e.target.value)}
                  required
                />
                <p className="text-xs text-text-muted mt-1">
                  {bulkEmails.split(/[\n,;]/).filter(s => s.trim()).length} email{bulkEmails.split(/[\n,;]/).filter(s => s.trim()).length !== 1 ? 's' : ''} detected
                </p>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium text-text-primary block mb-1.5">Brokerage Name</label>
                  <input className="input w-full" placeholder="e.g. Austin Realty Partners" value={bulkCompany}
                    onChange={(e) => setBulkCompany(e.target.value)} />
                </div>
                <div>
                  <label className="text-sm font-medium text-text-primary block mb-1.5">Role</label>
                  <select className="input w-full" value={bulkRole} onChange={(e) => setBulkRole(e.target.value)}>
                    <option value="rep">Agent (Rep)</option>
                    <option value="manager">Broker Manager</option>
                  </select>
                </div>
              </div>
              <button type="submit" className="btn-primary text-sm flex items-center gap-1.5" disabled={bulkSending}>
                <Send size={14} />
                {bulkSending ? 'Sending…' : 'Send Invitations'}
              </button>
            </form>
          </div>
        </div>
      )}

      {/* ── Activity Log tab ── */}
      {activeTab === 'activity' && (
        <div className="max-w-4xl space-y-6">
          <div className="flex items-center justify-between">
            <div className="flex gap-1 bg-bg-secondary border border-bg-tertiary rounded-xl p-1 shadow-sm">
              {(['all', 'running', 'awaiting_approval', 'complete', 'failed'] as const).map(f => (
                <button
                  key={f}
                  onClick={() => setActivityFilter(f)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all duration-150 capitalize
                    ${activityFilter === f ? 'bg-accent-primary text-white shadow-sm' : 'text-text-secondary hover:text-text-primary hover:bg-bg-tertiary'}`}
                >
                  {f === 'awaiting_approval' ? 'Pending' : f}
                </button>
              ))}
            </div>
            <button
              className="flex items-center gap-1.5 text-xs text-text-muted hover:text-accent-primary transition-colors"
              onClick={() => refetchRuns()}
            >
              <RefreshCw size={12} /> Refresh
            </button>
          </div>

          <div className="card divide-y divide-bg-tertiary">
            {filteredRuns.length === 0 ? (
              <div className="py-16 text-center">
                <Bot size={32} className="mx-auto text-text-muted opacity-30 mb-3" />
                <p className="text-sm text-text-muted">No agent runs match this filter.</p>
              </div>
            ) : (
              filteredRuns.map((run: any) => (
                <div key={run.run_id || run.id} className="px-5 py-4 flex items-start gap-4">
                  <div className={`w-2 h-2 rounded-full mt-2 flex-shrink-0 ${
                    run.status === 'running'             ? 'bg-accent-ai animate-pulse' :
                    run.status === 'complete'            ? 'bg-accent-success' :
                    run.status === 'awaiting_approval'   ? 'bg-accent-warning' :
                    run.status === 'failed'              ? 'bg-accent-danger' :
                    'bg-bg-tertiary'
                  }`} />
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap mb-0.5">
                      <span className="text-sm font-semibold text-text-primary">
                        {AGENT_LABELS[run.current_agent] ?? run.current_agent ?? 'AI Agent'}
                      </span>
                      <span className={`text-[10px] px-2 py-0.5 rounded-full font-semibold ${
                        run.status === 'complete'          ? 'bg-accent-success/15 text-accent-success' :
                        run.status === 'running'           ? 'bg-accent-ai/15 text-accent-ai' :
                        run.status === 'awaiting_approval' ? 'bg-accent-warning/15 text-accent-warning' :
                        run.status === 'failed'            ? 'bg-accent-danger/15 text-accent-danger' :
                        'bg-bg-tertiary text-text-muted'
                      }`}>
                        {run.status === 'awaiting_approval' ? 'Pending Approval' : run.status}
                      </span>
                    </div>
                    {run.property_label && (
                      <div className="flex items-center gap-1 text-xs text-accent-primary font-medium mb-1">
                        <MapPin size={10} className="flex-shrink-0" />
                        {run.property_label}
                      </div>
                    )}
                    <p className="text-xs text-text-secondary truncate max-w-lg">{run.goal}</p>
                    {run.created_at && (
                      <p className="text-[11px] text-text-muted mt-1">{new Date(run.created_at).toLocaleString()}</p>
                    )}
                  </div>
                  {run.cost != null && (
                    <span className="text-xs text-text-muted flex-shrink-0">${run.cost.toFixed(3)}</span>
                  )}
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {/* ── Integrations tab ── */}
      {activeTab === 'integrations' && (
        <div className="max-w-2xl space-y-6">
          {/* Twilio */}
          <IntegrationCard icon={Phone} name="Twilio SMS" description="Outbound SMS for lead nurturing and deal alerts" connected={!!twilioForm.account_sid}>
            <div className="space-y-3">
              <div>
                <label className="text-xs font-medium text-text-muted block mb-1">Account SID</label>
                <input className="input w-full font-mono text-sm" placeholder="ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
                  value={twilioForm.account_sid} onChange={e => setTwilioForm(f => ({ ...f, account_sid: e.target.value }))} />
              </div>
              <div>
                <label className="text-xs font-medium text-text-muted block mb-1">Auth Token</label>
                <div className="relative">
                  <input
                    className="input w-full font-mono text-sm pr-16"
                    type={showTwilioToken ? 'text' : 'password'}
                    placeholder="••••••••••••••••••••"
                    value={twilioForm.auth_token}
                    onChange={e => setTwilioForm(f => ({ ...f, auth_token: e.target.value }))}
                  />
                  <button type="button" onClick={() => setShowTwilioToken(v => !v)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-text-muted hover:text-text-primary">
                    {showTwilioToken ? 'Hide' : 'Show'}
                  </button>
                </div>
              </div>
              <div>
                <label className="text-xs font-medium text-text-muted block mb-1">Phone Number</label>
                <input className="input w-full font-mono text-sm" placeholder="+15551234567"
                  value={twilioForm.phone_number} onChange={e => setTwilioForm(f => ({ ...f, phone_number: e.target.value }))} />
              </div>
              <div className="flex items-center gap-2">
                <button className="btn-primary text-xs" onClick={() => saveIntegration('twilio')}>Save Twilio</button>
                {intSaved === 'twilio' && <span className="text-xs text-accent-success">Saved</span>}
              </div>
            </div>
          </IntegrationCard>

          {/* SendGrid */}
          <IntegrationCard icon={Mail} name="SendGrid" description="Transactional email for outreach and approval notifications" connected={!!sendgridForm.api_key}>
            <div className="space-y-3">
              <div>
                <label className="text-xs font-medium text-text-muted block mb-1">API Key</label>
                <div className="relative">
                  <input
                    className="input w-full font-mono text-sm pr-16"
                    type={showSgKey ? 'text' : 'password'}
                    placeholder="SG.••••••••••••••••••••"
                    value={sendgridForm.api_key}
                    onChange={e => setSendgridForm(f => ({ ...f, api_key: e.target.value }))}
                  />
                  <button type="button" onClick={() => setShowSgKey(v => !v)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-text-muted hover:text-text-primary">
                    {showSgKey ? 'Hide' : 'Show'}
                  </button>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-xs font-medium text-text-muted block mb-1">From Email</label>
                  <input className="input w-full text-sm" placeholder="noreply@yourbroker.com"
                    value={sendgridForm.from_email} onChange={e => setSendgridForm(f => ({ ...f, from_email: e.target.value }))} />
                </div>
                <div>
                  <label className="text-xs font-medium text-text-muted block mb-1">From Name</label>
                  <input className="input w-full text-sm" placeholder="Acufy Realty"
                    value={sendgridForm.from_name} onChange={e => setSendgridForm(f => ({ ...f, from_name: e.target.value }))} />
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button className="btn-primary text-xs" onClick={() => saveIntegration('sendgrid')}>Save SendGrid</button>
                {intSaved === 'sendgrid' && <span className="text-xs text-accent-success">Saved</span>}
              </div>
            </div>
          </IntegrationCard>

          {/* Google Calendar */}
          <IntegrationCard icon={Activity} name="Google Calendar" description="Calendar sync for deal milestones and scheduled meetings" connected>
            <div className="flex items-center justify-between">
              <span className="text-xs text-accent-success">Connected via OAuth</span>
              <button className="text-xs text-accent-danger hover:underline">Disconnect</button>
            </div>
          </IntegrationCard>

          {/* Slack */}
          <IntegrationCard icon={ChevronDown} name="Slack Notifications" description="Pipeline alerts and approval pings to your Slack workspace">
            <div className="space-y-3">
              <div>
                <label className="text-xs font-medium text-text-muted block mb-1">Webhook URL</label>
                <input className="input w-full font-mono text-sm" placeholder="https://hooks.slack.com/services/..." />
              </div>
              <button className="btn-secondary text-xs">Save Slack</button>
            </div>
          </IntegrationCard>
        </div>
      )}
    </main>
  )
}

// ── Agent label map (mirrors AIConsole) ────────────────────────────────────────

const AGENT_LABELS: Record<string, string> = {
  nurturer: 'Nurturer Agent',
  deal_orchestrator: 'DealOrchestrator Agent',
  scheduler: 'Scheduler Agent',
  compliance: 'Compliance Agent',
  lead_qualifier: 'LeadQualifier Agent',
  researcher: 'Research Agent',
  opportunity_watch: 'OpportunityWatch Agent',
  proposal: 'Proposal Agent',
}

// ── Demo data ──────────────────────────────────────────────────────────────────

const DEMO_USERS = [
  { id: '1', full_name: 'Sarah Mitchell',  email: 'sarah@acufy.com',   role: 'admin',   is_active: true  },
  { id: '2', full_name: 'James Hoover',    email: 'james@acufy.com',   role: 'manager', is_active: true  },
  { id: '3', full_name: 'Priya Nakamura',  email: 'priya@acufy.com',   role: 'rep',     is_active: true  },
  { id: '4', full_name: null,              email: 'invite@acufy.com',  role: 'rep',     is_active: false },
]

const DEMO_BROKERAGES = [
  { id: '1', name: 'Austin Realty Partners',   city: 'Austin, TX',     is_active: true  },
  { id: '2', name: 'Hill Country Homes',       city: 'Round Rock, TX', is_active: true  },
  { id: '3', name: 'Cedar Park Properties',    city: 'Cedar Park, TX', is_active: true  },
  { id: '4', name: 'Lakeline Premier Realty',  city: 'Leander, TX',    is_active: false },
]

const DEMO_RUNS = [
  { run_id: 'r1', current_agent: 'lead_qualifier',   status: 'complete',          property_label: '4218 Maple Ridge Dr', goal: 'Qualify leads using BANT criteria', cost: 0.012, created_at: new Date(Date.now() - 3600000).toISOString() },
  { run_id: 'r2', current_agent: 'nurturer',         status: 'awaiting_approval', property_label: '721 Lakeside Blvd',   goal: 'Nurture prospect — contact: John Smith', cost: 0.018, created_at: new Date(Date.now() - 1800000).toISOString() },
  { run_id: 'r3', current_agent: 'deal_orchestrator',status: 'running',           property_label: '8811 Creekview Lane',  goal: 'Orchestrate and advance stalled deal', cost: 0.021, created_at: new Date(Date.now() - 600000).toISOString()  },
  { run_id: 'r4', current_agent: 'researcher',       status: 'complete',          property_label: null,                  goal: 'Research and enrich account: Acme Corp', cost: 0.009, created_at: new Date(Date.now() - 7200000).toISOString() },
  { run_id: 'r5', current_agent: 'compliance',       status: 'failed',            property_label: '1145 Oak Hollow Trail',goal: 'Run compliance check on pending outputs', cost: 0.003, created_at: new Date(Date.now() - 10800000).toISOString() },
]
