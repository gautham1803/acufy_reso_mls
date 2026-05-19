import { useQuery, useQueryClient } from '@tanstack/react-query'
import React from 'react'
import { api } from '@/lib/api'
import type { Approval } from '@/types'
import { Badge, Button, Modal } from '@/components/shared'
import {
  Heart, BarChart2, CalendarCheck, ShieldCheck, Target, Search, Radio, FileText,
  Mail, MessageSquare, CalendarDays, BarChart, Radar, Flag, Bot,
  CheckCircle2, XCircle, type LucideIcon,
} from 'lucide-react'

function fmtDate(raw: string | null | undefined): string {
  if (!raw) return '—'
  const d = new Date(raw)
  return isNaN(d.getTime()) ? '—' : d.toLocaleString()
}

// ── Constants ──────────────────────────────────────────────────────────────────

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

const AGENT_ICON_MAP: Record<string, LucideIcon> = {
  nurturer: Heart,
  deal_orchestrator: BarChart2,
  scheduler: CalendarCheck,
  compliance: ShieldCheck,
  lead_qualifier: Target,
  researcher: Search,
  opportunity_watch: Radio,
  proposal: FileText,
}

const ACTION_ICON_MAP: Record<string, LucideIcon> = {
  send_email: Mail,
  send_sms: MessageSquare,
  send_nurture: Heart,
  calendar_event: CalendarDays,
  proposal_draft: FileText,
  advance_deal: BarChart,
  research_insight: Radar,
  flag_opportunity: Flag,
}

function AgentIcon({ agentKey, className }: { agentKey: string; className?: string }) {
  const Icon = AGENT_ICON_MAP[agentKey] ?? Bot
  return <Icon className={className ?? 'w-4 h-4'} />
}

function ActionIcon({ actionType, className }: { actionType: string; className?: string }) {
  const Icon = ACTION_ICON_MAP[actionType] ?? Bot
  return <Icon className={className ?? 'w-4 h-4'} />
}

const RE_STAGES = ['New Lead', 'Qualified', 'Toured', 'Offer Made', 'Under Contract', 'Closed Won', 'Closed Lost']

// ── Shared primitive edit components ──────────────────────────────────────────

function EditInput({
  label,
  value,
  onChange,
  type = 'text',
  placeholder,
}: {
  label: string
  value: string
  onChange: (v: string) => void
  type?: string
  placeholder?: string
}) {
  return (
    <div className="grid grid-cols-[140px_1fr] gap-2 items-start">
      <span className="text-text-muted font-medium text-sm pt-1.5">{label}</span>
      <input
        type={type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="input text-sm py-1.5"
      />
    </div>
  )
}

function EditTextarea({
  label,
  value,
  onChange,
  rows = 3,
  maxLength,
}: {
  label: string
  value: string
  onChange: (v: string) => void
  rows?: number
  maxLength?: number
}) {
  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold text-text-muted uppercase">{label}</span>
        {maxLength && (
          <span className={`text-xs ${value.length > maxLength ? 'text-accent-danger' : 'text-text-muted'}`}>
            {value.length}/{maxLength}
          </span>
        )}
      </div>
      <textarea
        className="input w-full text-sm resize-y"
        rows={rows}
        value={value}
        maxLength={maxLength}
        onChange={(e) => onChange(e.target.value)}
      />
    </div>
  )
}

function ReadRow({ label, value, bold }: { label: string; value?: string | undefined; bold?: boolean }) {
  if (!value) return null
  return (
    <div className="grid grid-cols-[140px_1fr] gap-2">
      <span className="text-text-muted font-medium text-sm">{label}</span>
      <span className={`text-sm ${bold ? 'font-semibold text-text-primary' : 'text-text-primary'}`}>{value}</span>
    </div>
  )
}

function ReadBlock({ children }: { children: React.ReactNode }) {
  return (
    <div className="bg-bg-primary rounded p-3 text-xs text-text-secondary whitespace-pre-wrap max-h-36 overflow-y-auto border border-bg-tertiary">
      {children}
    </div>
  )
}

// ── Per-type draft editors ─────────────────────────────────────────────────────

type SetField = (path: string[], value: unknown) => void

function EmailDraft({ d, setField }: { d: Record<string, unknown>; setField: SetField }) {
  return (
    <div className="space-y-3">
      <EditInput label="To" value={(d.to as string) || ''} onChange={(v) => setField(['to'], v)} type="email" placeholder="recipient@example.com" />
      <EditInput label="Subject" value={(d.subject as string) || ''} onChange={(v) => setField(['subject'], v)} />
      <EditTextarea label="Body" value={(d.body_text as string) || ''} onChange={(v) => setField(['body_text'], v)} rows={5} />
    </div>
  )
}

