import { useQuery, useQueryClient } from '@tanstack/react-query'
import React from 'react'
import { api } from '@/lib/api'
import type { AIRun } from '@/types'
import { Badge, Button, Modal } from '@/components/shared'
import {
  Target, Search, Heart, Radio, FileText, BarChart2, CalendarCheck, ShieldCheck, Bot,
  AlertTriangle, AlertOctagon, Clock, Mail, MessageSquare, CheckCircle2, XCircle,
  Zap, Activity, DollarSign, ChevronRight, MapPin, Play, Cpu,
  TrendingUp, Eye, RefreshCw, type LucideIcon,
} from 'lucide-react'

type AutoMode = 'Full Auto' | 'HITL' | 'Blocking'

interface AgentDef {
  id: string; icon: LucideIcon; title: string; subtitle: string; description: string
  mode: AutoMode; trigger_event: string; goalTemplate: string
  fields?: { key: string; label: string; placeholder: string; required?: boolean }[]
}

const AGENTS: AgentDef[] = [
  {
    id: 'lead_qualifier', icon: Target,
    title: 'LeadQualifier', subtitle: 'Buyer qualification scoring',
    description: 'Automatically scores every new buyer lead — is the budget real, is the timeline genuine, do they have pre-approval? Fires on every inbound lead from AcufyHomes and routes hot leads to the top of your call list.',
    mode: 'Full Auto', trigger_event: 'new_lead',
    goalTemplate: 'Qualify buyer lead — verify budget, timeline, and pre-approval status',
    fields: [{ key: 'contact', label: 'Buyer Name or Email', placeholder: 'jane.smith@gmail.com', required: true }],
  },
  {
    id: 'researcher', icon: Search,
    title: 'Property Researcher', subtitle: 'Neighborhood & comp analysis',
    description: 'Researches neighborhoods, school ratings, comparable sales, and tax history for a property a buyer is interested in. Saves findings directly to the contact record so you walk into every conversation informed.',
    mode: 'Full Auto', trigger_event: 'manual',
    goalTemplate: 'Research neighborhood, schools, and comparable sales for property',
    fields: [
      { key: 'address',  label: 'Property Address',   placeholder: '123 Oak Lane, Dallas TX',    required: true },
      { key: 'contact',  label: 'Buyer Name (optional)', placeholder: 'Jane Smith — attach to their record' },
    ],
  },
  {
    id: 'nurturer', icon: Heart,
    title: 'Nurturer', subtitle: 'Follow-up emails & SMS',
    description: 'Drafts personalised follow-up emails and SMS messages — after a showing, when a new match hits the market, or when a buyer goes quiet. Every draft lands in Approvals for your review before anything sends.',
    mode: 'HITL', trigger_event: 'manual',
    goalTemplate: 'Draft personalised property match email and follow-up sequence for buyer',
    fields: [
      { key: 'contact_name',  label: 'Buyer Name',    placeholder: 'Jane Smith',          required: true },
      { key: 'contact_email', label: 'Buyer Email',   placeholder: 'jane@gmail.com',      required: true },
      { key: 'segment',       label: 'Context',       placeholder: 'e.g. Toured 3 homes last week, liked the Frisco one most' },
    ],
  },
  {
    id: 'opportunity_watch', icon: Radio,
    title: 'Market Watch', subtitle: 'Listing & price-drop alerts',
    description: 'Monitors the MLS for new listings and price drops that match your active buyers\' criteria. Creates instant notifications so you can be the first agent to call — response time is everything in real estate.',
    mode: 'Full Auto', trigger_event: 'scheduled',
    goalTemplate: 'Monitor MLS for new listings and price drops matching buyer criteria',
    fields: [{ key: 'contact', label: 'Buyer to Match (or leave blank for all)', placeholder: 'Jane Smith, or leave blank' }],
  },
  {
    id: 'proposal', icon: FileText,
    title: 'CMA Generator', subtitle: 'Comparative market analysis',
    description: 'Generates a Comparative Market Analysis or buyer presentation from deal data and MLS comps. Saves the document to the deal record. Use before listing appointments or buyer consultations — does not send automatically.',
    mode: 'Full Auto', trigger_event: 'deal_created',
    goalTemplate: 'Generate CMA report with comparable sales for deal',
    fields: [{ key: 'deal', label: 'Deal / Property Name', placeholder: '123 Oak Lane — Smith Buyers', required: true }],
  },
  {
    id: 'deal_orchestrator', icon: BarChart2,
    title: 'Deal Orchestrator', subtitle: 'Pipeline stage progression',
    description: 'Tracks deal milestones (Showing → Offer → Under Contract → Closing), chases missing documents, flags stalled transactions, and proposes next steps. Every stage move requires your approval before it is committed.',
    mode: 'HITL', trigger_event: 'deal_updated',
    goalTemplate: 'Review deal milestones and advance pipeline stage with next-step recommendations',
    fields: [{ key: 'deal', label: 'Deal Name', placeholder: '123 Oak Lane — Smith Buyers', required: true }],
  },
  {
    id: 'scheduler', icon: CalendarCheck,
    title: 'Showing Scheduler', subtitle: 'Tour & meeting booking',
    description: 'Proposes showing appointment times based on buyer and agent availability via Google Calendar. Drafts the confirmation message for your approval before anything is sent to the buyer.',
    mode: 'HITL', trigger_event: 'manual',
    goalTemplate: 'Schedule property showing appointment and send buyer confirmation',
    fields: [
      { key: 'contact',  label: 'Buyer Email',       placeholder: 'jane@gmail.com',            required: true },
      { key: 'address',  label: 'Property Address',  placeholder: '123 Oak Lane, Dallas TX',   required: true },
      { key: 'duration', label: 'Showing Duration',  placeholder: '30 minutes' },
    ],
  },
  {
    id: 'compliance', icon: ShieldCheck,
    title: 'Compliance Guard', subtitle: 'Fair Housing & MLS rules',
    description: 'Reviews every outgoing email, SMS, and document against Fair Housing Act rules and MLS advertising guidelines before it leaves the system. Blocking — nothing bypasses this node.',
    mode: 'Blocking', trigger_event: 'automatic',
    goalTemplate: 'Run Fair Housing and MLS compliance check on pending communications',
    fields: [],
  },
]

