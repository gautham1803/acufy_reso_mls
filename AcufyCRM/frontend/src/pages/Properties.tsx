import { useQuery, useMutation } from '@tanstack/react-query'
import React from 'react'
import {
  Home, MapPin, TrendingUp, CheckCircle2, AlertTriangle,
  Archive, Search, X, Bed, Bath, Square, ExternalLink,
  type LucideIcon,
} from 'lucide-react'
import { api } from '@/lib/api'

const ACUFY_HOMES_URL = import.meta.env.VITE_ACUFY_HOMES_URL ?? 'http://localhost:5173'
const PAGE_SIZE = 50

// ── Types ─────────────────────────────────────────────────────────────────────

interface DealStage {
  id: string; name: string; probability: number; is_won: boolean; is_lost: boolean
}

interface CRMDeal {
  id: string
  name: string
  amount: number | null
  stage_id: string
  probability: number | null
  property_label: string | null
  custom_fields: {
    mls_listing_id?: number
    photo_url?: string
    beds?: number
    baths?: number
    sqft?: number
    property_type?: string
    [key: string]: any
  }
}

type StatusKey = 'Active' | 'Pending' | 'Sold' | 'Foreclosure'

const STATUS_CONFIG: Record<StatusKey, { label: string; accent: string; badge: string }> = {
  Active:      { label: 'Active',      accent: 'bg-emerald-500', badge: 'bg-emerald-500/10 text-emerald-700 border border-emerald-300' },
  Pending:     { label: 'Pending',     accent: 'bg-amber-500',   badge: 'bg-amber-500/10 text-amber-700 border border-amber-300' },
  Sold:        { label: 'Sold',        accent: 'bg-slate-400',   badge: 'bg-slate-100 text-slate-600 border border-slate-300' },
  Foreclosure: { label: 'Foreclosure', accent: 'bg-red-500',     badge: 'bg-red-50 text-red-700 border border-red-300' },
}

function getDealStatus(deal: CRMDeal, stageMap: Map<string, DealStage>): StatusKey {
  const stage = stageMap.get(deal.stage_id)
  if (!stage) return 'Active'
  if (stage.is_won)            return 'Sold'
  if (stage.is_lost)           return 'Foreclosure'
  if (stage.probability >= 75) return 'Pending'
  return 'Active'
}

function fmtPrice(v: number) {
  if (v >= 1_000_000) return `$${(v / 1_000_000).toFixed(2)}M`
  if (v >= 1_000)     return `$${(v / 1_000).toFixed(0)}K`
  return `$${v}`
}

// ── KPI strip ─────────────────────────────────────────────────────────────────

function StatCard({ label, count, total, Icon, accent }: {
  label: string; count: number; total: number; Icon: LucideIcon; accent: string
}) {
  const fmt = (v: number) =>
    v >= 1_000_000 ? `$${(v / 1_000_000).toFixed(1)}M` :
    v >= 1_000     ? `$${(v / 1_000).toFixed(0)}K` : `$${v}`
  return (
    <div className="card p-5 flex items-center gap-4">
      <div className={`w-11 h-11 rounded-xl flex items-center justify-center flex-shrink-0 ${accent}`}>
        <Icon size={20} className="text-white" />
      </div>
      <div className="min-w-0">
        <p className="text-xs font-semibold text-text-muted uppercase tracking-wide mb-0.5">{label}</p>
        <p className="text-2xl font-bold text-text-primary leading-tight">{count}</p>
        {total > 0 && <p className="text-xs text-text-muted mt-0.5">{fmt(total)} total value</p>}
      </div>
    </div>
  )
}

// ── Property card ─────────────────────────────────────────────────────────────

