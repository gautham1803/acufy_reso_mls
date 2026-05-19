import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import React from 'react'
import { useNavigate } from '@tanstack/react-router'
import { api } from '@/lib/api'
import type { Contact, Deal } from '@/types'
import { KanbanBoard } from '@/components/specialized'
import { useUserStore } from '@/stores/userStore'
import {
  Phone, Mail, ChevronRight, MapPin, Clock, DollarSign,
  CheckCircle2, Circle, CalendarDays, TrendingUp,
  Users, Briefcase, Trophy, Home, Flame,
  ArrowUpRight, Bot, Target, Building2,
} from 'lucide-react'

// ── Palette constants (matches AcufyHomes) ─────────────────────────────────────
const NAV   = '#1E305C'
const GOLD  = '#A68B5B'
const LGOLD = '#C4A980'
const CREAM = '#F5F1EC'
const CREAM2 = '#FAF7F1'
const BORDER = '#E5DDC8'
const MUTED  = '#6B6452'

// ── Helpers ───────────────────────────────────────────────────────────────────
const fmt = (v: number) =>
  v >= 1_000_000 ? `$${(v / 1_000_000).toFixed(1)}M`
  : v >= 1_000   ? `$${(v / 1_000).toFixed(0)}K`
  : `$${v.toFixed(0)}`

const daysAgo = (iso: string | undefined) => {
  if (!iso) return null
  const diff = Math.floor((Date.now() - new Date(iso).getTime()) / 86_400_000)
  return diff === 0 ? 'Today' : diff === 1 ? 'Yesterday' : `${diff}d ago`
}

const daysUntil = (dateStr: string | undefined) => {
  if (!dateStr) return null
  const diff = Math.ceil((new Date(dateStr).getTime() - Date.now()) / 86_400_000)
  return diff
}

// ── Score ring (activity-based colour) ───────────────────────────────────────
function ScoreRing({ lastActivityAt }: { lastActivityAt: string | null }) {
  const r = 18, circ = 2 * Math.PI * r
  const days = lastActivityAt
    ? Math.floor((Date.now() - new Date(lastActivityAt).getTime()) / 86_400_000)
    : 999
  const col = days <= 1 ? '#A4161A' : days <= 7 ? '#E36414' : '#F4D35E'
  // Fill ring proportionally: 0 days = full, 7 days = half, 30+ days = empty
  const pct = Math.max(0, 1 - days / 30)

  return (
    <svg width={44} height={44} viewBox="0 0 44 44" className="flex-shrink-0">
      <circle cx={22} cy={22} r={r} fill="none" stroke={BORDER} strokeWidth={3} />
      <circle cx={22} cy={22} r={r} fill="none" stroke={col} strokeWidth={3}
        strokeDasharray={`${pct * circ} ${circ}`}
        strokeLinecap="round"
        transform="rotate(-90 22 22)" />
      <text x={22} y={22} dominantBaseline="middle" textAnchor="middle"
        fontSize={9} fontWeight={700} fill={col}>{days >= 999 ? '—' : `${days}d`}</text>
    </svg>
  )
}

// ── Lead urgency tier (activity-based) ───────────────────────────────────────
function urgencyOf(lastActivityAt: string | null) {
  const days = lastActivityAt
    ? Math.floor((Date.now() - new Date(lastActivityAt).getTime()) / 86_400_000)
    : 999
  if (days <= 1)  return { label: 'Hot',  color: '#A4161A', bg: '#A4161A18', border: '#A4161A50' }
  if (days <= 7)  return { label: 'Warm', color: '#E36414', bg: '#E3641418', border: '#E3641450' }
  return                  { label: 'Cool', color: '#F4D35E', bg: '#F4D35E22', border: '#F4D35E70' }
}