const MODE: Record<AutoMode, { color: string; bg: string; border: string; dot: string; badge: 'ai' | 'warning' | 'danger' }> = {
  'Full Auto': { color: '#7a5f33', bg: 'rgba(166,139,91,0.10)', border: 'rgba(166,139,91,0.25)', dot: '#A68B5B', badge: 'ai' },
  'HITL':      { color: '#92530d', bg: 'rgba(217,119,6,0.08)',  border: 'rgba(217,119,6,0.22)',  dot: '#d97706', badge: 'warning' },
  'Blocking':  { color: '#8b2020', bg: 'rgba(185,55,55,0.08)',  border: 'rgba(185,55,55,0.20)',  dot: '#b93737', badge: 'danger' },
}

// ── Activity step renderer ─────────────────────────────────────────────────────
function ActivityStep({ item, index }: { item: any; index: number }) {
  const isError   = !!item.error
  const isPassed  = item.status === 'passed' || item.status === 'qualified' || item.status === 'complete'
  const isWarning = item.status === 'skipped' || item.status === 'not_found'

  const dotColor = isError ? '#b93737' : isPassed ? '#109664' : isWarning ? '#d97706' : '#A68B5B'
  const agentDef = AGENTS.find((a) => a.id === item.agent)

  return (
    <div className="relative flex gap-3">
      {/* Timeline line */}
      <div className="flex flex-col items-center flex-shrink-0">
        <div className="w-7 h-7 rounded-full flex items-center justify-center z-10"
          style={{ background: `${dotColor}18`, border: `1.5px solid ${dotColor}40` }}>
          {agentDef ? <agentDef.icon className="w-3.5 h-3.5" style={{ color: dotColor }} />
            : <Cpu className="w-3.5 h-3.5" style={{ color: dotColor }} />}
        </div>
        <div className="w-px flex-1 mt-1" style={{ background: 'rgba(30,48,92,0.08)', minHeight: 8 }} />
      </div>

      <div className="flex-1 pb-3 min-w-0">
        <div className="flex items-center gap-2 flex-wrap mb-1">
          <span className="text-xs font-bold" style={{ color: '#1E305C' }}>
            {agentDef?.title ?? item.agent ?? `Step ${index + 1}`}
          </span>
          {item.action && (
            <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded" style={{ background: 'rgba(30,48,92,0.07)', color: '#5a6a8a' }}>
              {item.action}
            </span>
          )}
          {item.status && (
            <span className="text-[10px] font-bold px-1.5 py-0.5 rounded-full"
              style={{ background: `${dotColor}18`, color: dotColor }}>
              {item.status}
            </span>
          )}
        </div>

        {item.note     && <p className="text-xs text-text-secondary mt-0.5 leading-relaxed">{item.note}</p>}
        {item.reason   && <p className="text-xs text-text-secondary mt-0.5 italic leading-relaxed">"{item.reason}"</p>}
        {item.feedback && <p className="text-xs text-text-secondary mt-0.5 italic">Feedback: "{item.feedback}"</p>}
        {item.contact_name && item.qualification_score != null && (
          <p className="text-xs mt-0.5">
            <span className="font-semibold text-text-primary">{item.contact_name}</span>
            <span className="text-text-muted ml-1">· Score {item.qualification_score} · Stage: </span>
            <span className="font-semibold" style={{ color: '#A68B5B' }}>{item.new_stage}</span>
          </p>
        )}
        {item.output && typeof item.output === 'object' && Object.keys(item.output).length > 0 && (
          <div className="mt-1.5 rounded-lg p-2 text-[11px] font-mono text-text-secondary overflow-x-auto"
            style={{ background: 'rgba(30,48,92,0.04)', border: '1px solid rgba(30,48,92,0.06)' }}>
            {JSON.stringify(item.output, null, 2).substring(0, 400)}
          </div>
        )}
        {item.error && (
          <p className="text-xs font-medium mt-0.5" style={{ color: '#b93737' }}>{item.error}</p>
        )}
      </div>
    </div>
  )
}