function PropertyCard({ deal, status, onClick }: { deal: CRMDeal; status: StatusKey; onClick: () => void }) {
  const cfg    = STATUS_CONFIG[status]
  const cf     = deal.custom_fields
  const label  = deal.property_label || deal.name
  const parts  = label.split(',')
  const street = parts[0]?.trim() ?? label
  const city   = parts.slice(1).join(',').trim()
  const amount = deal.amount ?? 0
  const [imgErr, setImgErr] = React.useState(false)

  return (
    <div
      onClick={onClick}
      className="card group hover:shadow-card-hover transition-shadow cursor-pointer overflow-hidden flex flex-col"
    >
      {/* Photo */}
      <div className="h-44 bg-gradient-to-br from-bg-tertiary to-bg-secondary flex items-center justify-center relative overflow-hidden flex-shrink-0">
        {cf.photo_url && !imgErr ? (
          <img
            src={cf.photo_url}
            alt={street}
            className="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
            onError={() => setImgErr(true)}
          />
        ) : (
          <Home size={36} className="text-text-muted opacity-20" />
        )}
        {/* Status badge */}
        <div className="absolute top-3 left-3">
          <span className={`text-[10px] font-bold uppercase tracking-wide px-2 py-0.5 rounded-md backdrop-blur-sm ${cfg.badge}`}>
            {cfg.label}
          </span>
        </div>
        {/* Price overlay */}
        {amount > 0 && (
          <div className="absolute bottom-3 left-3 bg-black/60 backdrop-blur-sm px-2.5 py-1 rounded-lg">
            <span className="text-sm font-bold text-white">{fmtPrice(amount)}</span>
          </div>
        )}
        {/* External link */}
        {cf.mls_listing_id && (
          <a
            href={`${ACUFY_HOMES_URL}/listings/${cf.mls_listing_id}`}
            target="_blank"
            rel="noopener noreferrer"
            onClick={(e) => e.stopPropagation()}
            title="View on Acufy Homes"
            className="absolute top-3 right-3 w-7 h-7 rounded-full bg-black/40 backdrop-blur-sm flex items-center justify-center text-white opacity-0 group-hover:opacity-100 transition-opacity"
          >
            <ExternalLink size={12} />
          </a>
        )}
      </div>

      {/* Info */}
      <div className="p-4 flex flex-col gap-2 flex-1">
        {/* Beds / Baths / Sqft */}
        {(cf.beds || cf.baths || cf.sqft) && (
          <div className="flex items-center gap-3 text-xs text-text-secondary">
            {cf.beds  ? <span className="flex items-center gap-1"><Bed    size={11} /> <strong>{cf.beds}</strong> bd</span>  : null}
            {cf.baths ? <span className="flex items-center gap-1"><Bath   size={11} /> <strong>{cf.baths}</strong> ba</span> : null}
            {cf.sqft  ? <span className="flex items-center gap-1"><Square size={11} /> <strong>{cf.sqft.toLocaleString()}</strong> sqft</span> : null}
          </div>
        )}

        {/* Address */}
        <div>
          <p className="font-semibold text-text-primary text-sm leading-snug truncate" title={street}>{street}</p>
          {city && (
            <div className="flex items-center gap-1 text-text-muted text-xs mt-0.5">
              <MapPin size={10} className="flex-shrink-0" />
              <span className="truncate">{city}</span>
            </div>
          )}
        </div>

        {/* Property type */}
        {cf.property_type && (
          <p className="text-[10px] text-text-muted mt-auto">{cf.property_type}</p>
        )}
      </div>
    </div>
  )
}

// ── Detail slide-over ─────────────────────────────────────────────────────────

