import { useQuery, useQueryClient, useMutation } from '@tanstack/react-query'
import React from 'react'
import { api } from '@/lib/api'
import { useUserStore } from '@/stores/userStore'
import { KanbanBoard } from '@/components/specialized'
import { Modal } from '@/components/shared'
import {
  Plus, LayoutGrid, List, DollarSign, TrendingUp, Trophy,
  ExternalLink, CheckSquare, Square,
  ChevronDown, ChevronUp, Edit2, Trash2, MapPin, Percent,
  ClipboardList, CheckCircle2,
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
  v >= 1_000_000 ? `$${(v / 1_000_000).toFixed(2)}M`
  : v >= 1_000   ? `$${(v / 1_000).toFixed(0)}K`
  : `$${v.toFixed(0)}`

function Label({ children }: { children: React.ReactNode }) {
  return <p className="text-[10px] font-bold uppercase tracking-wider mb-1.5" style={{ color: MUTED }}>{children}</p>
}

function InputField({ ...props }: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input {...props}
      className="w-full rounded-xl px-3 py-2.5 text-sm outline-none focus:ring-2 transition-all"
      style={{ background: CREAM2, border: `1px solid ${BORDER}`, color: NAV }} />
  )
}

function SelectField({ children, ...props }: React.SelectHTMLAttributes<HTMLSelectElement>) {
  return (
    <select {...props}
      className="w-full rounded-xl px-3 py-2.5 text-sm outline-none"
      style={{ background: CREAM2, border: `1px solid ${BORDER}`, color: NAV }}>
      {children}
    </select>
  )
}

// ── Commission panel (persists to API) ────────────────────────────────────────
function CommissionPanel({ deal, onSaved }: { deal: any; onSaved: (updated: any) => void }) {
  // commission_rate is stored as decimal (0.0250 = 2.5%)
  const storedRate = Number(deal.commission_rate ?? deal.custom_fields?.commission_rate ?? 0.025)
  const displayRate = storedRate < 1 ? storedRate * 100 : storedRate  // normalise to %
  const [rate, setRate]     = React.useState<string>(displayRate.toFixed(2))
  const [saving, setSaving] = React.useState(false)
  const [saved, setSaved]   = React.useState(false)

  const salePrice  = Number(deal.sale_price || deal.amount || 0)
  const rateNum    = Math.max(0, Math.min(10, Number(rate) || 0))
  const gci        = deal.commission_amount ? Number(deal.commission_amount) : salePrice * (rateNum / 100)
  const isDirty    = Math.abs(rateNum - displayRate) > 0.001

  const handleSave = async () => {
    setSaving(true)
    try {
      const updated = await api.patch(`/api/v1/deals/${deal.id}`, {
        commission_rate: rateNum / 100,  // store as decimal
      })
      onSaved(updated)
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    } catch (e) { console.error('Commission save', e) }
    finally { setSaving(false) }
  }

  return (
    <div className="rounded-xl p-4" style={{ background: CREAM2, border: `1px solid ${BORDER}` }}>
      <p className="text-xs font-bold uppercase tracking-wider mb-3" style={{ color: MUTED }}>Commission & GCI</p>
      <div className="grid grid-cols-2 gap-4 mb-3">
        <div>
          <Label>Sale Price</Label>
          <p className="text-base font-bold" style={{ color: NAV }}>
            {salePrice > 0 ? fmt(salePrice) : '—'}
          </p>
        </div>
        <div>
          <Label>Commission Rate (%)</Label>
          <div className="flex items-center gap-2">
            <InputField type="number" min="0" max="10" step="0.25"
              value={rate} onChange={(e) => setRate(e.target.value)} />
            <Percent className="w-4 h-4 flex-shrink-0" style={{ color: MUTED }} />
          </div>
        </div>
      </div>
      <div className="flex items-center justify-between">
        <div>
          <Label>Estimated GCI</Label>
          <p className="text-xl font-black" style={{ color: gci > 0 ? GOLD : MUTED }}>
            {gci > 0 ? fmt(gci) : '—'}
          </p>
          {gci > 0 && (
            <p className="text-[10px] mt-0.5" style={{ color: MUTED }}>
              {fmt(salePrice)} × {rateNum}%
            </p>
          )}
        </div>
        {isDirty && (
          <button onClick={handleSave} disabled={saving}
            className="px-4 py-2 rounded-xl text-xs font-bold transition-all hover:opacity-90 disabled:opacity-60"
            style={{ background: NAV, color: CREAM }}>
            {saving ? 'Saving…' : saved ? '✓ Saved' : 'Save Rate'}
          </button>
        )}
        {saved && !isDirty && (
          <p className="text-xs font-semibold" style={{ color: GOLD }}>✓ Saved</p>
        )}
      </div>
    </div>
  )
}

