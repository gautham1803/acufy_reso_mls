import React from 'react'
import { MapPin, X, ExternalLink, User, CalendarDays, DollarSign } from 'lucide-react'
import type { Deal } from '@/types'

const ACUFY_HOMES_URL = import.meta.env.VITE_ACUFY_HOMES_URL ?? 'http://localhost:5173'

interface ApiStage {
  id: string
  name: string
  probability: number
}

interface KanbanBoardProps {
  deals: Deal[]
  stages?: ApiStage[]
  contacts?: any[]
  onDealClick?: (deal: Deal) => void
  onDealMove?: (dealId: string, fromStageId: string, toStageId: string) => void
  onDealDelete?: (deal: Deal) => void
  /** Max cards rendered per stage (useful for compact dashboard views). */
  maxPerStage?: number
}

// Stage accent colors cycling
const STAGE_COLORS = [
  'bg-slate-500',
  'bg-amber-500',
  'bg-blue-500',
  'bg-violet-500',
  'bg-pink-500',
  'bg-emerald-500',
  'bg-red-500',
]

export function KanbanBoard({ deals, stages = [], contacts = [], onDealClick, onDealMove, onDealDelete, maxPerStage }: KanbanBoardProps) {
  const [draggedDeal, setDraggedDeal] = React.useState<Deal | null>(null)

  // Group deals by stage_id (real API) or fall back to deal.stage (demo data)
  const dealsByStage = React.useMemo(() => {
    const grouped = new Map<string, Deal[]>()
    stages.forEach(stage => grouped.set(stage.id, []))
    deals.forEach(deal => {
      const key = (deal as any).stage_id || deal.stage || 'unknown'
      const existing = grouped.get(key) || []
      grouped.set(key, [...existing, deal])
    })
    return grouped
  }, [deals, stages])

  // Columns: use real stages if available, otherwise fall back to whatever keys exist
  const columns = stages.length > 0 ? stages : Array.from(new Set(deals.map(d => (d as any).stage_id || d.stage || 'unknown'))).map(id => ({ id, name: String(id), probability: 0 }))

  const handleDragStart = (deal: Deal) => setDraggedDeal(deal)
  const handleDragOver = (e: React.DragEvent) => { e.preventDefault(); e.currentTarget.classList.add('opacity-50') }
  const handleDragLeave = (e: React.DragEvent) => { e.currentTarget.classList.remove('opacity-50') }
  const handleDrop = (toStageId: string, e: React.DragEvent) => {
    e.preventDefault()
    e.currentTarget.classList.remove('opacity-50')
    if (draggedDeal) {
      const fromStageId = (draggedDeal as any).stage_id || draggedDeal.stage
      if (fromStageId !== toStageId) onDealMove?.(draggedDeal.id, fromStageId, toStageId)
    }
    setDraggedDeal(null)
  }

  const isUUID = (s: string) => /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(s)

  const formatStageLabel = (name: string | undefined, _id: string, idx: number) => {
    if (name && !isUUID(name) && /[A-Za-z]/.test(name) && name.length < 60) return name
    if (name && name.length >= 60) return name.slice(0, 40) + '...'
    return `Stage ${idx + 1}`
  }

  return (
    <div className="flex gap-4 overflow-x-auto pb-4">
      {columns.map((stage, idx) => {
        const stageDealsAll = dealsByStage.get(stage.id) || []
        const stageDealsList = maxPerStage ? stageDealsAll.slice(0, maxPerStage) : stageDealsAll
        const hiddenCount = maxPerStage ? Math.max(0, stageDealsAll.length - maxPerStage) : 0
        const stageTotal = stageDealsAll.reduce((sum, d) => sum + (d.amount || 0), 0)
        const color = STAGE_COLORS[idx % STAGE_COLORS.length]

        return (
          <div key={stage.id} className="flex-shrink-0 w-72 card flex flex-col">
            {/* Stage header */}
            <div className="px-4 py-3 border-b border-bg-tertiary">
              <div className="flex items-center gap-2 mb-1">
                <span className={`w-2.5 h-2.5 rounded-full ${color}`} />
                <h3 className="font-semibold text-text-primary text-sm">{formatStageLabel((stage as any).name, stage.id, idx)}</h3>
                <span className="ml-auto px-2 py-0.5 text-xs rounded-full bg-bg-tertiary text-text-muted">
                  {stageDealsAll.length}
                </span>
              </div>
              <p className="text-xs text-text-muted">${stageTotal.toLocaleString()}</p>
            </div>

            {/* Drop zone */}
            <div
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={(e) => handleDrop(stage.id, e)}
              className="flex-1 px-3 py-3 space-y-3 min-h-48 transition-opacity"
            >
              {stageDealsList.length === 0 ? (
                <div className="text-center py-8 border-2 border-dashed border-bg-tertiary rounded-lg">
                  <p className="text-xs text-text-muted">Drop here</p>
                </div>
              ) : (
                stageDealsList.map((deal) => {
                  const buyer = contacts?.find((c: any) => c.id === deal.contact_id)
                  const buyerName = buyer ? `${buyer.first_name ?? ''} ${buyer.last_name ?? ''}`.trim() : null
                  const salePrice = (deal as any).sale_price ? Number((deal as any).sale_price) : null
                  const askingPrice = deal.amount ? Number(deal.amount) : null
                  const closeDate = (deal as any).closing_date || (deal as any).expected_close_date
                  const closeDateFmt = closeDate
                    ? new Date(closeDate + 'T00:00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
                    : null

                  return (
                    <div
                      key={deal.id}
                      draggable
                      onDragStart={() => handleDragStart(deal)}
                      className="bg-bg-secondary rounded-lg p-3 hover:shadow-card-hover transition-shadow border border-bg-tertiary group cursor-pointer"
                      onClick={() => onDealClick?.(deal)}
                    >
                      {/* Header: deal name + actions */}
                      <div className="flex items-start justify-between mb-2">
                        <p className="font-semibold text-text-primary text-sm flex-1 min-w-0 truncate leading-snug">
                          {deal.name}
                        </p>
                        <div className="flex items-center gap-1 ml-1 flex-shrink-0">
                          {(deal as any).custom_fields?.mls_listing_id && (
                            <a
                              href={`${ACUFY_HOMES_URL}/listings/${(deal as any).custom_fields.mls_listing_id}`}
                              target="_blank"
                              rel="noopener noreferrer"
                              onClick={(e) => e.stopPropagation()}
                              title="View on Acufy Homes"
                              className="text-accent-primary hover:text-accent-primary/70 transition-colors opacity-60 group-hover:opacity-100"
                            >
                              <ExternalLink className="w-3 h-3" />
                            </a>
                          )}
                          {onDealDelete && (
                            <button
                              className="text-text-muted hover:text-accent-danger opacity-0 group-hover:opacity-100 transition-opacity"
                              onClick={(e) => { e.stopPropagation(); onDealDelete(deal) }}
                              title="Delete deal"
                            >
                              <X className="w-3 h-3" />
                            </button>
                          )}
                        </div>
                      </div>

                      {/* Buyer */}
                      {buyerName && (
                        <div className="flex items-center gap-1 text-[11px] text-text-muted mb-1">
                          <User size={9} className="flex-shrink-0" />
                          <span className="truncate">{buyerName}</span>
                        </div>
                      )}

                      {/* Property */}
                      {deal.property_label && (
                        <div className="flex items-center gap-1 text-[11px] text-text-muted mb-1">
                          <MapPin size={9} className="flex-shrink-0" />
                          <span className="truncate">{deal.property_label}</span>
                        </div>
                      )}

                      {/* Price row */}
                      <div className="flex items-center gap-1 text-[11px] text-text-muted mb-1">
                        <DollarSign size={9} className="flex-shrink-0" />
                        {salePrice ? (
                          <span className="font-medium text-text-secondary">${salePrice.toLocaleString()}</span>
                        ) : askingPrice ? (
                          <span>${askingPrice.toLocaleString()}</span>
                        ) : (
                          <span className="italic">No price</span>
                        )}
                        {salePrice && askingPrice && salePrice !== askingPrice && (
                          <span className="text-text-muted">/ ask ${askingPrice.toLocaleString()}</span>
                        )}
                      </div>

                      {/* Close date */}
                      {closeDateFmt && (
                        <div className="flex items-center gap-1 text-[11px] text-text-muted">
                          <CalendarDays size={9} className="flex-shrink-0" />
                          <span>Close {closeDateFmt}</span>
                        </div>
                      )}
                    </div>
                  )
                })
              )}
              {hiddenCount > 0 && (
                <p className="text-[11px] text-text-muted text-center pt-1 font-medium">
                  +{hiddenCount} more
                </p>
              )}
            </div>
          </div>
        )
      })}
    </div>
  )
}