// ── Run detail panel (used inside modal + inline) ──────────────────────────────
function RunDetail({ run, onApprove }: { run: AIRun; onApprove?: (approved: boolean, feedback?: string) => Promise<void> }) {
  const [showRejectForm, setShowRejectForm] = React.useState(false)
  const [feedback, setFeedback] = React.useState('')
  const [approving, setApproving] = React.useState(false)

  const handle = async (approved: boolean) => {
    if (!onApprove) return
    setApproving(true)
    try { await onApprove(approved, feedback) } finally { setApproving(false) }
  }

  const statusColors: Record<string, { bg: string; color: string }> = {
    complete:          { bg: 'rgba(16,150,100,0.10)', color: '#109664' },
    running:           { bg: 'rgba(166,139,91,0.12)', color: '#A68B5B' },
    awaiting_approval: { bg: 'rgba(217,119,6,0.10)',  color: '#d97706' },
    failed:            { bg: 'rgba(185,55,55,0.10)',  color: '#b93737' },
    pending:           { bg: 'rgba(30,48,92,0.08)',   color: '#1E305C' },
  }
  const sc = statusColors[run.status] ?? { bg: 'rgba(30,48,92,0.06)', color: '#5a6a8a' }
  const agentDef = AGENTS.find((a) => a.id === run.current_agent)
  const scratchpad: any[] = run.scratchpad ?? []
  const proposed: any[]   = run.proposed_actions ?? []

  return (
    <div className="space-y-5">
      {/* Goal */}
      <div className="rounded-xl p-4" style={{ background: 'rgba(30,48,92,0.04)', border: '1px solid rgba(30,48,92,0.08)' }}>
        <p className="text-[10px] font-bold uppercase tracking-widest text-text-muted mb-1.5">Goal</p>
        <p className="text-sm font-semibold text-text-primary leading-relaxed">{run.goal}</p>
      </div>

      {/* Meta grid */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {[
          { label: 'Status', content: (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-bold"
              style={{ background: sc.bg, color: sc.color }}>
              {run.status === 'awaiting_approval' ? 'Needs Approval' : run.status}
            </span>
          )},
          { label: 'Agent', content: (
            <span className="text-sm font-semibold text-text-primary flex items-center gap-1.5">
              {agentDef && <agentDef.icon className="w-3.5 h-3.5 flex-shrink-0" style={{ color: '#A68B5B' }} />}
              {agentDef?.title ?? run.current_agent ?? 'AI Agent'}
            </span>
          )},
          { label: 'Cost', content: <span className="font-mono text-sm text-text-primary">${(run.cost ?? 0).toFixed(4)}</span> },
          { label: 'Trigger', content: <span className="text-sm text-text-primary capitalize">{run.trigger_event ?? 'manual'}</span> },
        ].map(({ label, content }) => (
          <div key={label} className="rounded-lg p-3" style={{ background: 'white', border: '1px solid rgba(30,48,92,0.08)' }}>
            <p className="text-[10px] font-bold uppercase tracking-widest text-text-muted mb-1.5">{label}</p>
            {content}
          </div>
        ))}
      </div>

      {/* Property label if present */}
      {!!(run as any).property_label && (
        <div className="flex items-center gap-2 text-sm font-medium rounded-lg px-3 py-2.5"
          style={{ background: 'rgba(166,139,91,0.08)', border: '1px solid rgba(166,139,91,0.2)', color: '#7a5f33' }}>
          <MapPin className="w-4 h-4 flex-shrink-0" />
          {(run as any).property_label}
        </div>
      )}

      {/* HITL approval panel */}
      {run.status === 'awaiting_approval' && proposed.length > 0 && (
        <div className="rounded-xl overflow-hidden" style={{ border: '1px solid rgba(217,119,6,0.3)', background: 'rgba(217,119,6,0.04)' }}>
          <div className="px-4 py-3 flex items-center gap-2.5" style={{ borderBottom: '1px solid rgba(217,119,6,0.15)', background: 'rgba(217,119,6,0.06)' }}>
            <Clock className="w-4 h-4 text-accent-warning" />
            <p className="text-sm font-bold text-accent-warning">Awaiting your approval to send</p>
          </div>
          <div className="p-4 space-y-3">
            {proposed.map((action: any, i: number) => (
              <div key={i} className="bg-white rounded-lg border border-bg-tertiary p-4 text-sm">
                {action.type === 'draft_email' ? (
                  <div className="space-y-2">
                    <div className="flex items-center gap-2 mb-2">
                      <div className="w-7 h-7 rounded-lg bg-accent-primary/8 flex items-center justify-center">
                        <Mail className="w-4 h-4 text-accent-primary" />
                      </div>
                      <span className="font-bold text-text-primary">Email Draft</span>
                      <span className={`ml-auto text-[10px] font-bold px-2 py-0.5 rounded-full ${action.status === 'approved' ? 'text-accent-success bg-accent-success/10' : 'text-accent-warning bg-accent-warning/10'}`}>
                        {action.status ?? 'pending'}
                      </span>
                    </div>
                    <div className="space-y-1 text-xs">
                      <div className="flex gap-2"><span className="text-text-muted w-14 flex-shrink-0">To:</span><span className="font-medium">{action.content?.to}</span></div>
                      <div className="flex gap-2"><span className="text-text-muted w-14 flex-shrink-0">Subject:</span><span className="font-semibold text-text-primary">{action.content?.subject}</span></div>
                    </div>
                    {action.content?.body_text && (
                      <div className="mt-2 rounded-lg p-3 text-xs text-text-secondary whitespace-pre-wrap max-h-32 overflow-y-auto leading-relaxed"
                        style={{ background: 'rgba(30,48,92,0.03)', border: '1px solid rgba(30,48,92,0.06)' }}>
                        {action.content.body_text}
                      </div>
                    )}
                  </div>
                ) : action.type === 'draft_sms' ? (
                  <div className="space-y-2">
                    <div className="flex items-center gap-2 mb-2">
                      <div className="w-7 h-7 rounded-lg flex items-center justify-center" style={{ background: 'rgba(166,139,91,0.1)' }}>
                        <MessageSquare className="w-4 h-4" style={{ color: '#A68B5B' }} />
                      </div>
                      <span className="font-bold text-text-primary">SMS Draft</span>
                    </div>
                    <p className="text-xs text-text-muted">To: <span className="text-text-primary font-medium">{action.content?.to}</span></p>
                    <div className="rounded-lg p-3 text-xs text-text-secondary" style={{ background: 'rgba(30,48,92,0.03)' }}>
                      {action.content?.body}
                    </div>
                  </div>
                ) : (
                  <div>
                    <span className="font-medium text-accent-warning">{action.type}</span>
                    <pre className="text-text-secondary mt-2 text-[11px] whitespace-pre-wrap max-h-24 overflow-y-auto">{JSON.stringify(action.content ?? action, null, 2)}</pre>
                  </div>
                )}
              </div>
            ))}
          </div>
          {showRejectForm && (
            <div className="px-4 pb-3">
              <label className="text-xs font-semibold text-text-primary block mb-1.5">Rejection reason (optional)</label>
              <textarea className="input w-full text-xs" rows={2} placeholder="e.g. Change the tone to be more formal"
                value={feedback} onChange={(e) => setFeedback(e.target.value)} />
            </div>
          )}
          <div className="px-4 pb-4 flex gap-2.5">
            {!showRejectForm ? (
              <>
                <Button variant="primary" disabled={approving} onClick={() => handle(true)}>
                  <CheckCircle2 className="w-3.5 h-3.5 mr-1.5" />{approving ? 'Sending…' : 'Approve & Send'}
                </Button>
                <Button variant="secondary" disabled={approving} onClick={() => setShowRejectForm(true)}>
                  <XCircle className="w-3.5 h-3.5 mr-1.5" />Reject
                </Button>
              </>
            ) : (
              <>
                <Button variant="secondary" disabled={approving} onClick={() => handle(false)}>{approving ? 'Rejecting…' : 'Confirm Reject'}</Button>
                <Button variant="secondary" onClick={() => { setShowRejectForm(false); setFeedback('') }}>Cancel</Button>
              </>
            )}
          </div>
        </div>
      )}

      {/* Agent activity timeline */}
      {scratchpad.length > 0 && (
        <div>
          <p className="text-[10px] font-bold uppercase tracking-widest text-text-muted mb-3">Agent Activity Timeline</p>
          <div className="max-h-72 overflow-y-auto pr-1">
            {scratchpad.map((item, i) => <ActivityStep key={i} item={item} index={i} />)}
          </div>
        </div>
      )}

      {/* Non-pending proposed actions (read-only) */}
      {run.status !== 'awaiting_approval' && proposed.length > 0 && (
        <div>
          <p className="text-[10px] font-bold uppercase tracking-widest text-text-muted mb-2">Proposed Actions</p>
          <div className="space-y-2">
            {proposed.map((action: any, i: number) => (
              <div key={i} className="rounded-lg p-3 text-xs" style={{ background: 'rgba(30,48,92,0.03)', border: '1px solid rgba(30,48,92,0.07)' }}>
                <div className="flex items-center gap-2 mb-1">
                  <span className="font-bold text-text-primary capitalize">{action.type?.replace(/_/g, ' ')}</span>
                  {action.status && (
                    <span className={`font-bold text-[10px] px-1.5 py-0.5 rounded-full ${action.status === 'approved' ? 'bg-accent-success/10 text-accent-success' : action.status === 'rejected' ? 'bg-accent-danger/10 text-accent-danger' : 'bg-bg-tertiary text-text-muted'}`}>
                      {action.status}
                    </span>
                  )}
                </div>
                <pre className="text-text-secondary whitespace-pre-wrap max-h-24 overflow-y-auto font-mono">
                  {JSON.stringify(action.content ?? action, null, 2).substring(0, 400)}
                </pre>
              </div>
            ))}
          </div>
        </div>
      )}

      {scratchpad.length === 0 && proposed.length === 0 && run.status === 'complete' && (
        <div className="text-center py-6">
          <CheckCircle2 className="w-8 h-8 mx-auto mb-2 text-accent-success opacity-40" />
          <p className="text-xs text-text-muted">Run completed — no detailed activity recorded.</p>
        </div>
      )}
    </div>
  )
}

// ── Main page ──────────────────────────────────────────────────────────────────
export function AIConsole() {
  const [launchAgent, setLaunchAgent] = React.useState<AgentDef | null>(null)
  const [agentFields, setAgentFields] = React.useState<Record<string, string>>({})
  const [launching, setLaunching] = React.useState(false)
  const [launchError, setLaunchError] = React.useState<string | null>(null)
  const [selectedRun, setSelectedRun] = React.useState<AIRun | null>(null)
  const [isDetailOpen, setIsDetailOpen] = React.useState(false)
  const [runsPage, setRunsPage] = React.useState(1)
  const RUNS_PER_PAGE = 15
  const queryClient = useQueryClient()

  const { data: runs = [], isFetching } = useQuery({
    queryKey: ['ai-runs'],
    queryFn: async () => { const r = await api.get('/api/v1/ai/runs'); return Array.isArray(r) ? r : [] },
    refetchInterval: 5000,
  })

  const { data: runDetail } = useQuery({
    queryKey: ['ai-run-detail', selectedRun?.run_id],
    queryFn: () => api.get(`/api/v1/ai/runs/${selectedRun!.run_id}`) as Promise<AIRun>,
    enabled: !!selectedRun?.run_id && isDetailOpen,
    refetchInterval: selectedRun?.status === 'awaiting_approval' ? 3000 : 8000,
  })

  const detailRun: AIRun | null = (runDetail as AIRun) ?? selectedRun
  const runsArr       = runs as AIRun[]
  const activeRuns    = runsArr.filter((r) => r.status === 'running' || r.status === 'pending')
  const awaitingRuns  = runsArr.filter((r) => r.status === 'awaiting_approval')
  const totalCost     = runsArr.reduce((s, r) => s + (r.cost || 0), 0)
  const dailyBudget   = 5.0
  const spendPct      = Math.min((totalCost / dailyBudget) * 100, 100)

  const agentStatusMap = React.useMemo(() => {
    const map: Record<string, AIRun['status']> = {}
    for (const r of runsArr) { if (r.current_agent && !map[r.current_agent]) map[r.current_agent] = r.status }
    return map
  }, [runsArr])

  const handleLaunch = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!launchAgent) return
    setLaunching(true); setLaunchError(null)
    try {
      const ctx = Object.entries(agentFields).filter(([, v]) => v).map(([k, v]) => `${k}: ${v}`).join(', ')
      await api.post('/api/v1/ai/runs', {
        goal: ctx ? `${launchAgent.goalTemplate} — ${ctx}` : launchAgent.goalTemplate,
        trigger_event: launchAgent.trigger_event,
        context: { ...agentFields, agent_hint: launchAgent.id },
      })
      await queryClient.invalidateQueries({ queryKey: ['ai-runs'] })
      setLaunchAgent(null); setAgentFields({})
    } catch (err: any) {
      const detail = err?.response?.data?.detail ?? err?.detail ?? String(err)
      setLaunchError(err?.response?.status === 402 ? `Budget exceeded — ${detail}.` : `Launch failed: ${detail}`)
    } finally { setLaunching(false) }
  }

  const handleApprove = async (approved: boolean, feedback?: string) => {
    if (!detailRun) return
    await api.post(`/api/v1/ai/runs/${detailRun.run_id}/approve`, { approved, feedback: feedback || (approved ? '' : 'Rejected by user.') })
    await queryClient.invalidateQueries({ queryKey: ['ai-runs'] })
    await queryClient.invalidateQueries({ queryKey: ['ai-run-detail', detailRun.run_id] })
    await queryClient.invalidateQueries({ queryKey: ['approvals'] })
  }

  const statusBadge = (status: AIRun['status']) => (
    <Badge variant={status === 'complete' ? 'success' : status === 'awaiting_approval' ? 'warning' : status === 'failed' ? 'danger' : 'ai'}>
      {status === 'awaiting_approval' ? 'Needs Approval' : status}
    </Badge>
  )

  return (
    <main className="min-h-screen bg-bg-primary">

      {/* ── Hero ─────────────────────────────────────────────────────────────── */}
      <div className="relative overflow-hidden"
        style={{ background: 'linear-gradient(135deg, #152444 0%, #1E305C 55%, #1a2e56 100%)' }}>
        <div className="absolute inset-0 opacity-[0.035]"
          style={{ backgroundImage: 'radial-gradient(circle, #A68B5B 1px, transparent 1px)', backgroundSize: '30px 30px' }} />
        <div className="relative px-8 pt-10 pb-6">
          <div className="flex items-start justify-between gap-6 mb-6">
            <div>
              <div className="flex items-center gap-2.5 mb-3">
                <div className="w-9 h-9 rounded-xl flex items-center justify-center"
                  style={{ background: 'rgba(166,139,91,0.2)', border: '1px solid rgba(166,139,91,0.35)' }}>
                  <Bot className="w-5 h-5" style={{ color: '#C4A980' }} />
                </div>
                <span className="text-[10px] font-black tracking-widest uppercase px-3 py-1 rounded-full"
                  style={{ background: 'rgba(166,139,91,0.15)', color: '#C4A980', border: '1px solid rgba(166,139,91,0.25)' }}>
                  AI Command Center
                </span>
              </div>
              <h1 className="text-3xl font-black tracking-tight mb-1" style={{ color: '#F5F1EC' }}>AI Swarm</h1>
              <p className="text-sm max-w-xl leading-relaxed" style={{ color: 'rgba(196,196,220,0.6)' }}>
                Score buyers, draft follow-ups, book showings, and advance deals through every stage — your 8 AI agents run 24/7 so you can focus on closing.
              </p>
            </div>
            <div className="flex gap-3 flex-shrink-0">
              {([
                { label: 'Active', value: activeRuns.length, icon: Activity, c: '#A68B5B' },
                { label: 'Pending', value: awaitingRuns.length, icon: Clock, c: '#d97706' },
                { label: 'Spend', value: `$${totalCost.toFixed(3)}`, icon: DollarSign, c: '#C4A980' },
              ] as const).map(({ label, value, icon: Icon, c }) => (
                <div key={label} className="px-4 py-3 rounded-xl text-center min-w-[90px]"
                  style={{ background: 'rgba(255,255,255,0.07)', border: '1px solid rgba(166,139,91,0.16)' }}>
                  <Icon size={15} className="mx-auto mb-1.5" style={{ color: c }} />
                  <p className="text-base font-black leading-none mb-0.5" style={{ color: '#F5F1EC' }}>{value}</p>
                  <p className="text-[9px] font-bold tracking-wider uppercase" style={{ color: 'rgba(196,169,128,0.5)' }}>{label}</p>
                </div>
              ))}
            </div>
          </div>
          {/* Budget progress */}
          <div className="flex items-center gap-3">
            <div className="flex-1 h-1 rounded-full overflow-hidden" style={{ background: 'rgba(255,255,255,0.1)' }}>
              <div className="h-full rounded-full transition-all duration-700"
                style={{ width: `${spendPct}%`, background: spendPct >= 90 ? '#b93737' : spendPct >= 70 ? '#d97706' : 'linear-gradient(to right, #A68B5B, #C4A980)' }} />
            </div>
            <span className="text-[11px] font-semibold whitespace-nowrap" style={{ color: 'rgba(196,169,128,0.65)' }}>
              ${totalCost.toFixed(3)} / ${dailyBudget.toFixed(2)}
            </span>
          </div>
        </div>
      </div>

      <div className="px-8 py-8 space-y-8">

        {/* ── Alerts ─────────────────────────────────────────────────────────── */}
        {totalCost / dailyBudget >= 0.8 && (
          <div className="rounded-xl border p-4 flex items-center gap-3 text-sm"
            style={{ background: totalCost >= dailyBudget ? 'rgba(185,55,55,0.05)' : 'rgba(217,119,6,0.05)', borderColor: totalCost >= dailyBudget ? 'rgba(185,55,55,0.28)' : 'rgba(217,119,6,0.28)' }}>
            {totalCost >= dailyBudget ? <AlertOctagon className="w-4 h-4 text-accent-danger" /> : <AlertTriangle className="w-4 h-4 text-accent-warning" />}
            <p style={{ color: totalCost >= dailyBudget ? '#b93737' : '#d97706' }}>
              {totalCost >= dailyBudget ? `Daily budget reached — new launches are paused until midnight UTC.` : `AI spend at ${Math.round(spendPct)}% of today's $${dailyBudget.toFixed(2)} budget.`}
            </p>
          </div>
        )}
        {awaitingRuns.length > 0 && (
          <div className="rounded-xl border p-4 flex items-center gap-3"
            style={{ background: 'rgba(217,119,6,0.05)', borderColor: 'rgba(217,119,6,0.25)' }}>
            <div className="w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0" style={{ background: 'rgba(217,119,6,0.12)' }}>
              <Clock className="w-4 h-4 text-accent-warning" />
            </div>
            <div className="flex-1">
              <p className="text-sm font-bold text-accent-warning">{awaitingRuns.length} run{awaitingRuns.length > 1 ? 's' : ''} awaiting your approval</p>
              <p className="text-xs text-text-muted mt-0.5">HITL agents drafted outreach — review before they send.</p>
            </div>
            <Button variant="secondary" onClick={() => { setSelectedRun(awaitingRuns[0] ?? null); setIsDetailOpen(true) }}>
              Review <ChevronRight className="w-3.5 h-3.5" />
            </Button>
          </div>
        )}

        {/* ── RE Quick Actions ────────────────────────────────────────────────── */}
        {(() => {
          const [scoring, setScoring] = React.useState(false)
          const [scoreMsg, setScoreMsg] = React.useState<string | null>(null)

          const handleScoreLeads = async () => {
            setScoring(true); setScoreMsg(null)
            try {
              await api.post('/api/v1/ai/runs', {
                goal: 'Score and qualify all active buyer leads — check budget, timeline, and pre-approval status, then update lead_score and stage.',
                trigger_event: 'new_lead',
                context: { agent_hint: 'lead_qualifier' },
              })
              await queryClient.invalidateQueries({ queryKey: ['ai-runs'] })
              setScoreMsg('Scoring job queued — check Recent Runs below.')
            } catch (err: any) {
              setScoreMsg(`Failed: ${err?.response?.data?.detail ?? String(err)}`)
            } finally { setScoring(false) }
          }

          const quickActions = [
            {
              id: 'score',
              icon: Target,
              title: 'Score My Leads Now',
              desc: 'Run LeadQualifier across all active buyers — updates scores and hot-lead list instantly.',
              cta: scoring ? 'Running…' : 'Run Now',
              accent: '#1E305C',
              bg: 'rgba(30,48,92,0.05)',
              border: 'rgba(30,48,92,0.12)',
              onClick: handleScoreLeads,
              disabled: scoring,
            },
            {
              id: 'email',
              icon: Heart,
              title: 'Draft Property Match Email',
              desc: 'Open Nurturer to craft a personalised showing follow-up or new listing alert for a buyer.',
              cta: 'Open Nurturer',
              accent: '#A68B5B',
              bg: 'rgba(166,139,91,0.06)',
              border: 'rgba(166,139,91,0.2)',
              onClick: () => { setLaunchAgent(AGENTS.find((a) => a.id === 'nurturer') ?? null); setAgentFields({}) },
              disabled: false,
            },
            {
              id: 'showing',
              icon: CalendarCheck,
              title: 'Schedule a Showing',
              desc: 'Open Showing Scheduler to propose appointment times and send buyer a confirmation draft.',
              cta: 'Open Scheduler',
              accent: '#7a5f33',
              bg: 'rgba(166,139,91,0.06)',
              border: 'rgba(166,139,91,0.18)',
              onClick: () => { setLaunchAgent(AGENTS.find((a) => a.id === 'scheduler') ?? null); setAgentFields({}) },
              disabled: false,
            },
          ]

          return (
            <div>
              <div className="flex items-center justify-between mb-3">
                <div>
                  <h2 className="text-base font-bold text-text-primary">RE Quick Actions</h2>
                  <p className="text-xs text-text-muted mt-0.5">One-click shortcuts to your most common agent tasks</p>
                </div>
                <Zap size={15} style={{ color: '#A68B5B' }} />
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                {quickActions.map((qa) => (
                  <div key={qa.id} className="rounded-xl p-5 flex flex-col gap-3"
                    style={{ background: qa.bg, border: `1px solid ${qa.border}` }}>
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-xl flex items-center justify-center flex-shrink-0"
                        style={{ background: `${qa.accent}18`, border: `1px solid ${qa.accent}28` }}>
                        <qa.icon className="w-4.5 h-4.5" style={{ color: qa.accent }} />
                      </div>
                      <span className="text-sm font-bold text-text-primary leading-tight">{qa.title}</span>
                    </div>
                    <p className="text-xs text-text-secondary leading-relaxed flex-1">{qa.desc}</p>
                    {scoreMsg && qa.id === 'score' && (
                      <p className="text-[11px] font-medium" style={{ color: scoreMsg.startsWith('Failed') ? '#b93737' : '#109664' }}>{scoreMsg}</p>
                    )}
                    <button
                      disabled={qa.disabled}
                      onClick={qa.onClick}
                      className="w-full py-2 rounded-lg text-xs font-bold transition-all"
                      style={{ background: qa.accent, color: '#fff', opacity: qa.disabled ? 0.6 : 1 }}
                    >
                      {qa.cta}
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )
        })()}

        {/* ── Agent roster (list, not cards) ─────────────────────────────────── */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-base font-bold text-text-primary">Agent Roster</h2>
              <p className="text-xs text-text-muted mt-0.5">Click any agent to trigger it manually</p>
            </div>
            <div className="flex items-center gap-4 text-xs text-text-muted">
              {([['Full Auto', '#A68B5B'], ['HITL', '#d97706'], ['Blocking', '#b93737']] as const).map(([label, color]) => (
                <span key={label} className="flex items-center gap-1.5 font-medium">
                  <span className="w-2 h-2 rounded-full" style={{ background: color }} />{label}
                </span>
              ))}
            </div>
          </div>

          <div className="rounded-xl overflow-hidden" style={{ border: '1px solid rgba(30,48,92,0.1)' }}>
            {AGENTS.map((agent, idx) => {
              const m      = MODE[agent.mode]
              const status = agentStatusMap[agent.id]
              const isLast = idx === AGENTS.length - 1
              const canTrigger = agent.mode !== 'Blocking' && agent.trigger_event !== 'automatic'

              const dotColor = !status ? 'rgba(148,163,184,0.45)'
                : status === 'running' ? '#A68B5B'
                : status === 'awaiting_approval' ? '#d97706'
                : status === 'complete' ? '#109664'
                : status === 'failed' ? '#b93737' : 'rgba(148,163,184,0.45)'

              return (
                <div key={agent.id}
                  className={`flex items-center gap-5 px-5 py-4 bg-white transition-all duration-150 ${canTrigger ? 'cursor-pointer' : ''}`}
                  style={{ borderBottom: isLast ? 'none' : '1px solid rgba(30,48,92,0.06)' }}
                  onMouseEnter={(e) => canTrigger && Object.assign((e.currentTarget as HTMLElement).style, { background: 'rgba(30,48,92,0.025)', transform: 'none' })}
                  onMouseLeave={(e) => canTrigger && ((e.currentTarget as HTMLElement).style.background = 'white')}
                  onClick={() => canTrigger && (setLaunchAgent(agent), setAgentFields({}))}
                >
                  {/* Mode accent stripe */}
                  <div className="w-0.5 h-10 rounded-full flex-shrink-0" style={{ background: m.dot }} />

                  {/* Icon */}
                  <div className="w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0"
                    style={{ background: m.bg, border: `1px solid ${m.border}` }}>
                    <agent.icon className="w-5 h-5" style={{ color: m.color }} />
                  </div>

                  {/* Name + description */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-0.5">
                      <span className="text-sm font-bold text-text-primary">{agent.title}</span>
                      <span className="text-xs text-text-muted">{agent.subtitle}</span>
                    </div>
                    <p className="text-xs text-text-secondary leading-relaxed line-clamp-1">{agent.description}</p>
                  </div>

                  {/* Status + mode + action */}
                  <div className="flex items-center gap-3 flex-shrink-0">
                    {/* Live status dot */}
                    <div className="flex items-center gap-1.5 min-w-[90px]">
                      <span className={`w-2 h-2 rounded-full ${status === 'running' ? 'animate-pulse' : ''}`}
                        style={{ background: dotColor }} />
                      <span className="text-[11px] text-text-muted capitalize">{status ?? 'idle'}</span>
                    </div>
                    <Badge variant={m.badge}>{agent.mode}</Badge>
                    {canTrigger ? (
                      <button className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all"
                        style={{ background: 'rgba(30,48,92,0.06)', color: '#1E305C', border: '1px solid rgba(30,48,92,0.1)' }}
                        onMouseEnter={(e) => Object.assign((e.currentTarget as HTMLElement).style, { background: '#1E305C', color: 'white' })}
                        onMouseLeave={(e) => Object.assign((e.currentTarget as HTMLElement).style, { background: 'rgba(30,48,92,0.06)', color: '#1E305C' })}
                        onClick={(e) => { e.stopPropagation(); setLaunchAgent(agent); setAgentFields({}) }}>
                        <Play size={11} /> Trigger
                      </button>
                    ) : (
                      <span className="text-[11px] text-text-muted italic px-3">Auto</span>
                    )}
                  </div>
                </div>
              )
            })}
          </div>
        </div>

        {/* ── Recent Runs ──────────────────────────────────────────────────────── */}
        {(() => {
          const totalPages = Math.ceil(runsArr.length / RUNS_PER_PAGE)
          const pageRuns   = runsArr.slice((runsPage - 1) * RUNS_PER_PAGE, runsPage * RUNS_PER_PAGE)

          const fmtRunDate = (raw: string | null | undefined) => {
            if (!raw) return '—'
            const d = new Date(raw)
            return isNaN(d.getTime()) ? '—' : d.toLocaleString()
          }

          return (
            <div>
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h2 className="text-base font-bold text-text-primary">Recent Runs</h2>
                  <p className="text-xs text-text-muted mt-0.5">{runsArr.length} total executions</p>
                </div>
                <div className="flex items-center gap-2 text-xs text-text-muted">
                  <RefreshCw size={12} className={isFetching ? 'animate-spin' : ''} style={{ color: '#A68B5B' }} />
                  Auto-refreshes every 5s
                </div>
              </div>

              {runsArr.length === 0 ? (
                <div className="rounded-xl border border-bg-tertiary bg-white p-16 text-center">
                  <div className="w-14 h-14 rounded-2xl mx-auto mb-4 flex items-center justify-center" style={{ background: 'rgba(30,48,92,0.05)' }}>
                    <Bot className="w-7 h-7 text-text-muted opacity-30" />
                  </div>
                  <p className="text-sm font-bold text-text-primary mb-1">No runs yet</p>
                  <p className="text-xs text-text-muted">Trigger any agent above to get started.</p>
                </div>
              ) : (
                <>
                  <div className="rounded-xl overflow-hidden" style={{ border: '1px solid rgba(30,48,92,0.1)' }}>
                    {pageRuns.map((run, idx) => {
                      const agentDef   = AGENTS.find((a) => a.id === run.current_agent)
                      const isAwaiting = run.status === 'awaiting_approval'
                      const isLast     = idx === pageRuns.length - 1
                      const scratchLen = (run.scratchpad ?? []).length

                      return (
                        <div key={run.run_id}
                          className="flex items-center gap-4 px-5 py-3.5 bg-white cursor-pointer transition-all"
                          style={{ borderBottom: isLast ? 'none' : '1px solid rgba(30,48,92,0.06)', background: isAwaiting ? 'rgba(217,119,6,0.025)' : 'white' }}
                          onMouseEnter={(e) => Object.assign((e.currentTarget as HTMLElement).style, { background: 'rgba(30,48,92,0.025)' })}
                          onMouseLeave={(e) => ((e.currentTarget as HTMLElement).style.background = isAwaiting ? 'rgba(217,119,6,0.025)' : 'white')}
                          onClick={() => { setSelectedRun(run); setIsDetailOpen(true) }}
                        >
                          <div className="w-8 h-8 rounded-xl flex items-center justify-center flex-shrink-0"
                            style={{ background: 'rgba(30,48,92,0.06)' }}>
                            {agentDef ? <agentDef.icon className="w-4 h-4" style={{ color: isAwaiting ? '#d97706' : '#1E305C' }} />
                              : <Bot className="w-4 h-4 text-text-muted" />}
                          </div>

                          <div className="flex-1 min-w-0">
                            <div className="flex items-center gap-2 mb-0.5 flex-wrap">
                              <span className="text-sm font-bold text-text-primary">{agentDef?.title ?? run.current_agent ?? 'AI Agent'}</span>
                              <span className="text-text-muted text-xs">·</span>
                              <span className="text-xs text-text-secondary truncate max-w-sm">{run.goal}</span>
                            </div>
                            <div className="flex items-center gap-3 text-[11px] text-text-muted">
                              <span>{fmtRunDate(run.created_at)}</span>
                              {scratchLen > 0 && (
                                <span className="flex items-center gap-1" style={{ color: '#A68B5B' }}>
                                  <Activity size={10} />{scratchLen} steps
                                </span>
                              )}
                              {!!(run as any).property_label && (
                                <span className="flex items-center gap-1">
                                  <MapPin size={10} />{(run as any).property_label}
                                </span>
                              )}
                            </div>
                          </div>

                          <div className="flex items-center gap-3 flex-shrink-0">
                            {run.cost != null && <span className="text-xs text-text-muted font-mono">${run.cost.toFixed(4)}</span>}
                            {statusBadge(run.status)}
                            <Eye size={14} style={{ color: '#A68B5B' }} />
                          </div>
                        </div>
                      )
                    })}
                  </div>

                  {/* Pagination */}
                  {totalPages > 1 && (
                    <div className="flex items-center justify-between mt-4">
                      <span className="text-xs text-text-muted">
                        Page {runsPage} of {totalPages} · {runsArr.length} runs
                      </span>
                      <div className="flex items-center gap-1">
                        <button
                          disabled={runsPage === 1}
                          onClick={() => setRunsPage((p) => p - 1)}
                          className="px-3 py-1.5 rounded-lg text-xs font-medium transition-all disabled:opacity-40 disabled:cursor-not-allowed"
                          style={{ background: 'rgba(30,48,92,0.07)', color: '#1E305C', border: '1px solid rgba(30,48,92,0.12)' }}
                        >
                          ← Prev
                        </button>
                        {Array.from({ length: totalPages }, (_, i) => i + 1)
                          .filter((p) => p === 1 || p === totalPages || Math.abs(p - runsPage) <= 1)
                          .reduce<(number | '…')[]>((acc, p, i, arr) => {
                            if (i > 0 && (arr[i - 1] as number) < p - 1) acc.push('…')
                            acc.push(p)
                            return acc
                          }, [])
                          .map((p, i) =>
                            p === '…' ? (
                              <span key={`ellipsis-${i}`} className="px-2 text-xs text-text-muted">…</span>
                            ) : (
                              <button
                                key={p}
                                onClick={() => setRunsPage(p as number)}
                                className="w-8 h-8 rounded-lg text-xs font-bold transition-all"
                                style={{
                                  background: runsPage === p ? 'linear-gradient(135deg,#1E305C,#2a4080)' : 'rgba(30,48,92,0.07)',
                                  color: runsPage === p ? 'white' : '#1E305C',
                                  border: `1px solid ${runsPage === p ? 'transparent' : 'rgba(30,48,92,0.12)'}`,
                                }}
                              >
                                {p}
                              </button>
                            )
                          )}
                        <button
                          disabled={runsPage === totalPages}
                          onClick={() => setRunsPage((p) => p + 1)}
                          className="px-3 py-1.5 rounded-lg text-xs font-medium transition-all disabled:opacity-40 disabled:cursor-not-allowed"
                          style={{ background: 'rgba(30,48,92,0.07)', color: '#1E305C', border: '1px solid rgba(30,48,92,0.12)' }}
                        >
                          Next →
                        </button>
                      </div>
                    </div>
                  )}
                </>
              )}
            </div>
          )
        })()}
      </div>

      {/* ── Launch Modal ─────────────────────────────────────────────────────── */}
      {launchAgent && (
        <Modal isOpen onClose={() => { setLaunchAgent(null); setLaunchError(null) }} title={`Launch · ${launchAgent.title}`}>
          <form onSubmit={handleLaunch} className="space-y-4">
            {launchError && (
              <div className="rounded-xl border p-3 flex gap-2 text-sm"
                style={{ background: 'rgba(185,55,55,0.05)', borderColor: 'rgba(185,55,55,0.25)' }}>
                <AlertTriangle className="w-4 h-4 text-accent-danger flex-shrink-0 mt-0.5" />
                <p className="text-accent-danger">{launchError}</p>
              </div>
            )}
            <div className="flex items-center gap-2">
              <Badge variant={MODE[launchAgent.mode].badge}>{launchAgent.mode}</Badge>
              {launchAgent.mode === 'HITL' && <span className="text-xs text-text-muted">Output queued for approval before sending.</span>}
            </div>
            <p className="text-sm text-text-secondary leading-relaxed">{launchAgent.description}</p>
            {launchAgent.fields?.map((f) => (
              <div key={f.key}>
                <label className="text-sm font-semibold text-text-primary block mb-1">{f.label}{f.required && ' *'}</label>
                <input className="input w-full" required={f.required} placeholder={f.placeholder}
                  value={agentFields[f.key] || ''} onChange={(e) => setAgentFields((p) => ({ ...p, [f.key]: e.target.value }))} />
              </div>
            ))}
            <div className="flex gap-2 pt-2">
              <Button type="submit" variant="primary" disabled={launching}>
                <Zap className="w-3.5 h-3.5 mr-1" />{launching ? 'Launching…' : 'Launch Agent'}
              </Button>
              <Button type="button" variant="secondary" onClick={() => setLaunchAgent(null)}>Cancel</Button>
            </div>
          </form>
        </Modal>
      )}

      {/* ── Run detail modal ─────────────────────────────────────────────────── */}
      {selectedRun && detailRun && (
        <Modal isOpen={isDetailOpen}
          onClose={() => { setIsDetailOpen(false); setSelectedRun(null) }}
          title={`Run · ${selectedRun.run_id?.substring(0, 8)}…`}
          size="lg">
          <RunDetail run={detailRun} onApprove={handleApprove} />
        </Modal>
      )}
    </main>
  )
}
