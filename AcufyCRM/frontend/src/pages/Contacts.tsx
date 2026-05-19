import { useQuery, useQueryClient, useMutation } from '@tanstack/react-query'
import React from 'react'
import { api } from '@/lib/api'
import type { Activity } from '@/types'
import { Modal } from '@/components/shared'
import {
  Phone, Mail, MapPin, DollarSign, Clock,
  Users, Search, Plus, CheckCircle2, XCircle, AlertCircle,
  Edit2, Trash2, Home, X,
} from 'lucide-react'

// ── Palette ───────────────────────────────────────────────────────────────────
const NAV    = '#1E305C'
const GOLD   = '#A68B5B'
const LGOLD  = '#C4A980'
const CREAM  = '#F5F1EC'
const CREAM2 = '#FAF7F1'
const BORDER = '#E5DDC8'
const MUTED  = '#6B6452'

// ── Helpers ───────────────────────────────────────────────────────────────────
const fmt = (v: number) =>
  v >= 1_000_000 ? `$${(v / 1_000_000).toFixed(1)}M`
  : v >= 1_000   ? `$${(v / 1_000).toFixed(0)}K`
  : `$${v}`

const initials = (first: string, last: string) =>
  `${first?.[0] ?? ''}${last?.[0] ?? ''}`.toUpperCase() || '?'

const displayName = (c: any) =>
  `${c.first_name ?? ''} ${c.last_name ?? ''}`.trim() || c.email || '?'

const PRE_APPROVAL_OPTIONS = [
  { value: '',           label: 'Unknown' },
  { value: 'not_started', label: 'Not Started' },
  { value: 'in_progress', label: 'In Progress' },
  { value: 'approved',    label: 'Approved' },
  { value: 'denied',      label: 'Denied' },
]

const REFERRAL_SOURCES = [
  { value: '',               label: 'Unknown' },
  { value: 'acufy_homes',    label: 'AcufyHomes Portal' },
  { value: 'past_client',    label: 'Past Client' },
  { value: 'agent_referral', label: 'Agent Referral' },
  { value: 'zillow',         label: 'Zillow' },
  { value: 'realtor_com',    label: 'Realtor.com' },
  { value: 'social_media',   label: 'Social Media' },
  { value: 'walk_in',        label: 'Walk-in / Open House' },
  { value: 'other',          label: 'Other' },
]

// ── Pre-approval badge ────────────────────────────────────────────────────────
function PreApprovalBadge({ status }: { status?: string }) {
  if (!status || status === 'not_started') return null
  const map: Record<string, { icon: React.ElementType; label: string; color: string; bg: string }> = {
    in_progress: { icon: AlertCircle, label: 'Pre-approval pending', color: GOLD,    bg: `${GOLD}18` },
    approved:    { icon: CheckCircle2, label: 'Pre-approved',        color: NAV,     bg: `${NAV}10` },
    denied:      { icon: XCircle,      label: 'Denied',              color: '#8B4513', bg: 'rgba(139,69,19,.1)' },
  }
  const m = map[status]
  if (!m) return null
  const Icon = m.icon
  return (
    <span className="inline-flex items-center gap-1 text-[10px] font-bold px-2 py-0.5 rounded-full"
      style={{ background: m.bg, color: m.color, border: `1px solid ${m.color}25` }}>
      <Icon className="w-2.5 h-2.5" /> {m.label}
    </span>
  )
}

// ── Score ring ────────────────────────────────────────────────────────────────
function ScoreRing({ score }: { score: number }) {
  const r = 14, circ = 2 * Math.PI * r
  const pct = Math.min(score, 100) / 100
  const col = score >= 70 ? GOLD : score >= 45 ? NAV : MUTED
  return (
    <svg width={36} height={36} viewBox="0 0 36 36" className="flex-shrink-0">
      <circle cx={18} cy={18} r={r} fill="none" stroke={BORDER} strokeWidth={2.5} />
      <circle cx={18} cy={18} r={r} fill="none" stroke={col} strokeWidth={2.5}
        strokeDasharray={`${pct * circ} ${circ}`} strokeLinecap="round"
        transform="rotate(-90 18 18)" />
      <text x={18} y={18} dominantBaseline="middle" textAnchor="middle"
        fontSize={9} fontWeight={700} fill={col}>{score}</text>
    </svg>
  )
}

// ── Shared label style ────────────────────────────────────────────────────────
function Label({ children }: { children: React.ReactNode }) {
  return <label className="block text-xs font-bold uppercase tracking-wider mb-1.5" style={{ color: MUTED }}>{children}</label>
}

function InputField({ ...props }: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      {...props}
      className="w-full rounded-xl px-3 py-2.5 text-sm transition-all outline-none focus:ring-2"
      style={{
        background: CREAM2, border: `1px solid ${BORDER}`, color: NAV,
        focusRingColor: `${GOLD}50`,
      } as React.CSSProperties}
    />
  )
}