// ── Call-Today card ───────────────────────────────────────────────────────────
function LeadCard({ contact }: { contact: any }) {
  const navigate = useNavigate()
  const activityTs = contact.last_activity_at ?? contact.updated_at ?? null
  const u = urgencyOf(activityTs)
  const name  = `${contact.first_name ?? ''} ${contact.last_name ?? ''}`.trim() || contact.email || '—'
  const ago   = daysAgo(activityTs)
  const budLo = contact.budget_min ? fmt(Number(contact.budget_min)) : null
  const budHi = contact.budget_max ? fmt(Number(contact.budget_max)) : null
  const preApproval = contact.custom_fields?.pre_approval_status
  const preApprovalAmt = contact.custom_fields?.pre_approval_amount

  return (
    <div
      className="rounded-2xl flex flex-col gap-3 p-5 cursor-pointer transition-all duration-200 hover:-translate-y-0.5"
      style={{
        background: CREAM2,
        border: `1px solid ${u.border}`,
        boxShadow: `0 2px 16px ${u.color}20`,
        borderLeft: `5px solid ${u.color}`,
      }}
      onClick={() => void navigate({ to: '/contacts' })}
    >
      {/* Top row */}
      <div className="flex items-start justify-between gap-2">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-0.5">
            <span className="text-[10px] font-black uppercase tracking-widest px-2.5 py-0.5 rounded-full"
              style={{
                background: u.color,
                color: u.color === '#F4D35E' ? '#7A5C00' : '#fff',
                letterSpacing: '0.08em',
                boxShadow: `0 1px 6px ${u.color}60`,
              }}>
              {u.label}
            </span>
            {preApproval === 'approved' && (
              <span className="text-[10px] font-bold px-2 py-0.5 rounded-full flex items-center gap-1"
                style={{ background: `${NAV}10`, color: NAV, border: `1px solid ${NAV}25` }}>
                ✓ Pre-approved
              </span>
            )}
          </div>
          <p className="text-sm font-bold mt-1" style={{ color: NAV }}>{name}</p>
          {contact.phone && (
            <p className="text-xs mt-0.5" style={{ color: MUTED }}>{contact.phone}</p>
          )}
        </div>
        <ScoreRing lastActivityAt={activityTs} />
      </div>

      {/* Details */}
      <div className="flex flex-wrap gap-2">
        {(budLo || budHi) && (
          <div className="flex items-center gap-1 text-xs" style={{ color: MUTED }}>
            <DollarSign className="w-3 h-3" style={{ color: GOLD }} />
            <span>{budLo && budHi ? `${budLo}–${budHi}` : budLo || budHi}</span>
          </div>
        )}
        {preApprovalAmt && (
          <div className="text-xs" style={{ color: MUTED }}>
            Pre-approved: {fmt(Number(preApprovalAmt))}
          </div>
        )}
        {contact.timeline_months && (
          <div className="flex items-center gap-1 text-xs" style={{ color: MUTED }}>
            <Clock className="w-3 h-3" style={{ color: GOLD }} />
            <span>{contact.timeline_months}mo timeline</span>
          </div>
        )}
        {contact.property_type_preference && (
          <div className="flex items-center gap-1 text-xs" style={{ color: MUTED }}>
            <Home className="w-3 h-3" />
            <span>{contact.property_type_preference}</span>
          </div>
        )}
        {contact.property_label && (
          <div className="flex items-center gap-1 text-xs" style={{ color: MUTED }}>
            <MapPin className="w-3 h-3" />
            <span>{contact.property_label}</span>
          </div>
        )}
      </div>

      {ago && (
        <p className="text-[11px]" style={{ color: MUTED }}>Last activity: {ago}</p>
      )}

      {/* Action buttons */}
      <div className="flex items-center gap-2 pt-1">
        {contact.phone && (
          <a
            href={`tel:${contact.phone}`}
            onClick={(e) => e.stopPropagation()}
            className="flex items-center gap-1.5 text-xs font-semibold px-3 py-1.5 rounded-lg transition-all hover:opacity-80"
            style={{ background: NAV, color: CREAM }}
          >
            <Phone className="w-3 h-3" /> Call
          </a>
        )}
        {contact.email && (
          <a
            href={`mailto:${contact.email}`}
            onClick={(e) => e.stopPropagation()}
            className="flex items-center gap-1.5 text-xs font-semibold px-3 py-1.5 rounded-lg transition-all hover:opacity-80"
            style={{ background: `${GOLD}20`, color: GOLD, border: `1px solid ${GOLD}40` }}
          >
            <Mail className="w-3 h-3" /> Email
          </a>
        )}
        <button
          className="ml-auto flex items-center gap-1 text-xs font-medium hover:underline"
          style={{ color: NAV }}
          onClick={(e) => { e.stopPropagation(); void navigate({ to: '/contacts' }) }}
        >
          Profile <ChevronRight className="w-3 h-3" />
        </button>
      </div>
    </div>
  )
}