function SmsDraft({ d, setField }: { d: Record<string, unknown>; setField: SetField }) {
  return (
    <div className="space-y-3">
      <EditInput label="To" value={(d.to as string) || ''} onChange={(v) => setField(['to'], v)} placeholder="+1 555 000 0000" />
      <EditTextarea label="Message" value={(d.body as string) || ''} onChange={(v) => setField(['body'], v)} rows={3} maxLength={160} />
    </div>
  )
}

function NurtureDraft({
  d,
  setField,
  selectedChannel,
  onChannelChange,
}: {
  d: Record<string, unknown>
  setField: SetField
  selectedChannel: string
  onChannelChange: (ch: string) => void
}) {
  const email = (d.email as Record<string, string>) ?? {}
  const sms = (d.sms as Record<string, string>) ?? {}
  const hasSms = Boolean(sms.to)

  return (
    <div className="space-y-4">
      {!!d.contact_name && <ReadRow label="Contact" value={d.contact_name as string} bold />}

      {/* Channel selector */}
      <div className="flex gap-3 flex-wrap">
        {(['email', 'sms'] as const).map((ch) => (
          <label
            key={ch}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg border-2 transition-colors
              ${ch === 'sms' && !hasSms ? 'cursor-not-allowed opacity-40' : 'cursor-pointer'}
              ${selectedChannel === ch ? 'border-accent-primary bg-accent-primary/10' : 'border-bg-tertiary bg-bg-secondary'}`}
          >
            <input
              type="radio"
              name="nurture_channel"
              value={ch}
              checked={selectedChannel === ch}
              onChange={() => ch === 'sms' ? hasSms && onChannelChange(ch) : onChannelChange(ch)}
              disabled={ch === 'sms' && !hasSms}
              className="accent-accent-primary"
            />
            <span className="font-medium flex items-center gap-1">{ch === 'email' ? <><Mail className="w-3.5 h-3.5" /> Email</> : <><MessageSquare className="w-3.5 h-3.5" /> SMS</>}</span>
          </label>
        ))}
        {!hasSms && <p className="w-full text-xs text-text-muted italic">SMS unavailable — no phone on file</p>}
      </div>

      {/* Email draft edit */}
      <div className={`rounded-lg border-2 p-3 space-y-3 transition-colors ${selectedChannel === 'email' ? 'border-accent-primary' : 'border-bg-tertiary opacity-60'}`}>
        <p className="text-xs font-semibold text-text-muted uppercase flex items-center gap-1"><Mail className="w-3.5 h-3.5" /> Email Draft</p>
        <EditInput label="To" value={email.to || ''} onChange={(v) => setField(['email', 'to'], v)} type="email" placeholder="recipient@example.com" />
        <EditInput label="Subject" value={email.subject || ''} onChange={(v) => setField(['email', 'subject'], v)} />
        <EditTextarea label="Body" value={email.body_text || ''} onChange={(v) => setField(['email', 'body_text'], v)} rows={4} />
      </div>

      {/* SMS draft edit */}
      <div className={`rounded-lg border-2 p-3 space-y-3 transition-colors ${selectedChannel === 'sms' ? 'border-accent-primary' : 'border-bg-tertiary opacity-60'}`}>
        <p className="text-xs font-semibold text-text-muted uppercase flex items-center gap-1"><MessageSquare className="w-3.5 h-3.5" /> SMS Draft</p>
        <EditInput label="To" value={sms.to || ''} onChange={(v) => setField(['sms', 'to'], v)} placeholder="+1 555 000 0000" />
        <EditTextarea label="Message" value={sms.body || ''} onChange={(v) => setField(['sms', 'body'], v)} rows={2} maxLength={160} />
      </div>
    </div>
  )
}

function CalendarDraft({ d, setField }: { d: Record<string, unknown>; setField: SetField }) {
  const slots = (d.proposed_slots as Array<{ slot_id: number; label: string; duration_minutes: number }>) ?? []
  const selectedId = d.selected_slot_id as number | null
  const attendeesStr = ((d.attendees as string[] | undefined) ?? []).join(', ')

  return (
    <div className="space-y-3">
      <EditInput label="Title" value={(d.title as string) || ''} onChange={(v) => setField(['title'], v)} />
      <EditInput label="Location" value={(d.location as string) || ''} onChange={(v) => setField(['location'], v)} placeholder="Property address or meeting link" />
      <EditTextarea label="Notes" value={(d.description as string) || ''} onChange={(v) => setField(['description'], v)} rows={2} />
      <EditInput
        label="Attendees"
        value={attendeesStr}
        onChange={(v) => setField(['attendees'], v.split(',').map((e) => e.trim()).filter(Boolean))}
        placeholder="email@example.com"
      />

      {slots.length > 0 && (
        <div>
          <p className="text-xs font-semibold text-text-muted uppercase mb-2">Select a time slot *</p>
          <div className="space-y-2">
            {slots.map((slot) => (
              <label
                key={slot.slot_id}
                className={`flex items-center gap-3 p-3 rounded-lg border-2 cursor-pointer transition-colors
                  ${selectedId === slot.slot_id ? 'border-accent-primary bg-accent-primary/10' : 'border-bg-tertiary bg-bg-secondary hover:border-accent-primary/40'}`}
              >
                <input
                  type="radio"
                  name="slot_select"
                  value={slot.slot_id}
                  checked={selectedId === slot.slot_id}
                  onChange={() => setField(['selected_slot_id'], slot.slot_id)}
                  className="accent-accent-primary flex-shrink-0"
                />
                <div>
                  <span className="font-medium text-sm text-text-primary">{slot.label}</span>
                  <span className="text-text-muted text-xs ml-2">({slot.duration_minutes} min)</span>
                </div>
              </label>
            ))}
          </div>
          {selectedId === null && (
            <p className="text-xs text-accent-warning mt-1">Please select a time slot before approving.</p>
          )}
        </div>
      )}
    </div>
  )
}

function ProposalDraft({ d, setField }: { d: Record<string, unknown>; setField: SetField }) {
  const sec = (d.sections as Record<string, string>) ?? {}
  const sectionKeys: Array<{ key: string; label: string; rows: number }> = [
    { key: 'offer_summary', label: 'Offer Summary', rows: 3 },
    { key: 'mortgage_breakdown', label: 'Mortgage Breakdown', rows: 3 },
    { key: 'closing_details', label: 'Closing Details', rows: 2 },
    { key: 'contingencies', label: 'Contingencies', rows: 3 },
    { key: 'additional_notes', label: 'Additional Notes', rows: 2 },
    { key: 'next_steps', label: 'Next Steps', rows: 3 },
  ]

  return (
    <div className="space-y-3">
      {!!d.property_label && <ReadRow label="Property" value={d.property_label as string} bold />}
      <EditInput label="Send To" value={(d.recipient_email as string) || ''} onChange={(v) => setField(['recipient_email'], v)} type="email" placeholder="client@example.com" />
      <EditInput label="Offered Price" value={(d.offered_price as string) || ''} onChange={(v) => setField(['offered_price'], v)} type="number" placeholder="e.g. 450000" />
      <EditInput label="Closing Date" value={(d.closing_date as string) || ''} onChange={(v) => setField(['closing_date'], v)} type="date" />
      <EditInput label="Mortgage Amt" value={(d.mortgage_amount as string) || ''} onChange={(v) => setField(['mortgage_amount'], v)} type="number" />
      <EditInput label="Rate %" value={(d.mortgage_rate_pct as string) || ''} onChange={(v) => setField(['mortgage_rate_pct'], v)} type="number" placeholder="e.g. 6.75" />
      <EditInput label="Term (years)" value={String(d.mortgage_term_years ?? '')} onChange={(v) => setField(['mortgage_term_years'], v)} type="number" />
      <EditInput label="Closing Costs" value={(d.closing_costs as string) || ''} onChange={(v) => setField(['closing_costs'], v)} type="number" />
      <div className="border-t border-bg-tertiary pt-3 space-y-3">
        <p className="text-xs font-semibold text-text-muted uppercase">Narrative Sections</p>
        {sectionKeys.map(({ key, label, rows }) => (
          sec[key] !== undefined && (
            <EditTextarea
              key={key}
              label={label}
              value={sec[key] || ''}
              onChange={(v) => setField(['sections', key], v)}
              rows={rows}
            />
          )
        ))}
      </div>
    </div>
  )
}

function DealAdvanceDraft({ d, setField }: { d: Record<string, unknown>; setField: SetField }) {
  return (
    <div className="space-y-3">
      {!!d.deal_name && <ReadRow label="Deal" value={d.deal_name as string} bold />}
      <div className="grid grid-cols-[140px_1fr] gap-2 items-start">
        <span className="text-text-muted font-medium text-sm pt-1.5">Next Stage</span>
        <select
          className="input text-sm py-1.5"
          value={(d.recommended_stage as string) || ''}
          onChange={(e) => setField(['recommended_stage'], e.target.value)}
        >
          <option value="">— select stage —</option>
          {RE_STAGES.map((s) => <option key={s} value={s}>{s}</option>)}
        </select>
      </div>
      <EditTextarea label="Reasoning" value={(d.reasoning as string) || ''} onChange={(v) => setField(['reasoning'], v)} rows={3} />
      <EditTextarea label="Next Steps" value={(d.next_steps as string) || ''} onChange={(v) => setField(['next_steps'], v)} rows={3} />
    </div>
  )
}

function OpportunityDraft({ d, setField }: { d: Record<string, unknown>; setField: SetField }) {
  const label = (d.contact_name as string) || (d.deal_name as string) || ''
  const property = (d.property_label as string) || ''
  const daysVal = d.days_inactive !== undefined ? `${d.days_inactive} days` : d.days_stale !== undefined ? `${d.days_stale} days` : undefined
  const issueText = (d.issue as string) || (d.reason as string) || ''
  return (
    <div className="space-y-3">
      {!!label && <ReadRow label="Prospect" value={label} bold />}
      {!!property && <ReadRow label="Property" value={property} />}
      {!!d.email && <ReadRow label="Email" value={d.email as string} />}
      {!!d.lead_source && <ReadRow label="Source" value={(d.lead_source as string).replace(/_/g, ' ')} />}
      <ReadRow label="Inactive" value={daysVal} />
      <div className="grid grid-cols-[140px_1fr] gap-2 items-start">
        <span className="text-text-muted font-medium text-sm pt-1.5">Risk Level</span>
        <select
          className="input text-sm py-1.5"
          value={(d.risk_level as string) || ''}
          onChange={(e) => setField(['risk_level'], e.target.value)}
        >
          {['low', 'medium', 'high'].map((r) => <option key={r} value={r}>{r.toUpperCase()}</option>)}
        </select>
      </div>
      <EditTextarea label="Issue" value={issueText} onChange={(v) => setField(['issue'], v)} rows={2} />
      <EditTextarea label="Recommended Action" value={(d.recommended_action as string) || ''} onChange={(v) => setField(['recommended_action'], v)} rows={2} />
    </div>
  )
}

// ── Read-only summary (list view + non-pending modal) ─────────────────────────

function PayloadSummary({ approval }: { approval: Approval }) {
  const d: Record<string, unknown> = (approval.draft_content ?? (approval as unknown as Record<string, unknown>).content ?? {}) as Record<string, unknown>
  const at = approval.action_type

  if (at === 'send_email') return (
    <div className="space-y-2 text-sm">
      <ReadRow label="To" value={d.to as string} />
      <ReadRow label="Subject" value={d.subject as string} bold />
      {!!d.body_text && <ReadBlock>{d.body_text as string}</ReadBlock>}
    </div>
  )

  if (at === 'send_sms') return (
    <div className="space-y-2 text-sm">
      <ReadRow label="To" value={d.to as string} />
      {!!d.body && <ReadBlock>{d.body as string}</ReadBlock>}
    </div>
  )

  if (at === 'send_nurture') {
    const email = (d.email as Record<string, string>) ?? {}
    const sms = (d.sms as Record<string, string>) ?? {}
    return (
      <div className="space-y-2 text-sm">
        <ReadRow label="Contact" value={d.contact_name as string} bold />
        <ReadRow label="Email to" value={email.to} />
        <ReadRow label="Subject" value={email.subject} />
        <ReadRow label="SMS to" value={sms.to || '(no phone)'} />
      </div>
    )
  }

  if (at === 'calendar_event') {
    const slots = (d.proposed_slots as Array<{ label: string }>) ?? []
    return (
      <div className="space-y-2 text-sm">
        <ReadRow label="Title" value={d.title as string} bold />
        <ReadRow label="Location" value={d.location as string} />
        <ReadRow label="Attendees" value={(d.attendees as string[] | undefined)?.join(', ')} />
        {slots.length > 0 && (
          <div>
            <p className="text-text-muted font-medium text-xs mb-1">Available slots:</p>
            <ul className="space-y-1">
              {slots.map((s, i) => (
                <li key={i} className="text-xs text-text-secondary bg-bg-primary rounded px-2 py-1 border border-bg-tertiary">{s.label}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    )
  }

  if (at === 'proposal_draft') {
    const sec = (d.sections as Record<string, string>) ?? {}
    return (
      <div className="space-y-2 text-sm">
        <ReadRow label="Property" value={d.property_label as string} bold />
        <ReadRow label="Offered" value={d.offered_price ? `${d.currency ?? 'USD'} ${d.offered_price}` : undefined} />
        <ReadRow label="Closing" value={d.closing_date as string} />
        {sec.offer_summary && <ReadBlock>{sec.offer_summary}</ReadBlock>}
      </div>
    )
  }

  if (at === 'advance_deal') return (
    <div className="space-y-2 text-sm">
      <ReadRow label="Deal" value={d.deal_name as string} bold />
      <ReadRow label="Next Stage" value={d.recommended_stage as string} />
      {!!d.reasoning && <ReadBlock>{d.reasoning as string}</ReadBlock>}
    </div>
  )

  if (at === 'flag_opportunity') {
    const colors: Record<string, string> = { high: 'text-red-500', medium: 'text-yellow-500', low: 'text-green-500' }
    const subject = (d.contact_name as string) || (d.deal_name as string) || '—'
    const detail = (d.property_label as string) || ''
    const issueText = (d.issue as string) || (d.reason as string) || ''
    return (
      <div className="space-y-2 text-sm">
        <ReadRow label="Prospect" value={subject} bold />
        {!!detail && <ReadRow label="Property" value={detail} />}
        <div className="grid grid-cols-[120px_1fr] gap-2">
          <span className="text-text-muted font-medium">Risk</span>
          <span className={`font-semibold uppercase text-xs ${colors[(d.risk_level as string) ?? ''] ?? 'text-text-primary'}`}>{d.risk_level as string}</span>
        </div>
        {!!issueText && <ReadBlock>{issueText}</ReadBlock>}
      </div>
    )
  }

  return (
    <pre className="text-xs text-text-secondary whitespace-pre-wrap max-h-40 overflow-y-auto bg-bg-primary rounded p-3 border border-bg-tertiary">
      {JSON.stringify(d, null, 2)}
    </pre>
  )
}

// ── Editable draft dispatcher ──────────────────────────────────────────────────

function EditableDraft({
  approval,
  editedDraft,
  setField,
  selectedChannel,
  onChannelChange,
}: {
  approval: Approval
  editedDraft: Record<string, unknown>
  setField: SetField
  selectedChannel: string
  onChannelChange: (ch: string) => void
}) {
  const at = approval.action_type
  if (at === 'send_email') return <EmailDraft d={editedDraft} setField={setField} />
  if (at === 'send_sms') return <SmsDraft d={editedDraft} setField={setField} />
  if (at === 'send_nurture') return <NurtureDraft d={editedDraft} setField={setField} selectedChannel={selectedChannel} onChannelChange={onChannelChange} />
  if (at === 'calendar_event') return <CalendarDraft d={editedDraft} setField={setField} />
  if (at === 'proposal_draft') return <ProposalDraft d={editedDraft} setField={setField} />
  if (at === 'advance_deal') return <DealAdvanceDraft d={editedDraft} setField={setField} />
  if (at === 'flag_opportunity') return <OpportunityDraft d={editedDraft} setField={setField} />
  return <PayloadSummary approval={approval} />
}

// ── Main page ──────────────────────────────────────────────────────────────────

export function Approvals() {
  const [selectedApproval, setSelectedApproval] = React.useState<Approval | null>(null)
  const [isDetailOpen, setIsDetailOpen] = React.useState(false)
  const [filterStatus, setFilterStatus] = React.useState<string>('pending')
  const [deciding, setDeciding] = React.useState(false)
  const [rejectionNote, setRejectionNote] = React.useState('')
  const [showRejectForm, setShowRejectForm] = React.useState(false)
  const [reverting, setReverting] = React.useState(false)
  const [selectedChannel, setSelectedChannel] = React.useState<string>('email')
  const [editedDraft, setEditedDraft] = React.useState<Record<string, unknown>>({})
  const queryClient = useQueryClient()

  const setField: SetField = React.useCallback((path, value) => {
    setEditedDraft((prev) => {
      // Clone top level
      const copy: Record<string, unknown> = { ...prev }
      if (path.length === 1) {
        copy[path[0]!] = value
      } else if (path.length === 2) {
        copy[path[0]!] = { ...(copy[path[0]!] as Record<string, unknown> ?? {}), [path[1]!]: value }
      } else if (path.length === 3) {
        const l1 = { ...(copy[path[0]!] as Record<string, unknown> ?? {}) }
        l1[path[1]!] = { ...(l1[path[1]!] as Record<string, unknown> ?? {}), [path[2]!]: value }
        copy[path[0]!] = l1
      }
      return copy
    })
  }, [])

  const openModal = (approval: Approval) => {
    setSelectedApproval(approval)
    setIsDetailOpen(true)
    setShowRejectForm(false)
    setRejectionNote('')
    const d = approval.draft_content ?? {}
    setEditedDraft(JSON.parse(JSON.stringify(d)) as Record<string, unknown>)
    setSelectedChannel((d as Record<string, unknown>).selected_channel as string ?? 'email')
  }

  const closeModal = () => {
    setIsDetailOpen(false)
    setSelectedApproval(null)
    setShowRejectForm(false)
    setRejectionNote('')
    setEditedDraft({})
    setSelectedChannel('email')
  }

  const { data: approvalsPage, isLoading, refetch } = useQuery<unknown>({
    queryKey: ['approvals'],
    queryFn: async () => {
      try { return await api.get('/api/v1/approvals') } catch {
        const demo = await import('@/data/demoApprovals.json')
        return demo.default
      }
    },
    refetchInterval: 10000,
  })

  const approvals: Approval[] = Array.isArray(approvalsPage)
    ? approvalsPage as Approval[]
    : (approvalsPage as { items?: Approval[] })?.items ?? []

  const filteredApprovals = filterStatus === 'all'
    ? approvals
    : approvals.filter((a) => a.status === filterStatus)

  const pendingCount = approvals.filter((a) => a.status === 'pending').length

  const handleRevert = async () => {
    if (!selectedApproval) return
    setReverting(true)
    try {
      await api.post(`/api/v1/approvals/${selectedApproval.id}/revert`, {})
      await refetch()
      closeModal()
    } catch (err) { console.error('Revert error', err) }
    finally { setReverting(false) }
  }

  const handleDecide = async (approved: boolean) => {
    if (!selectedApproval) return
    setDeciding(true)
    try {
      await api.post(`/api/v1/approvals/${selectedApproval.id}/decide`, {
        approved,
        feedback: approved ? '' : (rejectionNote || 'Rejected via Approvals queue.'),
        // Always include edited_content so reviewer changes are persisted
        edited_content: editedDraft,
        ...(selectedApproval.action_type === 'send_nurture' && approved
          ? { selected_channel: selectedChannel }
          : {}),
      })
      await refetch()
      await queryClient.invalidateQueries({ queryKey: ['ai-runs'] })
      closeModal()
    } catch (err) { console.error('Decision error', err) }
    finally { setDeciding(false) }
  }

  return (
    <main className="p-8 bg-bg-primary min-h-screen">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-text-primary mb-1">Approvals Queue</h1>
        <p className="text-text-secondary">
          {pendingCount > 0
            ? `${pendingCount} item${pendingCount > 1 ? 's' : ''} waiting for your review`
            : 'All caught up — no pending approvals'}
        </p>
      </div>

      {/* Filter tabs */}
      <div className="flex gap-2 mb-6">
        {(['pending', 'approved', 'rejected', 'all'] as const).map((status) => {
          const count = status === 'all' ? approvals.length : approvals.filter((a) => a.status === status).length
          return (
            <button
              key={status}
              onClick={() => setFilterStatus(status)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-1.5 ${
                filterStatus === status
                  ? 'bg-accent-primary text-white'
                  : 'bg-bg-secondary text-text-secondary hover:text-text-primary border border-bg-tertiary'
              }`}
            >
              {status.charAt(0).toUpperCase() + status.slice(1)}
              {count > 0 && (
                <span className={`text-xs px-1.5 py-0.5 rounded-full ${filterStatus === status ? 'bg-white/20' : 'bg-bg-tertiary'}`}>
                  {count}
                </span>
              )}
            </button>
          )
        })}
      </div>

      {/* Approval list */}
      <div className="space-y-3">
        {isLoading ? (
          <div className="card p-12 text-center"><p className="text-sm text-text-muted">Loading…</p></div>
        ) : filteredApprovals.length === 0 ? (
          <div className="card p-12 text-center">
            <div className="w-12 h-12 rounded-full bg-accent-success/10 flex items-center justify-center mx-auto mb-3">
              <CheckCircle2 className="w-6 h-6 text-accent-success" />
            </div>
            <p className="text-sm text-text-muted">
              {filterStatus === 'pending' ? 'No pending approvals' : `No ${filterStatus} approvals`}
            </p>
          </div>
        ) : (
          filteredApprovals.map((approval) => {
            const agentKey = approval.agent_name?.toLowerCase().replace(/\s+/g, '_') ?? ''
            const agentLabel = AGENT_LABELS[agentKey] ?? approval.agent_name ?? 'AI Agent'
            return (
              <div
                key={approval.id}
                onClick={() => openModal(approval)}
                className={`card p-4 hover:shadow-card-hover transition-shadow cursor-pointer border-l-4 ${
                  approval.status === 'pending' ? 'border-l-accent-warning' :
                  approval.status === 'approved' ? 'border-l-accent-success' : 'border-l-accent-danger'
                }`}
              >
                <div className="flex items-start justify-between gap-4">
                  <div className="flex items-start gap-3 flex-1 min-w-0">
                    <div className="flex-shrink-0 mt-0.5 w-8 h-8 rounded-lg bg-bg-tertiary flex items-center justify-center">
                      <AgentIcon agentKey={agentKey} className="w-4 h-4 text-text-secondary" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1 flex-wrap">
                        <span className="font-semibold text-text-primary text-sm">{agentLabel}</span>
                        <Badge variant={
                          approval.status === 'pending' ? 'warning' :
                          approval.status === 'approved' ? 'success' : 'danger'
                        }>
                          {approval.status}
                        </Badge>
                        <span className="px-2 py-0.5 bg-bg-tertiary rounded text-xs text-text-muted capitalize flex items-center gap-1">
                          <ActionIcon actionType={approval.action_type} className="w-3 h-3" /> {approval.action_type}
                        </span>
                      </div>
                      {(() => {
                        const d = approval.draft_content as Record<string, unknown> | undefined
                        const propLabel = d?.property_label as string | undefined
                          || d?.contact_name as string | undefined
                          || (d?.email as Record<string,unknown>)?.to as string | undefined
                          || d?.deal_name as string | undefined
                          || d?.to as string | undefined
                        const preview = d?.subject as string | undefined
                          || d?.body as string | undefined
                          || d?.title as string | undefined
                          || d?.issue as string | undefined
                          || d?.reasoning as string | undefined
                          || d?.reason as string | undefined
                        return (
                          <div className="mt-0.5 flex flex-col gap-0.5">
                            {propLabel && (
                              <span className="text-[11px] font-semibold text-accent-primary truncate max-w-sm">{propLabel}</span>
                            )}
                            {preview && (
                              <span className="text-xs text-text-muted truncate max-w-lg">{String(preview).substring(0, 100)}</span>
                            )}
                          </div>
                        )
                      })()}
                    </div>
                  </div>
                  <div className="text-right flex-shrink-0">
                    <p className="text-xs text-text-muted">{fmtDate(approval.created_at)}</p>
                    {approval.status === 'pending' && (
                      <p className="text-xs text-accent-warning font-medium mt-1">Click to edit & review →</p>
                    )}
                  </div>
                </div>
              </div>
            )
          })
        )}
      </div>

      {/* Detail Modal */}
      {selectedApproval && (
        <Modal
          isOpen={isDetailOpen}
          onClose={closeModal}
          title={`${AGENT_LABELS[selectedApproval.agent_name?.toLowerCase().replace(/\s+/g, '_') ?? ''] ?? selectedApproval.agent_name} — Review`}
          size="2xl"
        >
          <div className="space-y-5">
            {/* Meta row */}
            <div className="grid grid-cols-2 gap-3 text-sm bg-bg-secondary rounded-lg p-3">
              <div>
                <p className="text-xs text-text-muted mb-0.5">Agent</p>
                <p className="font-medium text-text-primary flex items-center gap-1.5">
                  <AgentIcon agentKey={selectedApproval.agent_name?.toLowerCase().replace(/\s+/g, '_') ?? ''} className="w-4 h-4" />
                  {AGENT_LABELS[selectedApproval.agent_name?.toLowerCase().replace(/\s+/g, '_') ?? ''] ?? selectedApproval.agent_name}
                </p>
              </div>
              <div>
                <p className="text-xs text-text-muted mb-0.5">Type</p>
                <p className="font-medium text-text-primary capitalize">{selectedApproval.action_type.replace(/_/g, ' ')}</p>
              </div>
              <div>
                <p className="text-xs text-text-muted mb-0.5">Status</p>
                <Badge variant={
                  selectedApproval.status === 'pending' ? 'warning' :
                  selectedApproval.status === 'approved' ? 'success' : 'danger'
                }>
                  {selectedApproval.status}
                </Badge>
              </div>
              <div>
                <p className="text-xs text-text-muted mb-0.5">Created</p>
                <p className="text-text-secondary text-xs">{fmtDate(selectedApproval.created_at)}</p>
              </div>
            </div>

            {/* Draft content — editable when pending, read-only otherwise */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <p className="text-xs font-semibold text-text-muted uppercase">
                  {selectedApproval.status === 'pending' ? 'Edit & Review Draft' : 'Draft Content'}
                </p>
                {selectedApproval.status === 'pending' && (
                  <span className="text-xs text-text-muted italic">Changes saved when you approve</span>
                )}
              </div>
              {selectedApproval.status === 'pending' ? (
                <EditableDraft
                  approval={selectedApproval}
                  editedDraft={editedDraft}
                  setField={setField}
                  selectedChannel={selectedChannel}
                  onChannelChange={(ch) => {
                    setSelectedChannel(ch)
                    setField(['selected_channel'], ch)
                  }}
                />
              ) : (
                <PayloadSummary approval={selectedApproval} />
              )}
            </div>

            {/* Compliance results */}
            {selectedApproval.compliance_results?.length > 0 && (
              <div>
                <p className="text-xs font-semibold text-text-muted uppercase mb-2">Compliance Check</p>
                <div className="space-y-1">
                  {selectedApproval.compliance_results.map((cr, i) => (
                    <div key={i} className={`flex items-start gap-2 text-xs p-2 rounded ${cr.passed ? 'bg-green-500/10' : 'bg-red-500/10'}`}>
                      {cr.passed ? <CheckCircle2 className="w-3.5 h-3.5 text-accent-success flex-shrink-0 mt-0.5" /> : <XCircle className="w-3.5 h-3.5 text-accent-danger flex-shrink-0 mt-0.5" />}
                      <div>
                        <span className="font-medium">{cr.rule}</span>
                        {cr.reason && <p className="text-text-muted mt-0.5">{cr.reason}</p>}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Action buttons */}
            <div className="border-t border-bg-tertiary pt-4 space-y-3">
              {selectedApproval.status === 'pending' ? (
                <>
                  {showRejectForm && (
                    <div>
                      <label className="text-xs font-medium text-text-primary block mb-1">Rejection reason (optional):</label>
                      <textarea
                        className="input w-full text-xs"
                        rows={2}
                        placeholder="e.g. Change the tone, update the recipient list…"
                        value={rejectionNote}
                        onChange={(e) => setRejectionNote(e.target.value)}
                      />
                    </div>
                  )}
                  <div className="flex gap-3">
                    {!showRejectForm ? (
                      <>
                        <Button variant="success" disabled={deciding} onClick={() => handleDecide(true)}>
                          <CheckCircle2 className="w-3.5 h-3.5 mr-1.5" />
                          {deciding ? 'Approving…' : 'Approve & Send'}
                        </Button>
                        <Button variant="danger" disabled={deciding} onClick={() => setShowRejectForm(true)}>
                          <XCircle className="w-3.5 h-3.5 mr-1.5" /> Reject
                        </Button>
                      </>
                    ) : (
                      <>
                        <Button variant="danger" disabled={deciding} onClick={() => handleDecide(false)}>
                          {deciding ? 'Rejecting…' : 'Confirm Reject'}
                        </Button>
                        <Button variant="secondary" onClick={() => { setShowRejectForm(false); setRejectionNote('') }}>
                          Cancel
                        </Button>
                      </>
                    )}
                  </div>
                </>
              ) : (
                <div className="flex items-center gap-3">
                  <span className={`text-sm font-medium flex items-center gap-1.5 ${selectedApproval.status === 'approved' ? 'text-accent-success' : 'text-accent-danger'}`}>
                    {selectedApproval.status === 'approved' ? <CheckCircle2 className="w-4 h-4" /> : <XCircle className="w-4 h-4" />}
                    {selectedApproval.status === 'approved' ? 'Approved' : 'Rejected'}
                    {selectedApproval.decided_at && (
                      <span className="text-text-muted font-normal ml-2 text-xs">
                        {fmtDate(selectedApproval.decided_at)}
                      </span>
                    )}
                  </span>
                  <Button variant="secondary" disabled={reverting} onClick={handleRevert}>
                    {reverting ? 'Reverting…' : '↩ Revert to Pending'}
                  </Button>
                </div>
              )}
            </div>
          </div>
        </Modal>
      )}
    </main>
  )
}
