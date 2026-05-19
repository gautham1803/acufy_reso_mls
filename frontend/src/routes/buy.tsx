import { createFileRoute, useNavigate } from '@tanstack/react-router'
import { useQuery } from '@tanstack/react-query'
import { useState, useRef, useEffect, useMemo } from 'react'
import { useDebounce } from '../lib/useDebounce'
import { z } from 'zod'
import {
  LayoutGrid, List, Rows3, Map as MapIcon,
  ChevronLeft, ChevronRight, ChevronDown,
  SlidersHorizontal, Bookmark, Loader2,
  DollarSign, Bed, Bath, Square, Home, Calendar,
} from 'lucide-react'
import { listingsApi } from '../api/client'
import { ListingCard } from '../components/listings/ListingCard'
import { ListingRow } from '../components/listings/ListingRow'
import { MapView } from '../components/map/MapView'
import { Button } from '../components/ui/Button'
import { FilterSidebar, type FilterSection } from '../components/layout/FilterSidebar'
import { useSearchStore } from '../store/searchStore'
import { cn } from '../lib/cn'

const searchSchema = z.object({
  city:          z.string().optional(),
  state:         z.string().optional(),
  beds_min:      z.coerce.number().optional(),
  beds_max:      z.coerce.number().optional(),
  min_price:     z.coerce.number().optional(),
  max_price:     z.coerce.number().optional(),
  property_type: z.string().optional(),
  sort:          z.string().optional(),
})

export const Route = createFileRoute('/buy')({
  validateSearch: searchSchema,
  component: BuyPage,
})

const VIEW_OPTS = [
  { key: 'grid',  Icon: LayoutGrid, label: 'Grid'  },
  { key: 'list',  Icon: List,       label: 'List'  },
  { key: 'table', Icon: Rows3,      label: 'Table' },
  { key: 'map',   Icon: MapIcon,    label: 'Map'   },
] as const

const SORT_OPTIONS = [
  { label: 'Recommended',        value: 'recommended' },
  { label: 'Price: Low to High', value: 'price_asc' },
  { label: 'Price: High to Low', value: 'price_desc' },
  { label: 'Newest',             value: 'newest' },
]

const PRICE_PRESETS = [
  { label: 'Any',           min: undefined,  max: undefined  },
  { label: 'Under $200K',   min: undefined,  max: 200_000    },
  { label: '$200K – $500K', min: 200_000,    max: 500_000    },
  { label: '$500K – $1M',   min: 500_000,    max: 1_000_000  },
  { label: '$1M – $2M',     min: 1_000_000,  max: 2_000_000  },
  { label: '$2M+',          min: 2_000_000,  max: undefined  },
]
const BEDS_OPTIONS  = ['Any', '1+', '2+', '3+', '4+', '5+']
const BATHS_OPTIONS = ['Any', '1+', '1.5+', '2+', '3+']
const TYPES = ['Any', 'Single Family Residence', 'Condominium', 'Townhouse', 'Multi Family', 'Land']

type BuyTab = 'forsale' | 'sold'