function SelectField({ children, ...props }: React.SelectHTMLAttributes<HTMLSelectElement>) {
  return (
    <select
      {...props}
      className="w-full rounded-xl px-3 py-2.5 text-sm transition-all outline-none"
      style={{ background: CREAM2, border: `1px solid ${BORDER}`, color: NAV }}
    >
      {children}
    </select>
  )
}

// ── Contact card ──────────────────────────────────────────────────────────────
function ContactCard({
  contact, onClick, onEdit, onDelete,
}: {
  contact: any
  onClick: () => void
  onEdit: () => void
  onDelete: () => void
}) {
  const score  = contact.lead_score ?? 0
  const preApproval = contact.pre_approval_status ?? contact.custom_fields?.pre_approval_status
  const preAmt = contact.pre_approval_amount ?? contact.custom_fields?.pre_approval_amount
  const budLo  = contact.budget_min ? fmt(Number(contact.budget_min)) : null
  const budHi  = contact.budget_max ? fmt(Number(contact.budget_max)) : null
  const source = REFERRAL_SOURCES.find((s) => s.value === contact.lead_source)?.label

  return (
    <div
      className="rounded-2xl p-5 cursor-pointer transition-all duration-150 hover:-translate-y-0.5 hover:shadow-md group"
      style={{ background: CREAM2, border: `1px solid ${BORDER}`, boxShadow: '0 1px 4px rgba(30,48,92,.05)' }}
      onClick={onClick}
    >
      {/* Top row */}
      <div className="flex items-start gap-3 mb-3">
        {/* Avatar */}
        <div className="w-10 h-10 rounded-xl flex items-center justify-center text-sm font-black flex-shrink-0"
          style={{ background: `linear-gradient(135deg, ${NAV}15, ${GOLD}20)`, color: NAV, border: `1px solid ${GOLD}25` }}>
          {initials(contact.first_name, contact.last_name)}
        </div>

        <div className="flex-1 min-w-0">
          <p className="text-sm font-bold truncate" style={{ color: NAV }}>{displayName(contact)}</p>
          {contact.email && (
            <p className="text-xs truncate mt-0.5" style={{ color: MUTED }}>{contact.email}</p>
          )}
          <div className="flex flex-wrap gap-1.5 mt-2">
            <PreApprovalBadge status={preApproval} />
            {source && (
              <span className="text-[10px] font-medium px-2 py-0.5 rounded-full"
                style={{ background: `${NAV}08`, color: NAV, border: `1px solid ${NAV}15` }}>
                {source}
              </span>
            )}
          </div>
        </div>

        <ScoreRing score={score} />
      </div>

      {/* Details row */}
      <div className="flex flex-wrap gap-x-4 gap-y-1 mb-3">
        {(budLo || budHi) && (
          <div className="flex items-center gap-1 text-xs" style={{ color: MUTED }}>
            <DollarSign className="w-3 h-3" style={{ color: GOLD }} />
            {budLo && budHi ? `${budLo}–${budHi}` : budLo || budHi}
            {preAmt && preApproval === 'approved' && (
              <span className="font-semibold ml-1" style={{ color: NAV }}>· approved {fmt(Number(preAmt))}</span>
            )}
          </div>
        )}
        {contact.timeline_months && (
          <div className="flex items-center gap-1 text-xs" style={{ color: MUTED }}>
            <Clock className="w-3 h-3" /> {contact.timeline_months}mo
          </div>
        )}
        {contact.property_label && (
          <div className="flex items-center gap-1 text-xs" style={{ color: MUTED }}>
            <MapPin className="w-3 h-3" /> {contact.property_label}
          </div>
        )}
        {contact.property_type_preference && (
          <div className="flex items-center gap-1 text-xs" style={{ color: MUTED }}>
            <Home className="w-3 h-3" /> {contact.property_type_preference}
          </div>
        )}
      </div>

      {/* Stage chip */}
      <div className="flex items-center justify-between">
        <span className="text-[10px] font-bold px-2 py-0.5 rounded-full uppercase tracking-wider capitalize"
          style={{ background: `${GOLD}15`, color: GOLD, border: `1px solid ${GOLD}30` }}>
          {contact.stage}
        </span>

        {/* Quick actions (always visible on mobile, hover on desktop) */}
        <div className="flex items-center gap-1 opacity-100 sm:opacity-0 sm:group-hover:opacity-100 transition-opacity">
          {contact.phone && (
            <a
              href={`tel:${contact.phone}`}
              onClick={(e) => e.stopPropagation()}
              title={`Call ${contact.phone}`}
              className="w-7 h-7 rounded-lg flex items-center justify-center transition-opacity hover:opacity-80"
              style={{ background: NAV, color: CREAM }}
            >
              <Phone className="w-3.5 h-3.5" />
            </a>
          )}
          {contact.email && (
            <a
              href={`mailto:${contact.email}`}
              onClick={(e) => e.stopPropagation()}
              title={`Email ${contact.email}`}
              className="w-7 h-7 rounded-lg flex items-center justify-center transition-opacity hover:opacity-80"
              style={{ background: `${GOLD}20`, color: GOLD, border: `1px solid ${GOLD}40` }}
            >
              <Mail className="w-3.5 h-3.5" />
            </a>
          )}
          <button
            onClick={(e) => { e.stopPropagation(); onEdit() }}
            className="w-7 h-7 rounded-lg flex items-center justify-center transition-all hover:opacity-80"
            style={{ background: `${NAV}10`, color: NAV }}
            title="Edit"
          >
            <Edit2 className="w-3 h-3" />
          </button>
          <button
            onClick={(e) => { e.stopPropagation(); onDelete() }}
            className="w-7 h-7 rounded-lg flex items-center justify-center transition-all hover:opacity-80"
            style={{ background: 'rgba(139,69,19,.08)', color: '#8B4513' }}
            title="Delete"
          >
            <Trash2 className="w-3 h-3" />
          </button>
        </div>
      </div>
    </div>
  )
}