// ── Transaction checklist panel — reads from backend API ──────────────────────
function ChecklistPanel({ dealId }: { dealId: string }) {
  const queryClient = useQueryClient()
  const [saving, setSaving] = React.useState<string | null>(null)
  const [expandedStage, setExpandedStage] = React.useState<string | null>(null)

  const { data: items = [], isLoading } = useQuery<any[]>({
    queryKey: ['checklist', dealId],
    queryFn: () => api.get(`/api/v1/deals/${dealId}/checklist`),
    enabled: !!dealId,
  })

  const toggleItem = async (item: any) => {
    setSaving(item.id)
    try {
      await api.patch(`/api/v1/deals/${dealId}/checklist/${item.id}`, {
        completed: !item.completed_at,
      })
      queryClient.invalidateQueries({ queryKey: ['checklist', dealId] })
    } catch (e) { console.error('Toggle checklist item', e) }
    finally { setSaving(null) }
  }

  if (isLoading) {
    return (
      <div className="rounded-xl p-4 text-center text-xs" style={{ color: MUTED, border: `1px solid ${BORDER}` }}>
        Loading checklist…
      </div>
    )
  }

  if (items.length === 0) {
    return (
      <div className="rounded-xl p-5 text-center" style={{ background: CREAM2, border: `1px solid ${BORDER}` }}>
        <ClipboardList className="w-8 h-8 mx-auto mb-2 opacity-30" style={{ color: NAV }} />
        <p className="text-sm font-medium mb-1" style={{ color: NAV }}>No checklist tasks yet</p>
        <p className="text-xs" style={{ color: MUTED }}>Tasks auto-populate as the deal moves through each stage.</p>
      </div>
    )
  }

  const doneCount = items.filter((i) => i.completed_at).length
  const total     = items.length
  const progress  = Math.round((doneCount / total) * 100)

  // Group by stage_name, preserving stage order
  const byStage: Record<string, any[]> = {}
  items.forEach((item) => {
    ;(byStage[item.stage_name] ??= []).push(item)
  })

  return (
    <div className="rounded-xl overflow-hidden" style={{ border: `1px solid ${BORDER}` }}>
      {/* Progress header */}
      <div className="px-4 py-3 flex items-center justify-between"
        style={{ background: `linear-gradient(135deg, ${NAV}12, ${GOLD}08)`, borderBottom: `1px solid ${BORDER}` }}>
        <div className="flex items-center gap-3">
          <ClipboardList className="w-4 h-4" style={{ color: GOLD }} />
          <div>
            <p className="text-xs font-bold" style={{ color: NAV }}>Transaction Checklist</p>
            <p className="text-[10px]" style={{ color: MUTED }}>{doneCount} of {total} tasks complete</p>
          </div>
        </div>
        <div className="text-right">
          <p className="text-lg font-black" style={{ color: progress === 100 ? GOLD : NAV }}>{progress}%</p>
          <div className="w-24 h-1.5 rounded-full mt-1" style={{ background: BORDER }}>
            <div className="h-full rounded-full transition-all" style={{ width: `${progress}%`, background: GOLD }} />
          </div>
        </div>
      </div>

      {/* Stage sections */}
      <div style={{ background: CREAM2 }}>
        {Object.entries(byStage).map(([stage, stageItems]) => {
          const stageDone  = stageItems.filter((i) => i.completed_at).length
          const expanded = expandedStage === stage || expandedStage === null
          return (
            <div key={stage} style={{ borderBottom: `1px solid ${BORDER}` }}>
              <button
                className="w-full flex items-center justify-between px-4 py-2.5 text-left hover:opacity-80 transition-opacity"
                onClick={() => setExpandedStage(expandedStage === stage ? null : stage)}
              >
                <div className="flex items-center gap-2">
                  <span className="text-xs font-bold" style={{ color: NAV }}>{stage}</span>
                  <span className="text-[10px] px-1.5 py-0.5 rounded-full" style={{ background: `${GOLD}15`, color: GOLD }}>
                    {stageDone}/{stageItems.length}
                  </span>
                  {stageDone === stageItems.length && (
                    <CheckCircle2 className="w-3.5 h-3.5" style={{ color: GOLD }} />
                  )}
                </div>
                {expanded
                  ? <ChevronUp className="w-3.5 h-3.5" style={{ color: MUTED }} />
                  : <ChevronDown className="w-3.5 h-3.5" style={{ color: MUTED }} />}
              </button>

              {expanded && (
                <div className="pb-1">
                  {stageItems.sort((a, b) => a.task_order - b.task_order).map((item) => {
                    const done = !!item.completed_at
                    return (
                      <button
                        key={item.id}
                        className="w-full flex items-center gap-3 px-4 py-2 text-left hover:opacity-80 transition-all disabled:opacity-40"
                        disabled={saving === item.id}
                        onClick={() => toggleItem(item)}
                      >
                        {done
                          ? <CheckSquare className="w-4 h-4 flex-shrink-0" style={{ color: GOLD }} />
                          : <Square className="w-4 h-4 flex-shrink-0" style={{ color: MUTED }} />}
                        <span className={`text-xs flex-1 text-left ${done ? 'line-through' : ''}`}
                          style={{ color: done ? MUTED : NAV }}>
                          {item.task_name}
                          {item.is_required && !done && (
                            <span className="ml-1.5 text-[9px] font-bold uppercase" style={{ color: GOLD }}>required</span>
                          )}
                        </span>
                        {saving === item.id && (
                          <span className="text-[10px]" style={{ color: MUTED }}>saving…</span>
                        )}
                      </button>
                    )
                  })}
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}

// ── KPI card ──────────────────────────────────────────────────────────────────
function KPICard({ title, value, icon: Icon, sub }: {
  title: string; value: string; icon: React.ElementType; sub?: string
}) {
  return (
    <div className="rounded-2xl p-4 relative overflow-hidden"
      style={{ background: CREAM2, border: `1px solid ${BORDER}`, boxShadow: '0 1px 4px rgba(30,48,92,.05)' }}>
      <div className="absolute top-0 left-0 right-0 h-0.5"
        style={{ background: `linear-gradient(to right, ${NAV}40, ${GOLD}70, ${NAV}20)` }} />
      <div className="flex items-center justify-between mb-2">
        <p className="text-[10px] font-bold uppercase tracking-widest" style={{ color: MUTED }}>{title}</p>
        <Icon className="w-4 h-4" style={{ color: GOLD }} />
      </div>
      <p className="text-xl font-black" style={{ color: NAV }}>{value}</p>
      {sub && <p className="text-[10px] mt-0.5" style={{ color: MUTED }}>{sub}</p>}
    </div>
  )
}

// ── Main ──────────────────────────────────────────────────────────────────────
export function Deals() {
  const queryClient = useQueryClient()
  const teamId = useUserStore((s) => s.user?.team_id ?? 'default')

  const [selectedDeal, setSelectedDeal]   = React.useState<any | null>(null)
  const [isDetailOpen, setIsDetailOpen]   = React.useState(false)
  const [isCreateOpen, setIsCreateOpen]   = React.useState(false)
  const [isEditOpen, setIsEditOpen]       = React.useState(false)
  const [deleteTarget, setDeleteTarget]   = React.useState<any | null>(null)
  const [viewMode, setViewMode]           = React.useState<'kanban' | 'list'>('kanban')

  const EMPTY_FORM = { name: '', amount: '', stage_id: '', probability: '50', contact_id: '', sale_price: '', closing_date: '', commission_rate: '3', property_label: '' }
  const [form, setForm]     = React.useState(EMPTY_FORM)
  const [editForm, setEditForm] = React.useState(EMPTY_FORM)

  // MLS auto-sync
  const syncMutation = useMutation({ mutationFn: () => api.post('/api/v1/properties/sync-from-mls', {}) })
  React.useEffect(() => {
    if (!sessionStorage.getItem('mls_synced')) { sessionStorage.setItem('mls_synced', '1'); syncMutation.mutate() }
  }, [])

  // ── Queries ───────────────────────────────────────────────────────────────
  // Use team-scoped key so different users/teams never share stage cache
  const { data: stagesData = [] } = useQuery<any[]>({
    queryKey: ['deal-stages', teamId],
    queryFn: () => api.get('/api/v1/deals/stages'),
    staleTime: 0,       // always refetch on mount
    gcTime: 0,          // never keep in cache after unmount
  })
  const stages: any[] = Array.isArray(stagesData) ? stagesData : []

  // Use a separate query key so this doesn't collide with the dashboard's limit=200 cache
  const { data: dealsPage, isLoading } = useQuery<any>({
    queryKey: ['deals-pipeline', teamId],
    queryFn: async () => {
      try { return await api.get('/api/v1/deals?limit=600') }
      catch { const d = await import('@/data/demoDeals.json'); return { items: d.default } }
    },
    staleTime: 0,
    gcTime: 0,
  })
  const deals: any[] = dealsPage?.items ?? []

  const { data: contactsRaw } = useQuery<any>({
    queryKey: ['contacts-list'],
    queryFn: () => api.get('/api/v1/contacts?limit=200').catch(() => ({ items: [] })),
  })
  const contacts: any[] = contactsRaw?.items ?? []

  // ── Stage helpers ─────────────────────────────────────────────────────────
  const stageById = React.useMemo(() => {
    const m = new Map<string, any>()
    stages.forEach((s) => m.set(s.id, s))
    return m
  }, [stages])

  // Contact lookup for timeline check
  const contactById = React.useMemo(() => {
    const m = new Map<string, any>()
    contacts.forEach((c) => m.set(c.id, c))
    return m
  }, [contacts])

  const stageOf = (d: any) => stageById.get(d.stage_id)
  // Guard: if stages haven't loaded yet, don't filter anything out
  const stagesLoaded = stageById.size > 0
  const isWon  = (d: any) => stageOf(d)?.is_won  ?? false
  const isLost = (d: any) => stageOf(d)?.is_lost ?? false

  // A deal qualifies for the pipeline only when it has all four pillars:
  //   contact + property + price + timeline
  // "timeline" = contact's timeline_months OR a deal date set.
  // Closed Won / Closed Lost always show (already completed transactions).
  // While stages are loading, show everything to avoid a flash of empty board.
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

  // Pipeline metrics with real commission
  const totalPipeline = openDeals.reduce((s, d) => s + Number(d.amount || 0), 0)
  const totalGCI = wonDeals.reduce((s, d) => {
    if (d.commission_amount) return s + Number(d.commission_amount)
    const price = Number(d.sale_price || d.amount || 0)
    const rate  = Number(d.commission_rate ?? 0.025)
    return s + price * rate
  }, 0)
  const avgSize = deals.length > 0
    ? deals.reduce((s, d) => s + Number(d.amount || 0), 0) / deals.length
    : 0

  // ── Kanban handlers ───────────────────────────────────────────────────────
  const handleDealMove = async (dealId: string, _from: string, toStageId: string) => {
    queryClient.setQueryData(['deals-pipeline', teamId], (old: any) => ({
      ...old, items: old?.items?.map((d: any) => d.id === dealId ? { ...d, stage_id: toStageId } : d) ?? [],
    }))
    try { await api.put(`/api/v1/deals/${dealId}`, { stage_id: toStageId }) }
    catch { queryClient.invalidateQueries({ queryKey: ['deals-pipeline', teamId] }) }
  }

  const handleStageChange = async (dealId: string, newStageId: string) => {
    queryClient.setQueryData(['deals-pipeline', teamId], (old: any) => ({
      ...old, items: old?.items?.map((d: any) => d.id === dealId ? { ...d, stage_id: newStageId } : d) ?? [],
    }))
    try { await api.put(`/api/v1/deals/${dealId}`, { stage_id: newStageId }) }
    catch { queryClient.invalidateQueries({ queryKey: ['deals-pipeline', teamId] }) }
  }

  // ── CRUD ──────────────────────────────────────────────────────────────────
  // Auto-generate deal name from contact + property
  const autoName = (f: typeof EMPTY_FORM) => {
    const c = contacts.find((c) => c.id === f.contact_id)
    const buyer = c ? `${c.first_name} ${c.last_name}`.trim() : ''
    if (buyer && f.property_label) return `${buyer} — ${f.property_label}`
    if (buyer) return buyer
    if (f.property_label) return f.property_label
    return f.name
  }

  const createMutation = useMutation({
    mutationFn: async () => {
      const stageId = form.stage_id || stages[0]?.id
      const payload: any = {
        name: autoName(form) || 'New Deal',
        amount: form.amount ? Number(form.amount) : undefined,
        stage_id: stageId,
        probability: Number(form.probability),
        ...(form.contact_id && { contact_id: form.contact_id }),
        ...(form.property_label && { property_label: form.property_label }),
        ...(form.sale_price && { sale_price: Number(form.sale_price) }),
        ...(form.closing_date && { closing_date: form.closing_date }),
        commission_rate: (Number(form.commission_rate) || 3) / 100,
      }
      return api.post('/api/v1/deals', payload)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['deals-pipeline', teamId] })
      queryClient.invalidateQueries({ queryKey: ['commission-summary'] })
      setIsCreateOpen(false)
      setForm(EMPTY_FORM)
    },
  })

  const editMutation = useMutation({
    mutationFn: async () => {
      const payload: any = {
        name: autoName(editForm) || editForm.name || 'New Deal',
        amount: editForm.amount ? Number(editForm.amount) : undefined,
        probability: Number(editForm.probability),
        ...(editForm.stage_id && { stage_id: editForm.stage_id }),
        ...(editForm.property_label !== undefined && { property_label: editForm.property_label }),
        ...(editForm.sale_price && { sale_price: Number(editForm.sale_price) }),
        ...(editForm.closing_date && { closing_date: editForm.closing_date }),
        commission_rate: (Number(editForm.commission_rate) || 3) / 100,
      }
      return api.put(`/api/v1/deals/${selectedDeal!.id}`, payload)
    },
    onSuccess: (updated) => {
      queryClient.invalidateQueries({ queryKey: ['deals-pipeline', teamId] })
      queryClient.invalidateQueries({ queryKey: ['commission-summary'] })
      queryClient.invalidateQueries({ queryKey: ['closing-soon'] })
      setIsEditOpen(false)
      setSelectedDeal(updated)
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/api/v1/deals/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['deals-pipeline', teamId] })
      queryClient.invalidateQueries({ queryKey: ['commission-summary'] })
      queryClient.invalidateQueries({ queryKey: ['closing-soon'] })
      if (selectedDeal?.id === deleteTarget?.id) { setIsDetailOpen(false); setSelectedDeal(null) }
      setDeleteTarget(null)
    },
  })

  const openEdit = (d: any) => {
    setSelectedDeal(d)
    setEditForm({
      name: d.name || '',
      amount: String(d.amount ?? ''),
      stage_id: d.stage_id || '',
      probability: String(d.probability ?? 50),
      contact_id: d.contact_id || '',
      property_label: d.property_label || '',
      sale_price: String(d.sale_price ?? ''),
      closing_date: d.closing_date || '',
      commission_rate: String(d.commission_rate ? Number(d.commission_rate) * 100 : 3),
    })
    setIsEditOpen(true)
  }

  const updateLocalDeal = (updated: any) => {
    setSelectedDeal(updated)
    queryClient.setQueryData(['deals-pipeline', teamId], (old: any) => ({
      ...old, items: old?.items?.map((d: any) => d.id === updated.id ? updated : d) ?? [],
    }))
    queryClient.invalidateQueries({ queryKey: ['commission-summary'] })
    queryClient.invalidateQueries({ queryKey: ['closing-soon'] })
  }

  return (
    <main className="min-h-screen" style={{ background: CREAM }}>

      {/* ── Header ─────────────────────────────────────────────────────────── */}
      <div className="px-6 lg:px-8 py-6" style={{
        background: `linear-gradient(135deg, #0d1525 0%, ${NAV} 100%)`,
        borderBottom: `1px solid ${GOLD}30`,
      }}>
        <div className="flex items-end justify-between gap-4">
          <div>
            <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: `${LGOLD}80` }}>Real Estate</p>
            <h1 className="text-2xl font-black tracking-tight" style={{ color: CREAM }}>Deal Pipeline</h1>
            <p className="text-sm mt-1" style={{ color: `${CREAM}60` }}>
              {openDeals.length} active · {wonDeals.length} closed · GCI {fmt(totalGCI)}
            </p>
          </div>
          <div className="flex items-center gap-2">
            {/* View toggle */}
            <div className="flex rounded-xl overflow-hidden" style={{ border: `1px solid ${GOLD}30` }}>
              {(['kanban', 'list'] as const).map((mode) => (
                <button key={mode} onClick={() => setViewMode(mode)}
                  className="px-3 py-2 text-xs font-semibold transition-all flex items-center gap-1.5"
                  style={viewMode === mode
                    ? { background: LGOLD, color: NAV }
                    : { background: 'transparent', color: `${CREAM}70` }}>
                  {mode === 'kanban' ? <LayoutGrid className="w-3.5 h-3.5" /> : <List className="w-3.5 h-3.5" />}
                  {mode === 'kanban' ? 'Board' : 'List'}
                </button>
              ))}
            </div>
            <button onClick={() => setIsCreateOpen(true)}
              className="flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-bold transition-all hover:opacity-90"
              style={{ background: LGOLD, color: NAV }}>
              <Plus className="w-4 h-4" /> New Deal
            </button>
          </div>
        </div>
      </div>

      <div className="px-6 lg:px-8 py-6 space-y-6">

        {/* ── KPI Strip ─────────────────────────────────────────────────────── */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <KPICard title="Open Pipeline"  value={fmt(totalPipeline)} icon={Briefcase}  sub={`${openDeals.length} deals`} />
          <KPICard title="GCI Earned"     value={fmt(totalGCI)}      icon={DollarSign}  sub={`${wonDeals.length} closed`} />
          <KPICard title="Avg Deal Size"  value={avgSize > 0 ? fmt(avgSize) : '—'} icon={TrendingUp} />
          <KPICard title="Win Rate"       value={deals.length > 0 ? `${Math.round((wonDeals.length / deals.length) * 100)}%` : '—'} icon={Trophy} />
        </div>

        {/* ── Board / List ───────────────────────────────────────────────────── */}
        {viewMode === 'kanban' ? (
          <div className="rounded-2xl p-4 overflow-x-auto" style={{ background: CREAM2, border: `1px solid ${BORDER}` }}>
            {isLoading
              ? <div className="text-center py-12 text-sm" style={{ color: MUTED }}>Loading pipeline…</div>
              : <KanbanBoard deals={qualifiedDeals} stages={stages} contacts={contacts}
                  onDealClick={(d) => { setSelectedDeal(d); setIsDetailOpen(true) }}
                  onDealMove={handleDealMove}
                  onDealDelete={(d) => setDeleteTarget(d)} />}
          </div>
        ) : (
          <div className="rounded-2xl overflow-hidden" style={{ border: `1px solid ${BORDER}` }}>
            {/* List header */}
            <div className="grid grid-cols-[1fr_110px_110px_160px_70px] gap-3 px-5 py-2.5 text-[10px] font-bold uppercase tracking-wider"
              style={{ background: `${NAV}08`, borderBottom: `1px solid ${BORDER}`, color: MUTED }}>
              <span>Deal</span><span>Amount</span><span>GCI</span><span>Stage</span><span></span>
            </div>
            {deals.map((d) => {
              const price = Number(d.sale_price || d.amount || 0)
              const rate  = Number(d.commission_rate ?? 0.025)
              const gci   = d.commission_amount ? Number(d.commission_amount) : price * rate
              return (
                <div key={d.id}
                  className="grid grid-cols-[1fr_110px_110px_160px_70px] gap-3 px-5 py-3.5 items-center cursor-pointer hover:opacity-90 transition-opacity"
                  style={{ borderBottom: `1px solid ${BORDER}`, background: CREAM2 }}
                  onClick={() => { setSelectedDeal(d); setIsDetailOpen(true) }}>
                  <div>
                    <p className="text-sm font-semibold truncate" style={{ color: NAV }}>{d.name}</p>
                    {d.property_label && (
                      <p className="text-[11px] flex items-center gap-1 mt-0.5" style={{ color: MUTED }}>
                        <MapPin className="w-2.5 h-2.5" /> {d.property_label}
                      </p>
                    )}
                  </div>
                  <p className="text-sm font-semibold" style={{ color: NAV }}>{fmt(Number(d.amount || 0))}</p>
                  <p className="text-sm font-semibold" style={{ color: gci > 0 ? GOLD : MUTED }}>
                    {gci > 0 ? fmt(gci) : '—'}
                  </p>
                  <select
                    className="rounded-lg px-2 py-1.5 text-xs outline-none"
                    style={{ background: `${NAV}10`, color: NAV, border: `1px solid ${BORDER}` }}
                    value={d.stage_id || ''}
                    onClick={(e) => e.stopPropagation()}
                    onChange={(e) => handleStageChange(d.id, e.target.value)}
                  >
                    {stages.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
                  </select>
                  <button onClick={(e) => { e.stopPropagation(); setDeleteTarget(d) }}
                    className="flex items-center justify-center w-7 h-7 rounded-lg hover:opacity-80"
                    style={{ background: 'rgba(139,69,19,.08)', color: '#8B4513' }}>
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              )
            })}
          </div>
        )}
      </div>

      {/* ── Deal Detail Modal ─────────────────────────────────────────────────── */}
      {selectedDeal && (
        <Modal isOpen={isDetailOpen} onClose={() => { setIsDetailOpen(false); setSelectedDeal(null) }}
          title={selectedDeal.name} size="xl">
          <div className="space-y-5">
            {/* Property link */}
            {selectedDeal.property_label && (
              <div className="flex items-center gap-2 px-3 py-2.5 rounded-xl"
                style={{ background: `${GOLD}10`, border: `1px solid ${GOLD}25` }}>
                <MapPin className="w-4 h-4 flex-shrink-0" style={{ color: GOLD }} />
                <span className="text-sm font-semibold flex-1 truncate" style={{ color: NAV }}>
                  {selectedDeal.property_label}
                </span>
                {selectedDeal.custom_fields?.mls_listing_id && (
                  <a href={`http://localhost:5173/listings/${selectedDeal.custom_fields.mls_listing_id}`}
                    target="_blank" rel="noopener noreferrer"
                    className="flex items-center gap-1 text-xs font-semibold hover:underline" style={{ color: GOLD }}>
                    View listing <ExternalLink className="w-3 h-3" />
                  </a>
                )}
              </div>
            )}

            {/* Deal info grid */}
            <div className="grid grid-cols-3 gap-3">
              {[
                { label: 'List Amount', value: fmt(Number(selectedDeal.amount || 0)) },
                { label: 'Sale Price', value: selectedDeal.sale_price ? fmt(Number(selectedDeal.sale_price)) : '—' },
                { label: 'Stage', value: stageOf(selectedDeal)?.name ?? '—' },
                { label: 'Probability', value: `${selectedDeal.probability ?? 0}%` },
                { label: 'Closing Date', value: selectedDeal.closing_date ? new Date(selectedDeal.closing_date + 'T00:00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }) : '—' },
                { label: 'Expected Close', value: selectedDeal.expected_close_date ? new Date(selectedDeal.expected_close_date + 'T00:00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }) : '—' },
              ].map(({ label, value }) => (
                <div key={label} className="rounded-xl p-3" style={{ background: CREAM2, border: `1px solid ${BORDER}` }}>
                  <p className="text-[10px] font-bold uppercase tracking-wider" style={{ color: MUTED }}>{label}</p>
                  <p className="text-sm font-bold mt-1" style={{ color: NAV }}>{value}</p>
                </div>
              ))}
            </div>

            {/* Commission panel */}
            <CommissionPanel deal={selectedDeal} onSaved={updateLocalDeal} />

            {/* Transaction checklist from backend */}
            <ChecklistPanel dealId={selectedDeal.id} />

            {/* Actions */}
            <div className="flex gap-2 pt-2">
              <button onClick={() => { setIsDetailOpen(false); openEdit(selectedDeal) }}
                className="flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-bold transition-all hover:opacity-90"
                style={{ background: NAV, color: CREAM }}>
                <Edit2 className="w-3.5 h-3.5" /> Edit Deal
              </button>
              <button onClick={() => { setIsDetailOpen(false); setDeleteTarget(selectedDeal) }}
                className="flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-bold transition-all hover:opacity-80"
                style={{ background: 'rgba(139,69,19,.1)', color: '#8B4513', border: '1px solid rgba(139,69,19,.2)' }}>
                <Trash2 className="w-3.5 h-3.5" /> Delete
              </button>
            </div>
          </div>
        </Modal>
      )}

      {/* ── Create modal ──────────────────────────────────────────────────────── */}
      <Modal isOpen={isCreateOpen} onClose={() => { setIsCreateOpen(false); setForm(EMPTY_FORM) }} title="New Deal">
        <DealForm form={form} setForm={setForm} stages={stages} contacts={contacts}
          onSubmit={(e) => { e.preventDefault(); createMutation.mutate() }}
          onCancel={() => { setIsCreateOpen(false); setForm(EMPTY_FORM) }}
          saving={createMutation.isPending} submitLabel="Create Deal" />
      </Modal>

      {/* ── Edit modal ────────────────────────────────────────────────────────── */}
      <Modal isOpen={isEditOpen} onClose={() => setIsEditOpen(false)} title="Edit Deal">
        <DealForm form={editForm} setForm={setEditForm} stages={stages} contacts={contacts}
          onSubmit={(e) => { e.preventDefault(); editMutation.mutate() }}
          onCancel={() => setIsEditOpen(false)}
          saving={editMutation.isPending} submitLabel="Save Changes" />
      </Modal>

      {/* ── Delete confirm ────────────────────────────────────────────────────── */}
      {deleteTarget && (
        <Modal isOpen onClose={() => setDeleteTarget(null)} title="Delete Deal">
          <p className="text-sm mb-5" style={{ color: MUTED }}>
            Delete <strong style={{ color: NAV }}>"{deleteTarget.name}"</strong>? This cannot be undone.
          </p>
          <div className="flex gap-3">
            <button onClick={() => deleteMutation.mutate(deleteTarget.id)} disabled={deleteMutation.isPending}
              className="flex-1 py-2.5 rounded-xl text-sm font-bold disabled:opacity-60"
              style={{ background: '#8B4513', color: CREAM }}>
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

// ── Deal form — Contact + Property + Price + Timeline ────────────────────────
function DealForm({ form, setForm, stages, contacts, onSubmit, onCancel, saving, submitLabel }: {
  form: any; setForm: any; stages: any[]; contacts: any[]
  onSubmit: (e: React.FormEvent) => void; onCancel: () => void; saving: boolean; submitLabel: string
}) {
  const set = (k: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
    setForm((f: any) => ({ ...f, [k]: e.target.value }))

  const selectedContact = contacts.find((c) => c.id === form.contact_id)

  function SectionHeader({ num, title }: { num: string; title: string }) {
    return (
      <div className="flex items-center gap-2 mb-2.5">
        <div className="w-5 h-5 rounded-full flex items-center justify-center text-[10px] font-black flex-shrink-0"
          style={{ background: NAV, color: CREAM }}>{num}</div>
        <p className="text-xs font-bold uppercase tracking-wider" style={{ color: MUTED }}>{title}</p>
        <div className="flex-1 h-px" style={{ background: BORDER }} />
      </div>
    )
  }

  return (
    <form onSubmit={onSubmit} className="space-y-5">

      {/* 1 — Buyer / Contact */}
      <div>
        <SectionHeader num="1" title="Buyer" />
        <SelectField required value={form.contact_id} onChange={set('contact_id')}>
          <option value="">Select buyer contact…</option>
          {contacts.map((c) => (
            <option key={c.id} value={c.id}>
              {c.first_name} {c.last_name}{c.email ? ` · ${c.email}` : ''}
            </option>
          ))}
        </SelectField>
        {selectedContact?.pre_approval_status === 'approved' && (
          <p className="text-[11px] mt-1.5 font-semibold" style={{ color: GOLD }}>
            ✓ Pre-approved {selectedContact.pre_approval_amount ? `· $${Number(selectedContact.pre_approval_amount).toLocaleString()}` : ''}
          </p>
        )}
      </div>

      {/* 2 — Property */}
      <div>
        <SectionHeader num="2" title="Property" />
        <InputField value={form.property_label} onChange={set('property_label')}
          placeholder="456 Oak Lane, Dallas TX 75201" />
        <p className="text-[10px] mt-1" style={{ color: MUTED }}>Full address or MLS listing label</p>
      </div>

      {/* 3 — Price */}
      <div>
        <SectionHeader num="3" title="Price" />
        <div className="grid grid-cols-2 gap-3">
          <div>
            <Label>Asking / List Price ($)</Label>
            <InputField type="number" min="0" value={form.amount} onChange={set('amount')} placeholder="510000" />
          </div>
          <div>
            <Label>Offer / Sale Price ($)</Label>
            <InputField type="number" min="0" value={form.sale_price} onChange={set('sale_price')} placeholder="525000" />
          </div>
        </div>
        <div className="mt-2.5">
          <Label>Commission Rate (%)</Label>
          <InputField type="number" min="0" max="10" step="0.25" value={form.commission_rate} onChange={set('commission_rate')} placeholder="3" />
        </div>
      </div>

      {/* 4 — Timeline */}
      <div>
        <SectionHeader num="4" title="Timeline" />
        <div>
          <Label>Target Close Date</Label>
          <InputField type="date" value={form.closing_date} onChange={set('closing_date')} />
        </div>
      </div>

      {/* 5 — Stage */}
      <div>
        <SectionHeader num="5" title="Pipeline Stage" />
        <SelectField required value={form.stage_id} onChange={set('stage_id')}>
          <option value="">Select stage…</option>
          {stages.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
        </SelectField>
      </div>

      <div className="flex gap-3 pt-2">
        <button type="submit" disabled={saving}
          className="flex-1 py-2.5 rounded-xl text-sm font-bold transition-all hover:opacity-90 disabled:opacity-60"
          style={{ background: NAV, color: CREAM }}>
          {saving ? 'Saving…' : submitLabel}
        </button>
        <button type="button" onClick={onCancel}
          className="px-5 py-2.5 rounded-xl text-sm font-semibold"
          style={{ background: `${NAV}10`, color: NAV, border: `1px solid ${BORDER}` }}>
          Cancel
        </button>
      </div>
    </form>
  )
}

// referenced in KPICard but not imported above — inline:
function Briefcase(props: any) {
  return (
    <svg {...props} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round">
      <rect x="2" y="7" width="20" height="14" rx="2" ry="2" />
      <path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16" />
    </svg>
  )
}