// ── KPI card ──────────────────────────────────────────────────────────────────
function KPICard({ title, value, icon: Icon, sub }: {
  title: string; value: string; icon: React.ElementType; sub?: string
}) {
  return (
    <div className="rounded-2xl p-5 relative overflow-hidden"
      style={{ background: CREAM2, border: `1px solid ${BORDER}`, boxShadow: '0 1px 4px rgba(30,48,92,.06)' }}>
      <div className="absolute top-0 left-0 right-0 h-0.5"
        style={{ background: `linear-gradient(to right, ${NAV}40, ${GOLD}70, ${NAV}20)` }} />
      <div className="flex items-center justify-between mb-3">
        <p className="text-[10px] font-bold uppercase tracking-widest" style={{ color: MUTED }}>{title}</p>
        <div className="w-8 h-8 rounded-xl flex items-center justify-center"
          style={{ background: `${GOLD}15`, border: `1px solid ${GOLD}25` }}>
          <Icon className="w-3.5 h-3.5" style={{ color: GOLD }} />
        </div>
      </div>
      <p className="text-2xl font-black tracking-tight" style={{ color: NAV }}>{value}</p>
      {sub && <p className="text-[11px] mt-1" style={{ color: MUTED }}>{sub}</p>}
    </div>
  )
}