// ── Empty form states ─────────────────────────────────────────────────────────
const EMPTY_FORM = {
  first_name: '', last_name: '', email: '', phone: '',
  budget_min: '', budget_max: '', timeline_months: '',
  property_type_preference: '', lead_source: '',
  pre_approval_status: '', pre_approval_amount: '',
}

// ── Contact form (shared by create & edit) ────────────────────────────────────
function ContactForm({
  form, setForm, onSubmit, onCancel, saving, submitLabel,
}: {
  form: typeof EMPTY_FORM
  setForm: React.Dispatch<React.SetStateAction<typeof EMPTY_FORM>>
  onSubmit: (e: React.FormEvent) => void
  onCancel: () => void
  saving: boolean
  submitLabel: string
}) {
  const set = (key: keyof typeof EMPTY_FORM) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
    setForm((f) => ({ ...f, [key]: e.target.value }))

  return (
    <form onSubmit={onSubmit} className="space-y-5">
      {/* Name row */}
      <div className="grid grid-cols-2 gap-3">
        <div><Label>First Name *</Label><InputField required value={form.first_name} onChange={set('first_name')} placeholder="Jane" /></div>
        <div><Label>Last Name *</Label><InputField required value={form.last_name} onChange={set('last_name')} placeholder="Smith" /></div>
      </div>

      {/* Contact row */}
      <div className="grid grid-cols-2 gap-3">
        <div><Label>Email</Label><InputField type="email" value={form.email} onChange={set('email')} placeholder="jane@example.com" /></div>
        <div><Label>Phone</Label><InputField type="tel" value={form.phone} onChange={set('phone')} placeholder="(214) 555-0100" /></div>
      </div>

      {/* Budget row */}
      <div className="grid grid-cols-2 gap-3">
        <div><Label>Budget Min ($)</Label><InputField type="number" min="0" value={form.budget_min} onChange={set('budget_min')} placeholder="250000" /></div>
        <div><Label>Budget Max ($)</Label><InputField type="number" min="0" value={form.budget_max} onChange={set('budget_max')} placeholder="500000" /></div>
      </div>

      {/* Timeline + Property type */}
      <div className="grid grid-cols-2 gap-3">
        <div><Label>Timeline (months)</Label><InputField type="number" min="0" value={form.timeline_months} onChange={set('timeline_months')} placeholder="3" /></div>
        <div>
          <Label>Property Type</Label>
          <SelectField value={form.property_type_preference} onChange={set('property_type_preference')}>
            <option value="">Any</option>
            <option>Single Family Residence</option>
            <option>Condominium</option>
            <option>Townhouse</option>
            <option>Multi Family</option>
            <option>Land</option>
          </SelectField>
        </div>
      </div>

      {/* Referral source */}
      <div>
        <Label>Referral Source</Label>
        <SelectField value={form.lead_source} onChange={set('lead_source')}>
          {REFERRAL_SOURCES.map((s) => <option key={s.value} value={s.value}>{s.label}</option>)}
        </SelectField>
      </div>

      {/* Pre-approval */}
      <div className="grid grid-cols-2 gap-3">
        <div>
          <Label>Pre-approval Status</Label>
          <SelectField value={form.pre_approval_status} onChange={set('pre_approval_status')}>
            {PRE_APPROVAL_OPTIONS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </SelectField>
        </div>
        {form.pre_approval_status === 'approved' && (
          <div>
            <Label>Approved Amount ($)</Label>
            <InputField type="number" min="0" value={form.pre_approval_amount} onChange={set('pre_approval_amount')} placeholder="450000" />
          </div>
        )}
      </div>

      {/* Buttons */}
      <div className="flex gap-3 pt-2">
        <button type="submit" disabled={saving}
          className="flex-1 py-2.5 rounded-xl text-sm font-bold transition-all hover:opacity-90 disabled:opacity-60"
          style={{ background: NAV, color: CREAM }}>
          {saving ? 'Saving…' : submitLabel}
        </button>
        <button type="button" onClick={onCancel}
          className="px-5 py-2.5 rounded-xl text-sm font-semibold transition-all hover:opacity-80"
          style={{ background: `${NAV}10`, color: NAV, border: `1px solid ${BORDER}` }}>
          Cancel
        </button>
      </div>
    </form>
  )
}

// ── Main page ─────────────────────────────────────────────────────────────────
export function Contacts() {
  const queryClient = useQueryClient()

  const [selectedContact, setSelectedContact] = React.useState<any | null>(null)
  const [isDetailOpen, setIsDetailOpen]       = React.useState(false)
  const [filterStage, setFilterStage]         = React.useState('all')
  const [search, setSearch]                   = React.useState('')
  const [isCreateOpen, setIsCreateOpen]       = React.useState(false)
  const [isEditOpen, setIsEditOpen]           = React.useState(false)
  const [deleteTarget, setDeleteTarget]       = React.useState<any | null>(null)
  const [createForm, setCreateForm]           = React.useState<typeof EMPTY_FORM>(EMPTY_FORM)
  const [editForm, setEditForm]               = React.useState<typeof EMPTY_FORM>(EMPTY_FORM)
  const [matchResults, setMatchResults]       = React.useState<any | null>(null)
  const [isMatchOpen, setIsMatchOpen]         = React.useState(false)
  const [matchLoading, setMatchLoading]       = React.useState(false)
  const [matchNurtureQueued, setMatchNurtureQueued] = React.useState(false)

  // ── Queries ───────────────────────────────────────────────────────────────
  const { data: contactsPage, isLoading } = useQuery<any>({
    queryKey: ['contacts'],
    queryFn: async () => {
      try { return await api.get('/api/v1/contacts?limit=200') }
      catch { const demo = await import('@/data/demoContacts.json'); return { items: demo.default } }
    },
  })
  const contacts: any[] = contactsPage?.items ?? []

  const { data: activitiesPage } = useQuery<any>({
    queryKey: ['contact-activities', selectedContact?.id],
    queryFn: () => api.get(`/api/v1/activities?entity_type=contact&entity_id=${selectedContact!.id}&limit=8`),
    enabled: !!selectedContact?.id,
  })
  const activities: Activity[] = activitiesPage?.items ?? []

  // ── Mutations ─────────────────────────────────────────────────────────────
  const buildPayload = (f: typeof EMPTY_FORM) => ({
    first_name: f.first_name,
    last_name:  f.last_name,
    email:      f.email    || null,
    phone:      f.phone    || null,
    lead_source: f.lead_source || null,
    budget_min:  f.budget_min  ? Number(f.budget_min)  : null,
    budget_max:  f.budget_max  ? Number(f.budget_max)  : null,
    timeline_months: f.timeline_months ? Number(f.timeline_months) : null,
    property_type_preference: f.property_type_preference || null,
    pre_approval_status: f.pre_approval_status || null,
    pre_approval_amount: f.pre_approval_amount ? Number(f.pre_approval_amount) : null,
  })

  const createMutation = useMutation({
    mutationFn: (payload: any) => api.post('/api/v1/contacts', payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['contacts'] })
      queryClient.invalidateQueries({ queryKey: ['hot-leads'] })
      setIsCreateOpen(false)
      setCreateForm(EMPTY_FORM)
    },
  })

  const editMutation = useMutation({
    mutationFn: (payload: any) =>
      api.put(`/api/v1/contacts/${selectedContact!.id}`, payload),
    onSuccess: (updated) => {
      queryClient.invalidateQueries({ queryKey: ['contacts'] })
      queryClient.invalidateQueries({ queryKey: ['hot-leads'] })
      setIsEditOpen(false)
      setSelectedContact(updated)
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/api/v1/contacts/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['contacts'] })
      queryClient.invalidateQueries({ queryKey: ['hot-leads'] })
      if (selectedContact?.id === deleteTarget?.id) {
        setIsDetailOpen(false)
        setSelectedContact(null)
      }
      setDeleteTarget(null)
    },
  })

  // Inline pre-approval update from detail panel
  const updatePreApproval = async (contactId: string, status: string, amount?: number, expiry?: string) => {
    await api.put(`/api/v1/contacts/${contactId}`, {
      pre_approval_status: status || null,
      pre_approval_amount: amount ?? null,
      pre_approval_expiry: expiry || null,
    })
    queryClient.invalidateQueries({ queryKey: ['contacts'] })
    queryClient.invalidateQueries({ queryKey: ['hot-leads'] })
    setSelectedContact((c: any) => c ? {
      ...c,
      pre_approval_status: status,
      pre_approval_amount: amount,
      pre_approval_expiry: expiry,
    } : c)
  }

  // ── Property Match ────────────────────────────────────────────────────────
  const findPropertyMatches = async (contact: any, withNurture = false) => {
    setMatchLoading(true)
    setMatchNurtureQueued(false)
    try {
      const result = await api.post(
        `/api/v1/contacts/${contact.id}/find-matches?trigger_nurture=${withNurture}`,
        {},
      )
      setMatchResults(result)
      if ((result as any).nurture_queued) setMatchNurtureQueued(true)
      setIsMatchOpen(true)
    } catch (e) {
      alert('Could not find property matches. Check contact budget settings.')
    } finally {
      setMatchLoading(false)
    }
  }

  // ── Helpers ───────────────────────────────────────────────────────────────
  const openEdit = (c: any) => {
    setSelectedContact(c)
    setEditForm({
      first_name: c.first_name || '',
      last_name:  c.last_name  || '',
      email:      c.email      || '',
      phone:      c.phone      || '',
      budget_min:  c.budget_min  ? String(c.budget_min)  : '',
      budget_max:  c.budget_max  ? String(c.budget_max)  : '',
      timeline_months: c.timeline_months ? String(c.timeline_months) : '',
      property_type_preference: c.property_type_preference || '',
      lead_source: c.lead_source || '',
      pre_approval_status: c.pre_approval_status || c.custom_fields?.pre_approval_status || '',
      pre_approval_amount: (c.pre_approval_amount ?? c.custom_fields?.pre_approval_amount) ? String(c.pre_approval_amount ?? c.custom_fields?.pre_approval_amount) : '',
    })
    setIsEditOpen(true)
  }

  const handleCreate = (e: React.FormEvent) => {
    e.preventDefault()
    createMutation.mutate(buildPayload(createForm))
  }

  const handleEdit = (e: React.FormEvent) => {
    e.preventDefault()
    editMutation.mutate(buildPayload(editForm))
  }

  // ── Filtered list ─────────────────────────────────────────────────────────
  const filtered = contacts.filter((c) => {
    const stageMatch = filterStage === 'all' || c.stage === filterStage
    const q = search.toLowerCase()
    const nameMatch = !q || displayName(c).toLowerCase().includes(q) || (c.email ?? '').toLowerCase().includes(q)
    return stageMatch && nameMatch
  })

  const STAGES = ['all', 'lead', 'prospect', 'customer']

  return (
    <main className="min-h-screen" style={{ background: CREAM }}>

      {/* ── Header ─────────────────────────────────────────────────────────── */}
      <div className="px-6 lg:px-8 py-6" style={{
        background: `linear-gradient(135deg, #0d1525 0%, ${NAV} 100%)`,
        borderBottom: `1px solid ${GOLD}30`,
      }}>
        <div className="flex items-end justify-between gap-4">
          <div>
            <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: `${LGOLD}80` }}>Pipeline</p>
            <h1 className="text-2xl font-black tracking-tight" style={{ color: CREAM }}>Leads & Contacts</h1>
            <p className="text-sm mt-1" style={{ color: `${CREAM}60` }}>
              {contacts.length} total · {contacts.filter((c) => c.stage === 'lead' || c.stage === 'prospect').length} active
            </p>
          </div>
          <button
            onClick={() => setIsCreateOpen(true)}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-bold transition-all hover:opacity-90"
            style={{ background: LGOLD, color: NAV }}
          >
            <Plus className="w-4 h-4" /> New Lead
          </button>
        </div>
      </div>

      <div className="px-6 lg:px-8 py-6">

        {/* ── Filters ──────────────────────────────────────────────────────── */}
        <div className="flex flex-col sm:flex-row gap-3 mb-6">
          {/* Search */}
          <div className="relative flex-1 max-w-sm">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4" style={{ color: MUTED }} />
            <input
              type="text"
              placeholder="Search by name or email…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-3 py-2.5 rounded-xl text-sm outline-none focus:ring-2"
              style={{ background: CREAM2, border: `1px solid ${BORDER}`, color: NAV }}
            />
            {search && (
              <button onClick={() => setSearch('')} className="absolute right-3 top-1/2 -translate-y-1/2" style={{ color: MUTED }}>
                <X className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          {/* Stage filter */}
          <div className="flex gap-1.5 flex-wrap">
            {STAGES.map((s) => (
              <button key={s}
                onClick={() => setFilterStage(s)}
                className="px-3 py-2 rounded-xl text-xs font-semibold capitalize transition-all"
                style={filterStage === s
                  ? { background: NAV, color: CREAM }
                  : { background: CREAM2, color: MUTED, border: `1px solid ${BORDER}` }}
              >
                {s}
              </button>
            ))}
          </div>
        </div>

        {/* ── Grid ─────────────────────────────────────────────────────────── */}
        {isLoading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
            {[1,2,3,4,5,6].map((i) => (
              <div key={i} className="h-40 rounded-2xl animate-pulse" style={{ background: CREAM2 }} />
            ))}
          </div>
        ) : filtered.length === 0 ? (
          <div className="text-center py-20">
            <Users className="w-10 h-10 mx-auto mb-3 opacity-25" style={{ color: NAV }} />
            <p className="text-sm font-medium" style={{ color: MUTED }}>No leads found</p>
            <button onClick={() => setIsCreateOpen(true)} className="mt-3 text-sm font-semibold hover:underline" style={{ color: NAV }}>
              + Add your first lead
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
            {filtered.map((c) => (
              <ContactCard
                key={c.id}
                contact={c}
                onClick={() => { setSelectedContact(c); setIsDetailOpen(true) }}
                onEdit={() => openEdit(c)}
                onDelete={() => setDeleteTarget(c)}
              />
            ))}
          </div>
        )}
      </div>

      {/* ── Detail modal ─────────────────────────────────────────────────────── */}
      {selectedContact && (
        <Modal isOpen={isDetailOpen} onClose={() => { setIsDetailOpen(false); setSelectedContact(null) }}
          title={displayName(selectedContact)} size="xl">
          <div className="space-y-6">

            {/* Quick actions */}
            <div className="flex gap-2 flex-wrap">
              {selectedContact.phone && (
                <a href={`tel:${selectedContact.phone}`}
                  className="flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-bold transition-all hover:opacity-90"
                  style={{ background: NAV, color: CREAM }}>
                  <Phone className="w-3.5 h-3.5" /> Call {selectedContact.phone}
                </a>
              )}
              {selectedContact.email && (
                <a href={`mailto:${selectedContact.email}`}
                  className="flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-bold transition-all hover:opacity-80"
                  style={{ background: `${GOLD}18`, color: GOLD, border: `1px solid ${GOLD}35` }}>
                  <Mail className="w-3.5 h-3.5" /> Email
                </a>
              )}
              <button onClick={() => { setIsDetailOpen(false); openEdit(selectedContact) }}
                className="flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold transition-all hover:opacity-80"
                style={{ background: `${NAV}10`, color: NAV, border: `1px solid ${BORDER}` }}>
                <Edit2 className="w-3.5 h-3.5" /> Edit
              </button>
              {(selectedContact.budget_min || selectedContact.budget_max || selectedContact.property_type_preference) && (
                <button
                  disabled={matchLoading}
                  onClick={() => findPropertyMatches(selectedContact)}
                  className="flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-bold transition-all hover:opacity-90"
                  style={{ background: `${GOLD}22`, color: GOLD, border: `1px solid ${GOLD}50` }}>
                  <Search className="w-3.5 h-3.5" />
                  {matchLoading ? 'Searching…' : 'Find Matches'}
                </button>
              )}
            </div>

            {/* Info grid */}
            <div className="grid grid-cols-2 gap-4">
              {[
                { label: 'Stage',   value: selectedContact.stage },
                { label: 'Score',   value: String(selectedContact.lead_score ?? 0) },
                { label: 'Budget',  value: selectedContact.budget_min || selectedContact.budget_max
                    ? `${selectedContact.budget_min ? fmt(Number(selectedContact.budget_min)) : '—'} – ${selectedContact.budget_max ? fmt(Number(selectedContact.budget_max)) : '—'}`
                    : '—' },
                { label: 'Timeline', value: selectedContact.timeline_months ? `${selectedContact.timeline_months} months` : '—' },
                { label: 'Property Type', value: selectedContact.property_type_preference || '—' },
                { label: 'Referral Source', value: REFERRAL_SOURCES.find((s) => s.value === (selectedContact.referral_source || selectedContact.lead_source))?.label || selectedContact.referral_source || selectedContact.lead_source || '—' },
              ].map(({ label, value }) => (
                <div key={label}>
                  <p className="text-[10px] font-bold uppercase tracking-wider" style={{ color: MUTED }}>{label}</p>
                  <p className="text-sm font-medium mt-0.5 capitalize" style={{ color: NAV }}>{value}</p>
                </div>
              ))}
            </div>

            {/* Property interest */}
            {selectedContact.property_label && (
              <div className="rounded-xl p-3 flex items-center gap-2"
                style={{ background: `${GOLD}10`, border: `1px solid ${GOLD}25` }}>
                <MapPin className="w-4 h-4 flex-shrink-0" style={{ color: GOLD }} />
                <p className="text-sm font-semibold" style={{ color: NAV }}>{selectedContact.property_label}</p>
              </div>
            )}

            {/* Pre-approval inline editor */}
            <div className="rounded-xl p-4" style={{ background: CREAM2, border: `1px solid ${BORDER}` }}>
              <p className="text-xs font-bold uppercase tracking-wider mb-3" style={{ color: MUTED }}>Pre-approval Status</p>
              <PreApprovalInlineEditor
                contactId={selectedContact.id}
                currentStatus={selectedContact.pre_approval_status ?? selectedContact.custom_fields?.pre_approval_status ?? ''}
                currentAmount={selectedContact.pre_approval_amount ?? selectedContact.custom_fields?.pre_approval_amount}
                currentExpiry={selectedContact.pre_approval_expiry ?? ''}
                onSave={updatePreApproval}
              />
            </div>

            {/* Recent activities */}
            {activities.length > 0 && (
              <div>
                <p className="text-xs font-bold uppercase tracking-wider mb-3" style={{ color: MUTED }}>Recent Activity</p>
                <div className="space-y-2">
                  {activities.slice(0, 5).map((a: any) => (
                    <div key={a.id} className="flex items-start gap-2.5 py-2 border-b last:border-0" style={{ borderColor: BORDER }}>
                      <div className="w-1.5 h-1.5 rounded-full mt-1.5 flex-shrink-0" style={{ background: GOLD }} />
                      <div>
                        <p className="text-xs font-medium" style={{ color: NAV }}>{a.subject || a.type}</p>
                        <p className="text-[10px] mt-0.5" style={{ color: MUTED }}>
                          {new Date(a.created_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </Modal>
      )}

      {/* ── Create modal ──────────────────────────────────────────────────────── */}
      <Modal isOpen={isCreateOpen} onClose={() => { setIsCreateOpen(false); setCreateForm(EMPTY_FORM) }} title="New Lead">
        <ContactForm
          form={createForm} setForm={setCreateForm}
          onSubmit={handleCreate} onCancel={() => { setIsCreateOpen(false); setCreateForm(EMPTY_FORM) }}
          saving={createMutation.isPending} submitLabel="Add Lead"
        />
        {createMutation.isError && (
          <p className="text-xs mt-2" style={{ color: '#8B4513' }}>Failed to save. Please try again.</p>
        )}
      </Modal>

      {/* ── Edit modal ────────────────────────────────────────────────────────── */}
      <Modal isOpen={isEditOpen} onClose={() => setIsEditOpen(false)} title="Edit Lead">
        <ContactForm
          form={editForm} setForm={setEditForm}
          onSubmit={handleEdit} onCancel={() => setIsEditOpen(false)}
          saving={editMutation.isPending} submitLabel="Save Changes"
        />
        {editMutation.isError && (
          <p className="text-xs mt-2" style={{ color: '#8B4513' }}>Failed to save. Please try again.</p>
        )}
      </Modal>

      {/* ── Property Match Results ───────────────────────────────────────────── */}
      <Modal isOpen={isMatchOpen} onClose={() => { setIsMatchOpen(false); setMatchResults(null) }}
        title="Property Matches" size="lg">
        {matchResults && (
          <div className="space-y-4">
            {matchNurtureQueued && (
              <div className="rounded-xl px-4 py-3 text-sm font-semibold flex items-center gap-2"
                style={{ background: `${GOLD}15`, color: GOLD, border: `1px solid ${GOLD}40` }}>
                <CheckCircle2 className="w-4 h-4" />
                Nurturer email queued for approval — check the Approvals queue.
              </div>
            )}
            <p className="text-sm" style={{ color: MUTED }}>
              Found <strong>{matchResults.match_count}</strong> active listings for{' '}
              <strong style={{ color: NAV }}>{matchResults.contact_name}</strong>
              {matchResults.budget_min || matchResults.budget_max
                ? ` · Budget: ${matchResults.budget_min ? fmt(matchResults.budget_min) : '?'} – ${matchResults.budget_max ? fmt(matchResults.budget_max) : '?'}`
                : ''}
              {matchResults.property_type ? ` · ${matchResults.property_type}` : ''}
            </p>
            {matchResults.matches?.length === 0 ? (
              <div className="text-center py-8" style={{ color: MUTED }}>
                <Home className="w-8 h-8 mx-auto mb-2 opacity-30" />
                <p className="text-sm">No active listings match this contact's criteria.</p>
                <p className="text-xs mt-1">Try widening their budget or removing property type preference.</p>
              </div>
            ) : (
              <div className="space-y-3">
                {(matchResults.matches || []).map((m: any, i: number) => (
                  <div key={i} className="rounded-xl p-4 flex items-start gap-4"
                    style={{ background: CREAM2, border: `1px solid ${BORDER}` }}>
                    <div className="w-9 h-9 rounded-lg flex items-center justify-center flex-shrink-0"
                      style={{ background: `${NAV}10` }}>
                      <Home className="w-4 h-4" style={{ color: NAV }} />
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="font-bold text-sm" style={{ color: NAV }}>
                        {m.address}, {m.city}, {m.state_or_province} {m.postal_code}
                      </p>
                      <p className="text-lg font-black mt-0.5" style={{ color: GOLD }}>
                        ${Number(m.list_price || 0).toLocaleString()}
                      </p>
                      <p className="text-xs mt-1" style={{ color: MUTED }}>
                        {m.bedrooms_total ?? '?'} bed · {m.bathrooms_total_integer ?? '?'} bath
                        {m.living_area ? ` · ${Number(m.living_area).toLocaleString()} sqft` : ''}
                        {m.property_type ? ` · ${m.property_type}` : ''}
                      </p>
                      {m.public_remarks && (
                        <p className="text-xs mt-1.5 line-clamp-2 italic" style={{ color: MUTED }}>
                          {m.public_remarks}
                        </p>
                      )}
                    </div>
                  </div>
                ))}
                {!matchNurtureQueued && matchResults.matches?.length > 0 && (
                  <button
                    onClick={() => {
                      const c = contacts.find((ct: any) => ct.id === matchResults.contact_id)
                      if (c) { setIsMatchOpen(false); findPropertyMatches(c, true) }
                    }}
                    className="w-full py-3 rounded-xl text-sm font-bold transition-all hover:opacity-90"
                    style={{ background: NAV, color: CREAM }}>
                    Draft Personalized Email via Nurturer
                  </button>
                )}
              </div>
            )}
          </div>
        )}
      </Modal>

      {/* ── Delete confirm ────────────────────────────────────────────────────── */}
      {deleteTarget && (
        <Modal isOpen onClose={() => setDeleteTarget(null)} title="Delete Lead">
          <p className="text-sm mb-5" style={{ color: MUTED }}>
            Delete <strong style={{ color: NAV }}>{displayName(deleteTarget)}</strong>? This cannot be undone.
          </p>
          <div className="flex gap-3">
            <button
              onClick={() => deleteMutation.mutate(deleteTarget.id)}
              disabled={deleteMutation.isPending}
              className="flex-1 py-2.5 rounded-xl text-sm font-bold transition-all hover:opacity-90 disabled:opacity-60"
              style={{ background: '#8B4513', color: CREAM }}
            >
              {deleteMutation.isPending ? 'Deleting…' : 'Yes, Delete'}
            </button>
            <button onClick={() => setDeleteTarget(null)}
              className="px-5 py-2.5 rounded-xl text-sm font-semibold"
              style={{ background: `${NAV}10`, color: NAV, border: `1px solid ${BORDER}` }}>
              Cancel
            </button>
          </div>
        </Modal>
      )}
    </main>
  )
}

// ── Inline pre-approval editor ────────────────────────────────────────────────
function PreApprovalInlineEditor({
  contactId, currentStatus, currentAmount, currentExpiry, onSave,
}: {
  contactId: string
  currentStatus: string
  currentAmount?: number
  currentExpiry?: string
  onSave: (id: string, status: string, amount?: number, expiry?: string) => Promise<void>
}) {
  const [status, setStatus]   = React.useState(currentStatus)
  const [amount, setAmount]   = React.useState(currentAmount ? String(currentAmount) : '')
  const [expiry, setExpiry]   = React.useState(currentExpiry ?? '')
  const [saving, setSaving]   = React.useState(false)
  const [saved, setSaved]     = React.useState(false)

  const isDirty = status !== currentStatus
    || amount !== (currentAmount ? String(currentAmount) : '')
    || expiry !== (currentExpiry ?? '')

  const handleSave = async () => {
    setSaving(true)
    try {
      await onSave(contactId, status, amount ? Number(amount) : undefined, expiry || undefined)
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="space-y-3">
      <div className="grid grid-cols-2 gap-3">
        <div>
          <p className="text-[10px] font-semibold mb-1" style={{ color: MUTED }}>Status</p>
          <SelectField value={status} onChange={(e) => setStatus(e.target.value)}>
            {PRE_APPROVAL_OPTIONS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </SelectField>
        </div>
        {(status === 'approved' || status === 'in_progress') && (
          <div>
            <p className="text-[10px] font-semibold mb-1" style={{ color: MUTED }}>
              {status === 'approved' ? 'Approved Amount ($)' : 'Expected Amount ($)'}
            </p>
            <InputField type="number" min="0" value={amount}
              onChange={(e) => setAmount(e.target.value)} placeholder="450000" />
          </div>
        )}
      </div>
      {status === 'approved' && (
        <div>
          <p className="text-[10px] font-semibold mb-1" style={{ color: MUTED }}>Expiry Date</p>
          <InputField type="date" value={expiry} onChange={(e) => setExpiry(e.target.value)} />
        </div>
      )}
      {isDirty && (
        <button onClick={handleSave} disabled={saving}
          className="px-4 py-1.5 rounded-lg text-xs font-bold transition-all hover:opacity-90 disabled:opacity-60"
          style={{ background: NAV, color: CREAM }}>
          {saving ? 'Saving…' : saved ? '✓ Saved' : 'Save Status'}
        </button>
      )}
      {saved && !isDirty && (
        <p className="text-xs font-semibold" style={{ color: GOLD }}>✓ Saved</p>
      )}
    </div>
  )
}
