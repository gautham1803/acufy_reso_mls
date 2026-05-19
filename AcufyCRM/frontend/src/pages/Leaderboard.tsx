import { useQuery } from '@tanstack/react-query'
import React from 'react'
import { useNavigate } from '@tanstack/react-router'
import { api } from '@/lib/api'
import { useUserStore } from '@/stores/userStore'
import { Trophy, TrendingUp, DollarSign, Home, Medal } from 'lucide-react'

const NAV    = '#1E305C'
const GOLD   = '#A68B5B'
const LGOLD  = '#C4A980'
const CREAM  = '#F5F1EC'
const CREAM2 = '#FAF7F1'
const BORDER = '#E5DDC8'
const MUTED  = '#6B6452'

const fmt = (v: number) =>
  v >= 1_000_000 ? `$${(v / 1_000_000).toFixed(2)}M`
  : v >= 1_000   ? `$${(v / 1_000).toFixed(0)}K`
  : `$${v.toFixed(0)}`

const RANK_COLORS = ['#F59E0B', '#9CA3AF', '#92400E']
const RANK_LABELS = ['1st', '2nd', '3rd']

function RankBadge({ rank }: { rank: number }) {
  if (rank <= 3) {
    return (
      <div className="w-8 h-8 rounded-full flex items-center justify-center text-sm font-black flex-shrink-0"
        style={{ background: `${RANK_COLORS[rank - 1]}22`, color: RANK_COLORS[rank - 1], border: `1.5px solid ${RANK_COLORS[rank - 1]}50` }}>
        {rank === 1 ? <Trophy className="w-4 h-4" /> : <Medal className="w-4 h-4" />}
      </div>
    )
  }
  return (
    <div className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold flex-shrink-0"
      style={{ background: `${NAV}10`, color: MUTED }}>
      {rank}
    </div>
  )
}

function StatChip({ label, value, icon: Icon }: { label: string; value: string; icon: React.ElementType }) {
  return (
    <div className="flex flex-col items-center gap-0.5">
      <Icon className="w-3.5 h-3.5" style={{ color: GOLD }} />
      <p className="text-sm font-black" style={{ color: NAV }}>{value}</p>
      <p className="text-[10px] font-medium uppercase tracking-wider" style={{ color: MUTED }}>{label}</p>
    </div>
  )
}