// ── Closing-soon card ─────────────────────────────────────────────────────────
function ClosingCard({ deal }: { deal: any }) {
  const navigate = useNavigate()
  const days = daysUntil(deal.closing_date)
  const price = deal.sale_price || deal.amount
  const rate  = Number(deal.custom_fields?.commission_rate ?? 3) / 100
  const gci   = price ? price * rate : null
  const urgency = days !== null && days <= 3 ? { color: GOLD, bg: `${GOLD}15` }
    : days !== null && days <= 7             ? { color: NAV, bg: `${NAV}10` }
    :                                          { color: MUTED, bg: `${MUTED}10` }

  return (
    <div
      className="flex items-center gap-3 p-3 rounded-xl cursor-pointer hover:bg-opacity-80 transition-colors"
      style={{ background: urgency.bg, border: `1px solid ${urgency.color}20` }}
      onClick={() => void navigate({ to: '/deals' })}
    >
      <div className="w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0"
        style={{ background: urgency.bg, border: `1px solid ${urgency.color}30` }}>
        <CalendarDays className="w-4 h-4" style={{ color: urgency.color }} />
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-xs font-semibold truncate" style={{ color: NAV }}>{deal.name}</p>
        <div className="flex items-center gap-2 mt-0.5">
          {price && <span className="text-[11px]" style={{ color: MUTED }}>{fmt(Number(price))}</span>}
          {gci && <span className="text-[11px] font-semibold" style={{ color: GOLD }}>GCI ~{fmt(gci)}</span>}
        </div>
      </div>
      <div className="text-right flex-shrink-0">
        <p className="text-xs font-bold" style={{ color: urgency.color }}>
          {days === 0 ? 'Today!' : days === 1 ? 'Tomorrow' : `${days}d`}
        </p>
        <p className="text-[10px]" style={{ color: MUTED }}>
          {deal.closing_date ? new Date(deal.closing_date + 'T00:00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) : ''}
        </p>
      </div>
    </div>
  )
}

// ── Leaderboard row ───────────────────────────────────────────────────────────
function LeaderRow({ rank, name, gci, deals, badge }: {
  rank: number; name: string; gci: number; deals: number; badge?: string | undefined
}) {
  const medals = ['🥇', '🥈', '🥉']
  return (
    <div className="flex items-center gap-3 py-2.5 border-b last:border-0" style={{ borderColor: BORDER }}>
      <span className="w-6 text-center text-sm">{medals[rank] ?? rank + 1}</span>
      <div className="flex-1">
        <p className="text-xs font-semibold" style={{ color: NAV }}>{name}</p>
        <p className="text-[10px]" style={{ color: MUTED }}>{deals} deal{deals !== 1 ? 's' : ''} closed</p>
      </div>
      {badge && (
        <span className="text-[9px] font-bold px-1.5 py-0.5 rounded-full"
          style={{ background: `${GOLD}20`, color: GOLD }}>{badge}</span>
      )}
      <p className="text-xs font-bold" style={{ color: NAV }}>{fmt(gci)}</p>
    </div>
  )
}

// ── Main Dashboard ────────────────────────────────────────────────────────────
export function Dashboard() {
  const navigate = useNavigate()
  const currentUser = useUserStore((s) => s.user)
  const queryClient = useQueryClient()

  // ── Fetch data ─────────────────────────────────────────────────────────────
  const { data: hotLeads = [] } = useQuery<any[]>({
    queryKey: ['hot-leads'],
    queryFn: async (): Promise<any[]> => {
      try { return (await api.get('/api/v1/contacts/hot-leads?limit=100')) as any[] }
      catch { return [] }
    },
    staleTime: 120_000,
  })

  const { data: closingSoon = [] } = useQuery<any[]>({
    queryKey: ['closing-soon'],
    queryFn: async (): Promise<any[]> => {
      try { return (await api.get('/api/v1/deals/closing-soon?days=14')) as any[] }
      catch { return [] }
    },
    staleTime: 120_000,
  })

  const teamId = currentUser?.team_id ?? 'default'

  const { data: dealsPage } = useQuery<any>({
    queryKey: ['deals', teamId],
    queryFn: () => api.get('/api/v1/deals?limit=600'),
    staleTime: 0,
    gcTime: 0,
  })
  const deals: Deal[] = dealsPage?.items ?? []

  const { data: stagesData } = useQuery<any[]>({
    queryKey: ['deal-stages', teamId],
    queryFn: () => api.get('/api/v1/deals/stages'),
    staleTime: 0,
    gcTime: 0,
  })
  const stages: any[] = Array.isArray(stagesData) ? stagesData : []

  const { data: contactsPage } = useQuery<any>({
    queryKey: ['contacts'],
    queryFn: () => api.get('/api/v1/contacts'),
  })
  const contacts: Contact[] = contactsPage?.items ?? []

  const { data: activitiesPage } = useQuery<any>({
    queryKey: ['activities'],
    queryFn: () => api.get('/api/v1/activities?limit=8'),
  })
  const activities: any[] = activitiesPage?.items ?? []

  const { data: tasksPage, isLoading: tasksLoading } = useQuery<any>({
    queryKey: ['tasks-dashboard'],
    queryFn: () => api.get('/api/v1/tasks?limit=20&sort_by=due_at&sort_dir=asc'),
    refetchInterval: 60_000,
  })
  const allTasks: any[] = tasksPage?.items ?? []

  const { data: commissionData } = useQuery<any>({
    queryKey: ['commission-summary'],
    queryFn: () => api.get('/api/v1/deals/commission-summary').catch(() => ({})),
    staleTime: 300_000,
  })

  const { data: usersData } = useQuery<any>({
    queryKey: ['admin-users'],
    queryFn: () => api.get('/api/v1/admin/users').catch(() => []),
    enabled: currentUser?.role === 'admin' || currentUser?.role === 'manager',
  })
  const allUsers: any[] = Array.isArray(usersData) ? usersData : []

  const completeMutation = useMutation({
    mutationFn: (id: string) => api.post(`/api/v1/tasks/${id}/complete`, {}),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['tasks-dashboard'] }),
  })

  // Auto MLS sync once per session
  const syncMutation = useMutation({ mutationFn: () => api.post('/api/v1/properties/sync-from-mls', {}) })
  React.useEffect(() => {
    if (!sessionStorage.getItem('mls_synced')) {
      sessionStorage.setItem('mls_synced', '1')
      syncMutation.mutate()
    }
  }, [])

  // ── Derived data — mirrors Deals.tsx logic exactly ────────────────────────
  const stageById = React.useMemo(() => {
    const m = new Map<string, any>()
    stages.forEach((s) => m.set(s.id, s))
    return m
  }, [stages])

  const contactById = React.useMemo(() => {
    const m = new Map<string, any>()
    contacts.forEach((c) => m.set(c.id, c))
    return m
  }, [contacts])

  const stagesLoaded = stageById.size > 0
  const isWon  = (d: any) => stageById.get(d.stage_id)?.is_won  ?? false
  const isLost = (d: any) => stageById.get(d.stage_id)?.is_lost ?? false

  // Same deal equation as Deals.tsx:
  // contact + property + price + timeline (or contact's timeline_months).
  // Closed Won / Lost always pass. While stages load, show everything.
  const isQualified = (d: any) => {
    if (!stagesLoaded) return true
    if (isWon(d) || isLost(d)) return true
    const contact = d.contact_id ? contactById.get(d.contact_id) : null
    return (
      !!d.contact_id &&
      !!d.property_label &&
      (!!d.amount || !!d.sale_price) &&
      (!!d.expected_close_date || !!d.closing_date || !!(contact?.timeline_months))
    )
  }

  const qualifiedDeals = deals.filter(isQualified)
  const openDeals = qualifiedDeals.filter((d) => !isWon(d) && !isLost(d))
  const wonDeals  = qualifiedDeals.filter((d) => isWon(d))

  const totalPipeline = openDeals.reduce((s, d) => s + Number(d.amount || 0), 0)
  const gciTotal      = commissionData?.estimated_gci ?? wonDeals.reduce((s, d) => {
    if ((d as any).commission_amount) return s + Number((d as any).commission_amount)
    const price = Number((d as any).sale_price || d.amount || 0)
    const rate  = Number((d as any).commission_rate ?? 0.025)
    return s + price * rate
  }, 0)
  const closedCount = wonDeals.length + qualifiedDeals.filter((d) => isLost(d)).length
  const winRate     = closedCount > 0 ? Math.round((wonDeals.length / closedCount) * 100) : 0

  // Showings = tasks with "showing" in title due today or upcoming
  const todayStr = new Date().toISOString().split('T')[0]
  const showings = allTasks.filter((t) =>
    t.title?.toLowerCase().includes('show') &&
    t.due_at?.startsWith(todayStr)
  )
  const upcomingTasks = allTasks.filter((t) => !t.completed_at && !t.title?.toLowerCase().includes('show')).slice(0, 5)

  // Team leaderboard (admin/manager only)
  const leaderboard = React.useMemo(() => {
    if (!wonDeals.length || !allUsers.length) return []
    const byAgent = new Map<string, { name: string; gci: number; deals: number }>()
    wonDeals.forEach((d: any) => {
      const uid = d.owner_user_id
      if (!uid) return
      const user = allUsers.find((u: any) => u.id === uid)
      const name = user?.name ?? 'Unknown'
      const price = Number(d.sale_price || d.amount || 0)
      const rate = Number(d.custom_fields?.commission_rate ?? 3) / 100
      const gci = price * rate
      const cur = byAgent.get(uid) ?? { name, gci: 0, deals: 0 }
      byAgent.set(uid, { name, gci: cur.gci + gci, deals: cur.deals + 1 })
    })
    return [...byAgent.values()].sort((a, b) => b.gci - a.gci).slice(0, 5)
  }, [wonDeals, allUsers])

  const displayName = React.useMemo(() => {
    const n = currentUser?.name ?? ''
    if (!n || n.includes('|')) return currentUser?.email?.split('@')[0] ?? 'there'
    return n.split(' ')[0]
  }, [currentUser])

  const today = new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })

  const isAdminOrManager = currentUser?.role === 'admin' || currentUser?.role === 'manager'

  return (
    <main className="min-h-screen" style={{ background: CREAM }}>

      {/* ── Header banner ─────────────────────────────────────────────────────── */}
      <div className="px-6 lg:px-8 py-6" style={{
        background: `linear-gradient(135deg, #0d1525 0%, ${NAV} 60%, #1a2a52 100%)`,
        borderBottom: `1px solid ${GOLD}30`,
      }}>
        <div className="flex items-end justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-widest mb-1" style={{ color: `${LGOLD}80` }}>{today}</p>
            <h1 className="text-2xl font-black tracking-tight" style={{ color: CREAM }}>
              Good morning, <span style={{ color: LGOLD }}>{displayName}</span>
            </h1>
            <p className="text-sm mt-1" style={{ color: `${CREAM}70` }}>
              {showings.length > 0
                ? `${showings.length} showing${showings.length > 1 ? 's' : ''} scheduled today — let's make it count.`
                : hotLeads.length > 0
                ? `You have ${hotLeads.length} lead${hotLeads.length > 1 ? 's' : ''} waiting for a call.`
                : "Here's your real estate pipeline."}
            </p>
          </div>
          <button
            onClick={() => void navigate({ to: '/ai-console' })}
            className="hidden sm:flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold transition-all hover:opacity-90"
            style={{ background: `${GOLD}25`, color: LGOLD, border: `1px solid ${GOLD}40` }}
          >
            <Bot className="w-4 h-4" />
            AI Assistant
          </button>
        </div>
      </div>

      <div className="px-6 lg:px-8 py-8 space-y-8">

        {/* ── KPI Strip ───────────────────────────────────────────────────────── */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <KPICard title="Pipeline Value"   value={fmt(totalPipeline)} icon={Briefcase}  sub={`${openDeals.length} active deals`} />
          <KPICard title="GCI Earned"       value={fmt(gciTotal)}      icon={Trophy}     sub={`${wonDeals.length} closed`} />
          <KPICard title="Active Leads"     value={String(contacts.filter((c: any) => c.stage === 'lead' || c.stage === 'prospect').length)} icon={Users} sub="In your pipeline" />
          <KPICard title="Win Rate"         value={`${winRate}%`}      icon={TrendingUp} sub={`${closedCount} closed total`} />
        </div>

        {/* ── Call These Today ─────────────────────────────────────────────────── */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <div>
              <div className="flex items-center gap-2">
                <Flame className="w-4 h-4" style={{ color: GOLD }} />
                <h2 className="text-base font-bold" style={{ color: NAV }}>Call These Today</h2>
              </div>
              <p className="text-xs mt-0.5" style={{ color: MUTED }}>
                Your highest-priority leads, sorted by score
              </p>
            </div>
            <button
              className="flex items-center gap-1 text-xs font-semibold hover:underline"
              style={{ color: NAV }}
              onClick={() => void navigate({ to: '/contacts' })}
            >
              All leads <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>

          {hotLeads.length === 0 ? (
            <div className="rounded-2xl py-12 text-center" style={{ background: CREAM2, border: `1px dashed ${BORDER}` }}>
              <Users className="w-8 h-8 mx-auto mb-3 opacity-30" style={{ color: NAV }} />
              <p className="text-sm font-medium" style={{ color: MUTED }}>No leads yet</p>
              <button
                className="mt-3 text-xs font-semibold hover:underline"
                style={{ color: NAV }}
                onClick={() => void navigate({ to: '/contacts' })}
              >
                + Add your first lead →
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {hotLeads.map((lead) => (
                <LeadCard key={lead.id} contact={lead} />
              ))}
            </div>
          )}
        </div>

        {/* ── Pipeline + Right sidebar ─────────────────────────────────────────── */}
        <div className="flex flex-col xl:flex-row gap-6 items-start">

          {/* Kanban */}
          <div className="flex-1 min-w-0">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-base font-bold" style={{ color: NAV }}>Deal Pipeline</h2>
                <p className="text-xs mt-0.5" style={{ color: MUTED }}>
                  {openDeals.length} active · {wonDeals.length} closed · GCI {fmt(gciTotal)}
                </p>
              </div>
              <button className="text-xs font-semibold hover:underline flex items-center gap-1" style={{ color: NAV }}
                onClick={() => void navigate({ to: '/deals' })}>
                View all <ChevronRight className="w-3 h-3" />
              </button>
            </div>
            <div className="overflow-x-auto">
              <KanbanBoard deals={qualifiedDeals} stages={stages} maxPerStage={4} />
            </div>
          </div>

          {/* Right sidebar */}
          <div className="xl:w-[300px] flex-shrink-0 space-y-5 w-full">

            {/* Today's Showings */}
            <div className="rounded-2xl p-5" style={{ background: CREAM2, border: `1px solid ${BORDER}` }}>
              <div className="flex items-center gap-2 mb-4">
                <CalendarDays className="w-4 h-4" style={{ color: GOLD }} />
                <h3 className="text-sm font-bold" style={{ color: NAV }}>Today's Showings</h3>
                {showings.length > 0 && (
                  <span className="ml-auto text-xs font-bold px-2 py-0.5 rounded-full"
                    style={{ background: `${GOLD}20`, color: GOLD }}>{showings.length}</span>
                )}
              </div>
              {showings.length === 0 ? (
                <div className="text-center py-4">
                  <p className="text-xs" style={{ color: MUTED }}>No showings scheduled today</p>
                  <button className="mt-2 text-xs font-semibold hover:underline" style={{ color: NAV }}
                    onClick={() => void navigate({ to: '/calendar' })}>
                    + Schedule a showing
                  </button>
                </div>
              ) : (
                <div className="space-y-2">
                  {showings.map((t) => (
                    <div key={t.id} className="flex items-start gap-2 text-xs p-2 rounded-lg"
                      style={{ background: `${GOLD}08`, border: `1px solid ${GOLD}20` }}>
                      <Home className="w-3.5 h-3.5 mt-0.5 flex-shrink-0" style={{ color: GOLD }} />
                      <div>
                        <p className="font-semibold" style={{ color: NAV }}>{t.title}</p>
                        {t.due_at && (
                          <p style={{ color: MUTED }}>
                            {new Date(t.due_at).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })}
                          </p>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Closing Soon */}
            <div className="rounded-2xl p-5" style={{ background: CREAM2, border: `1px solid ${BORDER}` }}>
              <div className="flex items-center gap-2 mb-4">
                <Target className="w-4 h-4" style={{ color: GOLD }} />
                <h3 className="text-sm font-bold" style={{ color: NAV }}>Closing Soon</h3>
              </div>
              {closingSoon.length === 0 ? (
                <p className="text-xs text-center py-3" style={{ color: MUTED }}>No closings in the next 14 days</p>
              ) : (
                <div className="space-y-2">
                  {closingSoon.map((d) => <ClosingCard key={d.id} deal={d} />)}
                </div>
              )}
            </div>

            {/* Upcoming Tasks */}
            <div className="rounded-2xl p-5" style={{ background: CREAM2, border: `1px solid ${BORDER}` }}>
              <div className="flex items-center gap-2 mb-4">
                <Clock className="w-4 h-4" style={{ color: GOLD }} />
                <h3 className="text-sm font-bold" style={{ color: NAV }}>Upcoming Tasks</h3>
              </div>
              {tasksLoading ? (
                <div className="space-y-2">{[1,2,3].map((i) => <div key={i} className="h-8 rounded-lg animate-pulse" style={{ background: BORDER }} />)}</div>
              ) : upcomingTasks.length === 0 ? (
                <div className="text-center py-4">
                  <CheckCircle2 className="w-6 h-6 mx-auto mb-2 opacity-30" style={{ color: NAV }} />
                  <p className="text-xs" style={{ color: MUTED }}>All clear!</p>
                </div>
              ) : (
                <div className="space-y-1">
                  {upcomingTasks.map((t) => (
                    <div key={t.id} className="flex items-center gap-2.5 py-1.5">
                      <button
                        onClick={() => completeMutation.mutate(t.id)}
                        disabled={completeMutation.isPending}
                        className="flex-shrink-0"
                      >
                        <Circle className="w-3.5 h-3.5 hover:text-opacity-60 transition-colors" style={{ color: GOLD }} />
                      </button>
                      <div className="flex-1 min-w-0">
                        <p className="text-xs font-medium truncate" style={{ color: NAV }}>{t.title}</p>
                        {t.due_at && (
                          <p className="text-[10px]" style={{ color: MUTED }}>
                            {new Date(t.due_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                          </p>
                        )}
                      </div>
                    </div>
                  ))}
                  <button className="text-xs font-semibold hover:underline w-full text-center pt-2" style={{ color: NAV }}
                    onClick={() => void navigate({ to: '/calendar' })}>
                    View all tasks
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* ── Team Leaderboard (admin/manager only) ─────────────────────────────── */}
        {isAdminOrManager && leaderboard.length > 0 && (
          <div className="rounded-2xl overflow-hidden" style={{ border: `1px solid ${BORDER}` }}>
            <div className="px-5 py-4 flex items-center justify-between"
              style={{ background: `linear-gradient(135deg, #0d1525, ${NAV})`, borderBottom: `1px solid ${GOLD}25` }}>
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-lg flex items-center justify-center"
                  style={{ background: `${GOLD}20`, border: `1px solid ${GOLD}35` }}>
                  <Trophy className="w-4 h-4" style={{ color: LGOLD }} />
                </div>
                <div>
                  <p className="text-sm font-bold" style={{ color: CREAM }}>Team Leaderboard</p>
                  <p className="text-[10px]" style={{ color: `${LGOLD}60` }}>GCI this period</p>
                </div>
              </div>
              <button className="text-xs font-semibold hover:underline" style={{ color: LGOLD }}
                onClick={() => void navigate({ to: '/admin' })}>
                Full report <ArrowUpRight className="w-3 h-3 inline" />
              </button>
            </div>
            <div className="p-5" style={{ background: CREAM2 }}>
              {leaderboard.map((agent, i) => (
                <LeaderRow
                  key={i} rank={i} name={agent.name} gci={agent.gci} deals={agent.deals}
                  badge={i === 0 ? 'Top Agent' : undefined}
                />
              ))}
            </div>
          </div>
        )}

        {/* ── Recent Activity ──────────────────────────────────────────────────── */}
        {activities.length > 0 && (
          <div>
            <h2 className="text-base font-bold mb-4" style={{ color: NAV }}>Recent Activity</h2>
            <div className="rounded-2xl p-5" style={{ background: CREAM2, border: `1px solid ${BORDER}` }}>
              <div className="space-y-3">
                {activities.map((a: any, i: number) => (
                  <div key={a.id ?? i} className="flex items-start gap-3 pb-3 border-b last:border-0 last:pb-0"
                    style={{ borderColor: BORDER }}>
                    <div className="w-7 h-7 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5"
                      style={{ background: `${GOLD}15`, border: `1px solid ${GOLD}25` }}>
                      <Building2 className="w-3.5 h-3.5" style={{ color: GOLD }} />
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-xs font-medium" style={{ color: NAV }}>
                        {a.subject || a.description || a.type || 'Activity'}
                      </p>
                      <p className="text-[10px] mt-0.5" style={{ color: MUTED }}>
                        {a.created_at ? new Date(a.created_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : ''}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* ── AI quick actions ─────────────────────────────────────────────────── */}
        <div className="rounded-2xl overflow-hidden" style={{
          background: `linear-gradient(135deg, #0d1525 0%, ${NAV} 100%)`,
          border: `1px solid ${GOLD}25`,
        }}>
          <div className="px-6 py-5 flex flex-col md:flex-row items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 mb-1.5">
                <Bot className="w-4 h-4" style={{ color: LGOLD }} />
                <p className="text-sm font-bold" style={{ color: CREAM }}>AI Assistant — 3 focused tasks</p>
              </div>
              <p className="text-xs" style={{ color: `${CREAM}60` }}>
                Draft a property match email · Schedule follow-ups · Get your hot leads list
              </p>
            </div>
            <button
              onClick={() => void navigate({ to: '/ai-console' })}
              className="shrink-0 flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-bold transition-all hover:opacity-90"
              style={{ background: CREAM, color: NAV }}
            >
              Open AI Console <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>

      </div>
    </main>
  )
}