function BuyPage() {
  const navigate = useNavigate()
  const {
    city: urlCity, state: urlState,
    beds_min: urlBedsMin, beds_max: urlBedsMax,
    min_price: urlMinPrice, max_price: urlMaxPrice,
    property_type: urlPropertyType, sort: urlSort,
  } = Route.useSearch()
  const { buyFilters: filters, setBuyFilters: setFilters, view, setView } = useSearchStore()
  const [selectedId, setSelectedId] = useState<number | undefined>()
  const [tab, setTab] = useState<BuyTab>('forsale')
  const [sortOpen, setSortOpen] = useState(false)
  const cardRefs = useRef<Map<number, HTMLDivElement>>(new Map())

  const hasUrlFilters = urlCity !== undefined || urlBedsMin !== undefined || urlBedsMax !== undefined
    || urlMinPrice !== undefined || urlMaxPrice !== undefined || urlPropertyType !== undefined

  const activeFilters = {
    ...filters,
    city:          urlCity          || (hasUrlFilters ? undefined : filters.city),
    state:         urlState         || (hasUrlFilters ? undefined : filters.state),
    beds_min:      urlBedsMin       ?? (hasUrlFilters ? undefined : filters.beds_min),
    beds_max:      urlBedsMax       ?? (hasUrlFilters ? undefined : filters.beds_max),
    min_price:     urlMinPrice      ?? (hasUrlFilters ? undefined : filters.min_price),
    max_price:     urlMaxPrice      ?? (hasUrlFilters ? undefined : filters.max_price),
    property_type: urlPropertyType  || (hasUrlFilters ? undefined : filters.property_type),
    sort:          (urlSort as typeof filters.sort) || filters.sort,
    status:        tab === 'sold' ? 'Closed' : 'Active',
  }

  const displayCity = urlCity || filters.city

  const filtersForQuery = useMemo(() => activeFilters, [JSON.stringify(activeFilters)])
  const debouncedFilters = useDebounce(filtersForQuery, 400)

  const { data, isLoading, isFetching, isError, refetch } = useQuery({
    queryKey: ['listings', debouncedFilters],
    queryFn:  () => listingsApi.search(debouncedFilters),
    staleTime: 30_000,
    retry: 2,
    retryDelay: 2000,
    refetchOnWindowFocus: false,
    gcTime: 120_000,
    placeholderData: (prev) => prev,
  })

  const mapFilters = {
    city:      debouncedFilters.city,
    state:     debouncedFilters.state,
    min_price: debouncedFilters.min_price,
    max_price: debouncedFilters.max_price,
  }
  const showMap = view === 'map' || view === 'grid' || view === 'list'
  const { data: mapPins = [] } = useQuery({
    queryKey: ['mapPins-v5', mapFilters],
    queryFn:  () => listingsApi.getMapPins(mapFilters),
    staleTime: 60_000,
    gcTime:    120_000,
    enabled:   showMap,
    refetchOnWindowFocus: false,
  })

  const listings    = data?.listings ?? []
  const total       = data?.meta?.total_count ?? 0
  const page        = debouncedFilters.page ?? 1
  const pageSize    = debouncedFilters.page_size ?? 20
  const totalPages  = Math.ceil(total / pageSize)
  const showLoading = isLoading || (isFetching && listings.length === 0)

  useEffect(() => {
    if (!selectedId) return
    const el = cardRefs.current.get(selectedId)
    el?.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
  }, [selectedId])

  /* ─── Filter active count ─── */
  const activeCount = [
    filters.min_price || filters.max_price,
    filters.beds_min,
    filters.baths_min,
    filters.property_type,
  ].filter(Boolean).length

  const handleClearAll = () => setFilters({
    min_price: undefined, max_price: undefined,
    beds_min: undefined, baths_min: undefined,
    property_type: undefined,
  })

  /* ─── Sidebar sections ─── */
  const filterSections: FilterSection[] = [
    {
      id: 'price', label: 'Price', icon: DollarSign,
      content: (
        <div className="space-y-2">
          {PRICE_PRESETS.map((p) => {
            const isActive = filters.min_price === p.min && filters.max_price === p.max
            return (
              <button
                key={p.label}
                onClick={() => setFilters({ min_price: p.min, max_price: p.max })}
                className={cn(
                  'w-full text-left px-3 py-2 rounded-md text-sm border transition-colors',
                  isActive
                    ? 'bg-gold-glow border-line-warm text-gold'
                    : 'bg-transparent border-line text-muted hover:border-line-warm hover:text-text',
                )}
              >
                {p.label}
              </button>
            )
          })}
        </div>
      ),
    },
    {
      id: 'beds', label: 'Bedrooms', icon: Bed,
      content: (
        <div className="grid grid-cols-3 gap-2">
          {BEDS_OPTIONS.map((b) => {
            const v = b === 'Any' ? undefined : parseInt(b)
            const isActive = (filters.beds_min ?? 0) === (v ?? 0)
            return (
              <button
                key={b}
                onClick={() => setFilters({ beds_min: v })}
                className={cn(
                  'py-2 rounded-md text-[12px] font-mono uppercase tracking-[0.10em] border transition-colors',
                  isActive
                    ? 'bg-gold text-bg border-gold'
                    : 'bg-transparent border-line text-muted hover:border-line-warm hover:text-text',
                )}
              >
                {b}
              </button>
            )
          })}
        </div>
      ),
    },
    {
      id: 'baths', label: 'Bathrooms', icon: Bath,
      content: (
        <div className="grid grid-cols-3 gap-2">
          {BATHS_OPTIONS.map((b) => {
            const v = b === 'Any' ? undefined : parseFloat(b)
            const isActive = (filters.baths_min ?? 0) === (v ?? 0)
            return (
              <button
                key={b}
                onClick={() => setFilters({ baths_min: v })}
                className={cn(
                  'py-2 rounded-md text-[12px] font-mono uppercase tracking-[0.10em] border transition-colors',
                  isActive
                    ? 'bg-gold text-bg border-gold'
                    : 'bg-transparent border-line text-muted hover:border-line-warm hover:text-text',
                )}
              >
                {b}
              </button>
            )
          })}
        </div>
      ),
    },
    {
      id: 'type', label: 'Home Type', icon: Home,
      content: (
        <div className="space-y-2">
          {TYPES.map((t) => {
            const v = t === 'Any' ? undefined : t
            const isActive = (filters.property_type ?? '') === (v ?? '')
            return (
              <button
                key={t}
                onClick={() => setFilters({ property_type: v })}
                className={cn(
                  'w-full text-left px-3 py-2 rounded-md text-sm border transition-colors',
                  isActive
                    ? 'bg-gold-glow border-line-warm text-gold'
                    : 'bg-transparent border-line text-muted hover:border-line-warm hover:text-text',
                )}
              >
                {t}
              </button>
            )
          })}
        </div>
      ),
    },
    {
      id: 'sqft', label: 'Square Footage', icon: Square,
      content: (
        <p className="text-[11px] font-mono uppercase tracking-[0.10em] text-dim leading-relaxed">
          Coming soon — use the table view to sort by sqft.
        </p>
      ),
    },
    {
      id: 'built', label: 'Year Built', icon: Calendar,
      content: (
        <p className="text-[11px] font-mono uppercase tracking-[0.10em] text-dim leading-relaxed">
          Coming soon — Acufy is wiring this filter into the MLS query.
        </p>
      ),
    },
  ]

  /* ─── Render body per view ─── */
  function renderResults() {
    if (showLoading) {
      if (view === 'table') {
        return (
          <div className="acufy-card divide-y divide-line">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="h-14 acufy-shimmer" />
            ))}
          </div>
        )
      }
      const cls = view === 'list' ? 'space-y-4' : 'grid gap-5 grid-cols-1 sm:grid-cols-2 xl:grid-cols-3'
      return (
        <div className={cls}>
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className={cn(
              'acufy-shimmer rounded-lg border border-line',
              view === 'list' ? 'h-48' : 'h-80',
            )} />
          ))}
        </div>
      )
    }

    if (isError) {
      return (
        <div className="flex flex-col items-center justify-center py-24 text-center">
          <div className="w-16 h-16 bg-[rgba(192,80,64,0.10)] border border-[rgba(192,80,64,0.35)] rounded-full flex items-center justify-center mb-4">
            <SlidersHorizontal className="w-7 h-7 text-red-light" strokeWidth={1.6} />
          </div>
          <h3 className="text-h3 font-display text-text mb-2">Unable to load properties</h3>
          <p className="text-sm text-muted max-w-xs mb-5">Check your connection and try again.</p>
          <Button onClick={() => void refetch()}>Try Again</Button>
        </div>
      )
    }

    if (listings.length === 0) {
      return (
        <div className="flex flex-col items-center justify-center py-24 text-center">
          <div className="w-16 h-16 bg-gold-glow border border-line-warm rounded-full flex items-center justify-center mb-4">
            <SlidersHorizontal className="w-7 h-7 text-gold" strokeWidth={1.6} />
          </div>
          <h3 className="text-h3 font-display text-text mb-2">No properties found</h3>
          <p className="text-sm text-muted max-w-xs">Try broadening your search by removing some filters.</p>
        </div>
      )
    }

    const goto = (id: number) => {
      setSelectedId(id)
      navigate({ to: '/listings/$id', params: { id: String(id) } })
    }

    if (view === 'table') {
      return (
        <div className="acufy-card !p-0 overflow-hidden">
          {listings.map((l) => (
            <ListingRow key={l.id} listing={l} layout="row" onClick={() => goto(l.id)} />
          ))}
        </div>
      )
    }
    if (view === 'list') {
      return (
        <div className="space-y-4">
          {listings.map((l) => (
            <div key={l.id} ref={(el) => { if (el) cardRefs.current.set(l.id, el) }}>
              <ListingRow
                listing={l}
                layout="horizontal"
                onClick={() => goto(l.id)}
                className={cn(selectedId === l.id && 'ring-2 ring-gold')}
              />
            </div>
          ))}
        </div>
      )
    }
    // grid (default)
    return (
      <div className="grid gap-5 grid-cols-1 sm:grid-cols-2 xl:grid-cols-3">
        {listings.map((l) => (
          <div key={l.id} ref={(el) => { if (el) cardRefs.current.set(l.id, el) }}>
            <ListingCard
              listing={l}
              onClick={() => goto(l.id)}
              className={cn(selectedId === l.id && 'ring-2 ring-gold')}
            />
          </div>
        ))}
      </div>
    )
  }

  const showSplitMap = view === 'grid' || view === 'list'
  const isFullMap = view === 'map'

  return (
    <div className="bg-bg text-text flex h-[calc(100vh-6rem)] overflow-hidden">
      {/* Collapsible filter sidebar */}
      <FilterSidebar
        sections={filterSections}
        activeCount={activeCount}
        onClearAll={handleClearAll}
        header={
          <div>
            <p className="text-[10px] font-mono uppercase tracking-[0.14em] text-dim mb-1">
              {displayCity ? `Searching in` : `All markets`}
            </p>
            {displayCity && <p className="text-sm font-medium text-text">{displayCity}</p>}
          </div>
        }
      />

      {/* Main area */}
      <div className="flex-1 min-w-0 flex flex-col overflow-hidden">

        {/* Top toolbar — compact */}
        <div className="shrink-0 bg-card border-b border-line">
          <div className="px-4 sm:px-6 lg:px-8 pt-2 flex gap-1">
            {([['forsale', 'For Sale'], ['sold', 'Sold']] as [BuyTab, string][]).map(([key, label]) => (
              <button
                key={key}
                onClick={() => { setTab(key); setFilters({ page: 1 }) }}
                className={cn(
                  'px-3 py-1 text-[10px] font-mono uppercase tracking-[0.14em] rounded-t-md border-b-2 transition-colors',
                  tab === key
                    ? 'border-gold text-gold bg-card'
                    : 'border-transparent text-muted hover:text-text',
                )}
              >
                {label}
              </button>
            ))}
          </div>

          <div className="px-4 sm:px-6 lg:px-8 py-2 flex flex-wrap items-center gap-2.5">
            <h1 className="font-display text-text leading-none" style={{ fontSize: 'clamp(20px, 2vw, 26px)' }}>
              {total.toLocaleString()}
              <span className="text-muted text-[13px] font-body font-normal ml-2">
                homes {displayCity ? `in ${displayCity}` : 'in United States'}
              </span>
            </h1>

            {/* Sort dropdown — inline, not full width */}
            <div className="relative">
              <button
                onClick={() => setSortOpen((v) => !v)}
                className="flex items-center gap-2 px-3.5 py-1.5 rounded-full border border-line bg-card text-[12px] text-text hover:border-line-warm transition-colors"
              >
                <span>{SORT_OPTIONS.find((o) => o.value === (filters.sort ?? 'recommended'))?.label ?? 'Recommended'}</span>
                <ChevronDown className={cn('w-3.5 h-3.5 text-muted transition-transform', sortOpen && 'rotate-180')} strokeWidth={1.6} />
              </button>
              {sortOpen && (
                <>
                  <div className="fixed inset-0 z-30" onClick={() => setSortOpen(false)} />
                  <div className="absolute top-full left-0 mt-2 bg-elevated border border-line-warm rounded-lg shadow-float z-40 py-1 min-w-[200px]">
                    {SORT_OPTIONS.map((o) => (
                      <button
                        key={o.value}
                        onClick={() => { setFilters({ sort: o.value as typeof filters.sort }); setSortOpen(false) }}
                        className={cn(
                          'w-full text-left px-4 py-2 text-sm transition-colors',
                          (filters.sort ?? 'recommended') === o.value
                            ? 'text-gold font-medium bg-gold-glow'
                            : 'text-muted hover:bg-[rgba(200,160,80,0.06)] hover:text-text',
                        )}
                      >
                        {o.label}
                      </button>
                    ))}
                  </div>
                </>
              )}
            </div>

            <button className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full border border-line bg-card text-[10px] font-mono uppercase tracking-[0.10em] text-muted hover:text-gold hover:border-gold transition-colors">
              <Bookmark className="w-3 h-3" strokeWidth={1.6} />
              Save alerts
            </button>

            {isFetching && !showLoading && (
              <span className="text-[10px] font-mono uppercase tracking-[0.10em] text-dim inline-flex items-center gap-1">
                <Loader2 className="w-3 h-3 animate-spin" />
                Updating…
              </span>
            )}

            <div className="ml-auto flex items-center border border-line-warm rounded-full overflow-hidden bg-card">
              {VIEW_OPTS.map(({ key, Icon, label }) => (
                <button
                  key={key}
                  onClick={() => setView(key)}
                  title={label}
                  aria-label={label}
                  className={cn(
                    'flex items-center justify-center w-9 h-9 transition-colors',
                    view === key
                      ? 'bg-gold text-bg'
                      : 'text-muted hover:text-gold hover:bg-gold-glow',
                  )}
                >
                  <Icon className="w-3.5 h-3.5" strokeWidth={1.6} />
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Body */}
        {isFullMap ? (
          <div className="relative flex-1">
            <MapView
              pins={mapPins}
              selectedId={selectedId}
              onSelect={setSelectedId}
              city={activeFilters.city}
              onViewDetail={(id) => navigate({ to: '/listings/$id', params: { id: String(id) } })}
            />
            <div className="absolute top-3 left-3 bg-elevated border border-line-warm rounded-full px-3 py-1.5 shadow-card text-[11px] font-mono uppercase tracking-[0.10em] text-text z-10">
              {mapPins.length.toLocaleString()} homes
            </div>
          </div>
        ) : showSplitMap ? (
          <div className="flex flex-1 overflow-hidden">
            <div className="flex-1 overflow-y-auto px-4 sm:px-6 lg:px-10 py-5">
              {renderResults()}

              {totalPages > 1 && !showLoading && listings.length > 0 && (
                <Pagination
                  page={page}
                  totalPages={totalPages}
                  onChange={(p) => setFilters({ page: p })}
                />
              )}
            </div>
            <div className="w-[42%] xl:w-[44%] relative shrink-0 border-l border-line">
              <MapView
                pins={mapPins}
                selectedId={selectedId}
                onSelect={setSelectedId}
                city={activeFilters.city}
                onViewDetail={(id) => navigate({ to: '/listings/$id', params: { id: String(id) } })}
              />
              <div className="absolute top-3 left-3 bg-elevated border border-line-warm rounded-full px-3 py-1.5 shadow-card text-[11px] font-mono uppercase tracking-[0.10em] text-text z-10">
                {mapPins.length.toLocaleString()} on map
              </div>
            </div>
          </div>
        ) : (
          <div className="px-4 sm:px-6 lg:px-10 py-5">
            {renderResults()}
            {totalPages > 1 && !showLoading && listings.length > 0 && (
              <Pagination
                page={page}
                totalPages={totalPages}
                onChange={(p) => setFilters({ page: p })}
              />
            )}
          </div>
        )}
      </div>
    </div>
  )
}

function Pagination({
  page, totalPages, onChange,
}: { page: number; totalPages: number; onChange: (p: number) => void }) {
  return (
    <div className="flex items-center justify-center gap-2 mt-10">
      <button
        disabled={page <= 1}
        onClick={() => onChange(page - 1)}
        className="flex items-center gap-1.5 px-4 py-2 rounded-full border border-line bg-card text-[12px] font-mono uppercase tracking-[0.10em] text-muted hover:text-text hover:border-line-warm disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
      >
        <ChevronLeft className="w-4 h-4" strokeWidth={1.6} /> Prev
      </button>
      <div className="flex items-center gap-1">
        {Array.from({ length: Math.min(totalPages, 5) }, (_, i) => {
          const p = totalPages <= 5 ? i + 1 : Math.max(1, page - 2) + i
          return p <= totalPages ? (
            <button
              key={p}
              onClick={() => onChange(p)}
              className={cn(
                'w-9 h-9 rounded-md font-mono text-sm transition-colors',
                p === page ? 'bg-gold text-bg' : 'text-muted hover:bg-gold-glow hover:text-gold border border-line bg-card',
              )}
            >
              {p}
            </button>
          ) : null
        })}
      </div>
      <button
        disabled={page >= totalPages}
        onClick={() => onChange(page + 1)}
        className="flex items-center gap-1.5 px-4 py-2 rounded-full border border-line bg-card text-[12px] font-mono uppercase tracking-[0.10em] text-muted hover:text-text hover:border-line-warm disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
      >
        Next <ChevronRight className="w-4 h-4" strokeWidth={1.6} />
      </button>
    </div>
  )
}