export function Leaderboard() {
  const navigate = useNavigate()
  const user = useUserStore((s) => s.user)
  const isBroker = user?.agent_type === 'broker_admin'

  const { data: entries = [], isLoading } = useQuery<any[]>({
    queryKey: ['leaderboard'],
    queryFn: (): Promise<any[]> => api.get<any[]>('/api/v1/deals/leaderboard?limit=20').catch(() => []),
    enabled: isBroker,
  })

  const { data: commSummary } = useQuery<any>({
    queryKey: ['commission-summary'],
    queryFn: (): Promise<any> => api.get<any>('/api/v1/deals/commission-summary').catch(() => null),
    enabled: isBroker,
  })

  const { data: closingSoon = [] } = useQuery<any[]>({
    queryKey: ['closing-soon'],
    queryFn: (): Promise<any[]> => api.get<any[]>('/api/v1/deals/closing-soon?days=14').catch(() => []),
    enabled: isBroker,
  })

  React.useEffect(() => {
    if (user && !isBroker) {
      navigate({ to: '/dashboard' })
    }
  }, [user, isBroker, navigate])

  if (!isBroker) return null

  return (
    <main className="min-h-screen" style={{ background: CREAM }}>

      {/* Header */}
      <div className="px-6 lg:px-8 py-6" style={{
        background: `linear-gradient(135deg, #0d1525 0%, ${NAV} 100%)`,
        borderBottom: `1px solid ${GOLD}30`,
      }}>
        <div>
          <p className="text-xs font-bold uppercase tracking-widest mb-1" style={{ color: `${LGOLD}80` }}>Brokerage</p>
          <h1 className="text-2xl font-black tracking-tight" style={{ color: CREAM }}>Agent Leaderboard</h1>
          <p className="text-sm mt-1" style={{ color: `${CREAM}60` }}>
            Team performance · GCI · Pipeline value
          </p>
        </div>
      </div>

      <div className="px-6 lg:px-8 py-6 space-y-6">

        {/* Brokerage KPIs */}
        {commSummary && (
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {[
              { title: 'Total Volume',    value: fmt(commSummary.total_volume || 0),  icon: Home },
              { title: 'Deals Closed',   value: String(commSummary.deals_closed || 0), icon: Trophy },
              { title: 'Total GCI',      value: fmt(commSummary.estimated_gci || 0), icon: DollarSign },
              { title: 'Avg Rate',       value: `${((commSummary.avg_commission_rate || 0.03) * 100).toFixed(1)}%`, icon: TrendingUp },
            ].map(({ title, value, icon: Icon }) => (
              <div key={title} className="rounded-2xl p-4 relative overflow-hidden"
                style={{ background: CREAM2, border: `1px solid ${BORDER}`, boxShadow: '0 1px 4px rgba(30,48,92,.05)' }}>
                <div className="absolute top-0 left-0 right-0 h-0.5"
                  style={{ background: `linear-gradient(to right, ${NAV}40, ${GOLD}70, ${NAV}20)` }} />
                <div className="flex items-center justify-between mb-2">
                  <p className="text-[10px] font-bold uppercase tracking-widest" style={{ color: MUTED }}>{title}</p>
                  <Icon className="w-4 h-4" style={{ color: GOLD }} />
                </div>
                <p className="text-xl font-black" style={{ color: NAV }}>{value}</p>
              </div>
            ))}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

          {/* Agent rankings */}
          <div className="lg:col-span-2">
            <h2 className="text-sm font-bold uppercase tracking-wider mb-3" style={{ color: MUTED }}>Agent Rankings</h2>
            <div className="rounded-2xl overflow-hidden" style={{ border: `1px solid ${BORDER}` }}>

              {isLoading ? (
                <div className="p-8 text-center text-sm" style={{ color: MUTED }}>Loading leaderboard…</div>
              ) : entries.length === 0 ? (
                <div className="p-8 text-center">
                  <Trophy className="w-10 h-10 mx-auto mb-3 opacity-20" style={{ color: NAV }} />
                  <p className="text-sm font-medium" style={{ color: MUTED }}>No closed deals yet</p>
                  <p className="text-xs mt-1" style={{ color: MUTED }}>Rankings appear once agents close their first deal.</p>
                </div>
              ) : (
                entries.map((entry: any, idx: number) => {
                  const rank    = idx + 1
                  const gci     = Number(entry.total_gci || 0)
                  const volume  = Number(entry.total_volume || 0)
                  const closed  = Number(entry.deals_closed || 0)
                  const pipeline = Number(entry.pipeline_value || 0)
                  const initials = (entry.agent_name || 'U').split(' ').map((n: string) => n[0]).join('').substring(0, 2).toUpperCase()

                  return (
                    <div key={entry.agent_id || idx}
                      className="flex items-center gap-4 px-5 py-4"
                      style={{
                        borderBottom: idx < entries.length - 1 ? `1px solid ${BORDER}` : undefined,
                        background: rank === 1 ? `${GOLD}08` : CREAM2,
                      }}>

                      <RankBadge rank={rank} />

                      {/* Avatar */}
                      <div className="w-9 h-9 rounded-xl flex items-center justify-center text-xs font-black flex-shrink-0"
                        style={{ background: `linear-gradient(135deg, ${NAV}15, ${GOLD}20)`, color: NAV, border: `1px solid ${GOLD}25` }}>
                        {initials}
                      </div>

                      {/* Name + type */}
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-bold truncate" style={{ color: NAV }}>
                          {entry.agent_name || 'Agent'}
                        </p>
                        {entry.agent_type && (
                          <p className="text-[10px] capitalize mt-0.5" style={{ color: MUTED }}>
                            {entry.agent_type.replace('_', ' ')}
                          </p>
                        )}
                      </div>

                      {/* Stats */}
                      <div className="flex items-center gap-6 flex-shrink-0">
                        <StatChip label="Closed" value={String(closed)} icon={Home} />
                        <StatChip label="GCI" value={gci > 0 ? fmt(gci) : '—'} icon={DollarSign} />
                        <StatChip label="Pipeline" value={pipeline > 0 ? fmt(pipeline) : '—'} icon={TrendingUp} />
                      </div>

                      {/* GCI bar */}
                      {entries[0] && Number(entries[0].total_gci) > 0 && (
                        <div className="w-20 flex-shrink-0">
                          <div className="h-1.5 rounded-full" style={{ background: BORDER }}>
                            <div className="h-full rounded-full transition-all"
                              style={{
                                width: `${Math.min(100, (gci / Number(entries[0].total_gci)) * 100)}%`,
                                background: rank === 1 ? GOLD : `${GOLD}60`,
                              }} />
                          </div>
                        </div>
                      )}
                    </div>
                  )
                })
              )}
            </div>
          </div>

          {/* Closing soon panel */}
          <div>
            <h2 className="text-sm font-bold uppercase tracking-wider mb-3" style={{ color: MUTED }}>Closing in 14 Days</h2>
            <div className="rounded-2xl overflow-hidden" style={{ border: `1px solid ${BORDER}` }}>
              {closingSoon.length === 0 ? (
                <div className="p-6 text-center">
                  <p className="text-xs" style={{ color: MUTED }}>No deals closing in the next 14 days.</p>
                </div>
              ) : (
                closingSoon.map((d: any, idx: number) => (
                  <div key={d.id}
                    className="px-4 py-3"
                    style={{
                      borderBottom: idx < closingSoon.length - 1 ? `1px solid ${BORDER}` : undefined,
                      background: CREAM2,
                    }}>
                    <p className="text-xs font-bold truncate" style={{ color: NAV }}>{d.name}</p>
                    {d.property_label && (
                      <p className="text-[10px] truncate mt-0.5" style={{ color: MUTED }}>{d.property_label}</p>
                    )}
                    <div className="flex items-center justify-between mt-1.5">
                      <p className="text-[10px] font-semibold" style={{ color: GOLD }}>
                        {d.closing_date
                          ? new Date(d.closing_date + 'T00:00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
                          : '—'}
                      </p>
                      {d.sale_price && (
                        <p className="text-[10px] font-bold" style={{ color: NAV }}>{fmt(Number(d.sale_price))}</p>
                      )}
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    </main>
  )
}