function PropertyDetail({ deal, status, onClose }: { deal: CRMDeal; status: StatusKey; onClose: () => void }) {
  const cf     = deal.custom_fields
  const cfg    = STATUS_CONFIG[status]
  const label  = deal.property_label || deal.name
  const parts  = label.split(',')
  const street = parts[0]?.trim() ?? label
  const city   = parts.slice(1).join(',').trim()
  const amount = deal.amount ?? 0
  const [imgErr, setImgErr] = React.useState(false)

  return (
    <div className="fixed inset-0 z-50 flex justify-end" onClick={onClose}>
      <div className="absolute inset-0 bg-black/40 backdrop-blur-sm" />
      <div
        className="relative z-10 w-full max-w-lg bg-bg-primary h-full overflow-y-auto shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <button
          onClick={onClose}
          className="absolute top-4 right-4 z-20 w-8 h-8 rounded-full bg-bg-tertiary flex items-center justify-center text-text-muted hover:text-text-primary transition-colors"
        >
          <X size={16} />
        </button>

        {/* Hero image */}
        <div className="h-56 bg-gradient-to-br from-bg-tertiary to-bg-secondary relative overflow-hidden">
          {cf.photo_url && !imgErr ? (
            <img src={cf.photo_url} alt={street} className="absolute inset-0 w-full h-full object-cover" onError={() => setImgErr(true)} />
          ) : (
            <div className="flex items-center justify-center h-full"><Home size={48} className="text-text-muted opacity-20" /></div>
          )}
          <div className="absolute bottom-0 inset-x-0 h-1/2 bg-gradient-to-t from-black/70 to-transparent" />
          <div className="absolute bottom-4 left-4">
            <p className="text-white text-2xl font-bold">{amount > 0 ? fmtPrice(amount) : 'Price on request'}</p>
          </div>
        </div>

        <div className="p-6 space-y-6">
          {/* Title + status */}
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className={`text-[10px] font-bold uppercase tracking-wide px-2 py-0.5 rounded-md ${cfg.badge}`}>{cfg.label}</span>
              {cf.property_type && <span className="text-xs text-text-muted">{cf.property_type}</span>}
            </div>
            <h2 className="text-lg font-bold text-text-primary leading-snug">{street}</h2>
            {city && (
              <div className="flex items-center gap-1 text-text-muted text-sm mt-0.5">
                <MapPin size={13} /> {city}
              </div>
            )}
          </div>

          {/* Beds / Baths / Sqft */}
          <div className="grid grid-cols-3 gap-3">
            {[
              { Icon: Bed,    val: cf.beds,  label: 'Beds' },
              { Icon: Bath,   val: cf.baths, label: 'Baths' },
              { Icon: Square, val: cf.sqft ? cf.sqft.toLocaleString() : undefined, label: 'Sq Ft' },
            ].map(({ Icon, val, label }) => (
              <div key={label} className="card p-3 text-center">
                <Icon size={16} className="mx-auto mb-1 text-accent-primary" />
                <p className="text-base font-bold text-text-primary">{val || '—'}</p>
                <p className="text-[10px] text-text-muted uppercase tracking-wide">{label}</p>
              </div>
            ))}
          </div>

          {/* Details */}
          <div className="card p-4">
            <h3 className="text-xs font-semibold text-text-muted uppercase tracking-wide mb-3">Property Details</h3>
            <div className="grid grid-cols-2 gap-x-6 gap-y-2.5 text-sm">
              {[
                ['Type',    cf.property_type || '—'],
                ['Status',  cfg.label],
                ['Price',   amount > 0 ? fmtPrice(amount) : '—'],
                ['Beds',    cf.beds  ? String(cf.beds)  : '—'],
                ['Baths',   cf.baths ? String(cf.baths) : '—'],
                ['Sqft',    cf.sqft  ? cf.sqft.toLocaleString() : '—'],
              ].map(([k, v]) => (
                <div key={String(k)}>
                  <p className="text-text-muted text-xs">{k}</p>
                  <p className="font-medium text-text-primary">{v}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Open in Acufy Homes */}
          {cf.mls_listing_id && (
            <a
              href={`${ACUFY_HOMES_URL}/listings/${cf.mls_listing_id}`}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center justify-center gap-2 w-full py-2.5 rounded-lg border border-accent-primary text-accent-primary text-sm font-medium hover:bg-accent-primary/5 transition-colors"
            >
              <ExternalLink size={14} /> View full listing on Acufy Homes
            </a>
          )}
        </div>
      </div>
    </div>
  )
}

// ── Filters ───────────────────────────────────────────────────────────────────

const FILTERS = [
  { key: 'all',         label: 'All' },
  { key: 'Active',      label: 'Active' },
  { key: 'Pending',     label: 'Pending' },
  { key: 'Sold',        label: 'Sold' },
  { key: 'Foreclosure', label: 'Foreclosure' },
]

// ── Main page ─────────────────────────────────────────────────────────────────

export function Properties() {
  const [filter, setFilter]         = React.useState('all')
  const [search, setSearch]         = React.useState('')
  const [page, setPage]             = React.useState(1)
  const [selectedDeal, setSelected] = React.useState<{ deal: CRMDeal; status: StatusKey } | null>(null)

  React.useEffect(() => { setPage(1) }, [filter, search])

  const syncMutation = useMutation({
    mutationFn: () => api.post('/api/v1/properties/sync-from-mls', {}),
  })
  React.useEffect(() => {
    if (!sessionStorage.getItem('mls_synced')) {
      sessionStorage.setItem('mls_synced', '1')
      syncMutation.mutate()
    }
  }, [])

  const { data: stages = [] } = useQuery<DealStage[]>({
    queryKey: ['deal-stages'],
    queryFn: () => api.get('/api/v1/deals/stages'),
  })
  const stageMap = React.useMemo(() => new Map(stages.map((s) => [s.id, s])), [stages])

  const { data: dealsPage, isLoading } = useQuery<any>({
    queryKey: ['properties-deals'],
    queryFn: () => api.get('/api/v1/deals?limit=500'),
    staleTime: 60_000,
  })
  const allDeals: CRMDeal[] = dealsPage?.items ?? []

  const dealsWithStatus = React.useMemo(
    () => allDeals.map((d) => ({ deal: d, status: getDealStatus(d, stageMap) as StatusKey })),
    [allDeals, stageMap]
  )

  const filtered = React.useMemo(() => {
    const q = search.toLowerCase()
    return dealsWithStatus.filter(({ deal, status }) => {
      const matchStatus = filter === 'all' || status === filter
      const label = (deal.property_label || deal.name).toLowerCase()
      return matchStatus && (!q || label.includes(q))
    })
  }, [dealsWithStatus, filter, search])

  const countFor = (key: string) =>
    key === 'all' ? allDeals.length : dealsWithStatus.filter(({ status }) => status === key).length
  const totalFor = (key: string) =>
    dealsWithStatus
      .filter(({ status }) => key === 'all' || status === key)
      .reduce((n, { deal }) => n + (deal.amount ?? 0), 0)

  const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE))
  const paginated  = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE)

  return (
    <main className="p-6 lg:p-8 bg-bg-primary min-h-screen">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-xl font-bold text-text-primary">Properties</h1>
        <p className="text-text-secondary text-sm mt-0.5">
          {allDeals.length} synced listings in pipeline
          {syncMutation.isPending && <span className="ml-2 text-xs text-text-muted animate-pulse">· syncing…</span>}
        </p>
      </div>

      {/* KPI row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard label="Active"      count={countFor('Active')}      total={totalFor('Active')}      Icon={CheckCircle2}  accent="bg-emerald-500" />
        <StatCard label="Pending"     count={countFor('Pending')}     total={totalFor('Pending')}     Icon={TrendingUp}     accent="bg-amber-500" />
        <StatCard label="Sold"        count={countFor('Sold')}        total={totalFor('Sold')}        Icon={Archive}        accent="bg-slate-400" />
        <StatCard label="Foreclosure" count={countFor('Foreclosure')} total={totalFor('Foreclosure')} Icon={AlertTriangle}  accent="bg-red-500" />
      </div>

      {/* Filters + search */}
      <div className="flex flex-wrap items-center gap-3 mb-6">
        <div className="flex gap-1 bg-bg-secondary border border-bg-tertiary rounded-xl p-1 shadow-sm">
          {FILTERS.map(({ key, label }) => (
            <button
              key={key}
              onClick={() => setFilter(key)}
              className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-all duration-150 flex items-center gap-1.5
                ${filter === key ? 'bg-accent-primary text-white shadow-sm' : 'text-text-secondary hover:text-text-primary hover:bg-bg-tertiary'}`}
            >
              {label}
              <span className={`text-[10px] px-1.5 py-0.5 rounded-full font-semibold
                ${filter === key ? 'bg-white/25 text-white' : 'bg-bg-tertiary text-text-muted'}`}>
                {countFor(key)}
              </span>
            </button>
          ))}
        </div>

        <div className="relative flex-1 max-w-xs">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted" />
          <input
            type="text"
            placeholder="Search address, city…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="input pl-9 py-2 text-sm w-full"
          />
        </div>

        <span className="text-xs text-text-muted ml-auto">
          {filtered.length} results · page {page}/{totalPages}
        </span>
      </div>

      {/* Grid */}
      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
          {[...Array(8)].map((_, i) => (
            <div key={i} className="card overflow-hidden">
              <div className="h-44 skeleton" />
              <div className="p-4 space-y-2">
                <div className="skeleton h-3 w-1/2" />
                <div className="skeleton h-4 w-3/4" />
                <div className="skeleton h-3 w-2/5" />
              </div>
            </div>
          ))}
        </div>
      ) : paginated.length === 0 ? (
        <div className="card p-16 text-center">
          <Home size={40} className="mx-auto text-text-muted opacity-30 mb-4" />
          <p className="font-semibold text-text-primary mb-1">No properties found</p>
          <p className="text-sm text-text-muted">{search ? 'Try adjusting your search.' : 'Run a sync to load MLS listings.'}</p>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
            {paginated.map(({ deal, status }) => (
              <PropertyCard
                key={deal.id}
                deal={deal}
                status={status}
                onClick={() => setSelected({ deal, status })}
              />
            ))}
          </div>

          {totalPages > 1 && (
            <div className="flex justify-center items-center gap-2 mt-8 flex-wrap">
              <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)}
                className="px-4 py-2 text-sm rounded-lg border border-bg-tertiary bg-bg-secondary text-text-secondary disabled:opacity-40 hover:bg-bg-tertiary transition-colors">
                ← Prev
              </button>
              <div className="flex gap-1 flex-wrap justify-center">
                {Array.from({ length: totalPages }, (_, i) => i + 1).map((p) => {
                  if (p !== 1 && p !== totalPages && Math.abs(p - page) > 2) return null
                  return (
                    <button key={p} onClick={() => setPage(p)}
                      className={`w-8 h-8 text-sm rounded-lg font-medium transition-colors
                        ${p === page ? 'bg-accent-primary text-white' : 'text-text-secondary hover:bg-bg-tertiary border border-bg-tertiary bg-bg-secondary'}`}>
                      {p}
                    </button>
                  )
                })}
              </div>
              <button disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)}
                className="px-4 py-2 text-sm rounded-lg border border-bg-tertiary bg-bg-secondary text-text-secondary disabled:opacity-40 hover:bg-bg-tertiary transition-colors">
                Next →
              </button>
            </div>
          )}
        </>
      )}

      <SyncHistory />

      {selectedDeal && (
        <PropertyDetail
          deal={selectedDeal.deal}
          status={selectedDeal.status}
          onClose={() => setSelected(null)}
        />
      )}
    </main>
  )
}

// ── Sync history ──────────────────────────────────────────────────────────────

const SYNC_PAGE_SIZE = 5

function SyncHistory() {
  const [page, setPage] = React.useState(1)
  const { data } = useQuery<any>({
    queryKey: ['mls-sync-runs'],
    queryFn: () => api.get('/api/v1/ai/runs?limit=100&agent_hint=mls_sync'),
    refetchInterval: 60_000,
    staleTime: 30_000,
  })
  const allRuns: any[] = Array.isArray(data) ? data : (data?.items ?? [])
  if (allRuns.length === 0) return null
  const totalPages = Math.ceil(allRuns.length / SYNC_PAGE_SIZE)
  const pageRuns   = allRuns.slice((page - 1) * SYNC_PAGE_SIZE, page * SYNC_PAGE_SIZE)

  return (
    <div className="mt-10">
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-sm font-semibold text-text-muted uppercase tracking-wide flex items-center gap-2">
          <span className="inline-block w-2 h-2 rounded-full bg-sky-500" style={{ boxShadow: '0 0 0 3px rgba(14,165,233,0.15)' }} />
          MLS Sync History
          <span className="normal-case text-[11px] font-normal text-text-muted">({allRuns.length} runs)</span>
        </h2>
        {totalPages > 1 && (
          <div className="flex items-center gap-2">
            <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)}
              className="px-2.5 py-1 text-xs rounded-lg border border-bg-tertiary bg-bg-secondary text-text-secondary disabled:opacity-40 hover:bg-bg-tertiary">←</button>
            <span className="text-xs text-text-muted">{page} / {totalPages}</span>
            <button disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)}
              className="px-2.5 py-1 text-xs rounded-lg border border-bg-tertiary bg-bg-secondary text-text-secondary disabled:opacity-40 hover:bg-bg-tertiary">→</button>
          </div>
        )}
      </div>
      <div className="card overflow-hidden">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-bg-tertiary">
              <th className="text-left px-4 py-2.5 text-xs font-semibold text-text-muted uppercase tracking-wide">When</th>
              <th className="text-left px-4 py-2.5 text-xs font-semibold text-text-muted uppercase tracking-wide">Result</th>
              <th className="text-right px-4 py-2.5 text-xs font-semibold text-text-muted uppercase tracking-wide">Status</th>
            </tr>
          </thead>
          <tbody>
            {pageRuns.map((run: any, idx: number) => {
              const ctx  = run.context ?? {}
              const ts   = run.completed_at ?? run.created_at
              const when = ts ? new Date(ts).toLocaleString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : '—'
              return (
                <tr key={run.run_id ?? idx} className="border-b border-bg-tertiary last:border-0 hover:bg-bg-secondary transition-colors">
                  <td className="px-4 py-3 text-text-muted whitespace-nowrap">{when}</td>
                  <td className="px-4 py-3 text-text-primary">
                    {ctx.synced != null
                      ? `${ctx.synced} new · ${ctx.updated ?? 0} updated · ${ctx.skipped ?? 0} unchanged (${ctx.total_listings ?? '?'} scanned)`
                      : run.goal?.replace('mls_sync: ', '') ?? '—'}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[11px] font-semibold ${
                      run.status === 'complete' ? 'bg-emerald-50 text-emerald-600 border border-emerald-200'
                      : run.status === 'failed' ? 'bg-red-50 text-red-600 border border-red-200'
                      : 'bg-sky-50 text-sky-600 border border-sky-200'
                    }`}>
                      <span className={`w-1.5 h-1.5 rounded-full ${
                        run.status === 'complete' ? 'bg-emerald-500' : run.status === 'failed' ? 'bg-red-500' : 'bg-sky-500 animate-pulse'
                      }`} />
                      {run.status ?? 'unknown'}
                    </span>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
