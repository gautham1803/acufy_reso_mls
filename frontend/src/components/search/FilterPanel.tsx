import { ChevronDown, X } from 'lucide-react'
import { useState } from 'react'
import { useSearchStore } from '../../store/searchStore'
import { cn } from '../../lib/cn'
import { formatPrice } from '../../lib/formatters'

const PRICE_PRESETS = [
  { label: 'Any', min: undefined, max: undefined },
  { label: 'Under $200K', min: undefined, max: 200_000 },
  { label: '$200K–$500K', min: 200_000, max: 500_000 },
  { label: '$500K–$1M', min: 500_000, max: 1_000_000 },
  { label: '$1M–$2M', min: 1_000_000, max: 2_000_000 },
  { label: '$2M+', min: 2_000_000, max: undefined },
]

const BEDS_OPTIONS  = ['Any', '1+', '2+', '3+', '4+', '5+']
const BATHS_OPTIONS = ['Any', '1+', '1.5+', '2+', '3+']
const TYPES = ['Any', 'Single Family Residence', 'Condominium', 'Townhouse', 'Multi Family', 'Land']
const SORT_OPTIONS = [
  { label: 'Recommended', value: 'recommended' },
  { label: 'Price: Low to High', value: 'price_asc' },
  { label: 'Price: High to Low', value: 'price_desc' },
  { label: 'Newest', value: 'newest' },
]

interface PillGroupProps {
  label: string
  options: string[]
  value: string
  onChange: (v: string) => void
}

function PillGroup({ label, options, value, onChange }: PillGroupProps) {
  const [open, setOpen] = useState(false)
  const active = value !== 'Any' && value !== ''

  return (
    <div className="relative">
      <button
        onClick={() => setOpen((v) => !v)}
        className={cn(
          'flex items-center gap-1.5 px-4 py-2 rounded-full border text-[12px] font-mono uppercase tracking-[0.10em]',
          'transition-all duration-150 whitespace-nowrap',
          active
            ? 'bg-gold text-bg border-gold'
            : 'bg-transparent text-muted border-line hover:border-line-warm hover:text-text',
        )}
      >
        {label}{active && `: ${value}`}
        <ChevronDown className={cn('w-3.5 h-3.5 transition-transform', open && 'rotate-180')} strokeWidth={1.6} />
      </button>

      {open && (
        <>
          <div className="fixed inset-0 z-30" onClick={() => setOpen(false)} />
          <div className="absolute top-full left-0 mt-2 bg-elevated border border-line-warm rounded-lg shadow-float z-40 py-1 min-w-[160px]">
            {options.map((o) => (
              <button
                key={o}
                onClick={() => { onChange(o); setOpen(false) }}
                className={cn(
                  'w-full text-left px-4 py-2.5 text-sm transition-colors',
                  (value === o || (o === 'Any' && !active))
                    ? 'text-gold font-medium bg-gold-glow'
                    : 'text-muted hover:bg-[rgba(200,160,80,0.06)] hover:text-text',
                )}
              >
                {o}
              </button>
            ))}
          </div>
        </>
      )}
    </div>
  )
}

interface Props { className?: string }

export function FilterPanel({ className }: Props) {
  const { buyFilters: filters, setBuyFilters: setFilters } = useSearchStore()
  const [priceOpen, setPriceOpen] = useState(false)

  const priceLabel = filters.min_price || filters.max_price
    ? `${filters.min_price ? formatPrice(filters.min_price) : ''} – ${filters.max_price ? formatPrice(filters.max_price) : '∞'}`
    : 'Any'

  const activeCount = [
    filters.min_price || filters.max_price,
    filters.beds_min,
    filters.baths_min,
    filters.property_type,
  ].filter(Boolean).length

  const handleClear = () => setFilters({
    min_price: undefined, max_price: undefined,
    beds_min: undefined, baths_min: undefined,
    property_type: undefined, sort: 'recommended',
  })

  return (
    <div className={cn('flex items-center gap-2 flex-wrap', className)}>
      {/* Price dropdown */}
      <div className="relative">
        <button
          onClick={() => setPriceOpen((v) => !v)}
          className={cn(
            'flex items-center gap-1.5 px-4 py-2 rounded-full border text-[12px] font-mono uppercase tracking-[0.10em] transition-all whitespace-nowrap',
            priceLabel !== 'Any'
              ? 'bg-gold text-bg border-gold'
              : 'bg-transparent text-muted border-line hover:border-line-warm hover:text-text',
          )}
        >
          Price{priceLabel !== 'Any' && `: ${priceLabel}`}
          <ChevronDown className={cn('w-3.5 h-3.5 transition-transform', priceOpen && 'rotate-180')} strokeWidth={1.6} />
        </button>
        {priceOpen && (
          <>
            <div className="fixed inset-0 z-30" onClick={() => setPriceOpen(false)} />
            <div className="absolute top-full left-0 mt-2 bg-elevated border border-line-warm rounded-lg shadow-float z-40 py-1 min-w-[200px]">
              {PRICE_PRESETS.map((p) => (
                <button
                  key={p.label}
                  onClick={() => { setFilters({ min_price: p.min, max_price: p.max }); setPriceOpen(false) }}
                  className={cn(
                    'w-full text-left px-4 py-2.5 text-sm transition-colors',
                    !filters.min_price && !filters.max_price && p.label === 'Any'
                      ? 'text-gold font-medium bg-gold-glow'
                      : 'text-muted hover:bg-[rgba(200,160,80,0.06)] hover:text-text',
                  )}
                >
                  {p.label}
                </button>
              ))}
            </div>
          </>
        )}
      </div>

      {/* Beds */}
      <PillGroup
        label="Beds"
        options={BEDS_OPTIONS}
        value={filters.beds_min ? `${filters.beds_min}+` : 'Any'}
        onChange={(v) => setFilters({ beds_min: v === 'Any' ? undefined : parseInt(v) })}
      />

      {/* Baths */}
      <PillGroup
        label="Baths"
        options={BATHS_OPTIONS}
        value={filters.baths_min ? `${filters.baths_min}+` : 'Any'}
        onChange={(v) => setFilters({ baths_min: v === 'Any' ? undefined : parseFloat(v) })}
      />

      {/* Type */}
      <PillGroup
        label="Home Type"
        options={TYPES}
        value={filters.property_type ?? 'Any'}
        onChange={(v) => setFilters({ property_type: v === 'Any' ? undefined : v })}
      />

      {/* Sort */}
      <div className="ml-auto flex items-center gap-2">
        <span className="text-[11px] font-mono uppercase tracking-[0.12em] text-dim">Sort:</span>
        <select
          value={filters.sort ?? 'recommended'}
          onChange={(e) => setFilters({ sort: e.target.value as typeof filters.sort })}
          className="text-sm bg-card text-text border border-line rounded-md px-3 py-2 focus:outline-none focus:border-line-warm cursor-pointer"
        >
          {SORT_OPTIONS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
        </select>
      </div>

      {/* Clear */}
      {activeCount > 0 && (
        <button onClick={handleClear} className="flex items-center gap-1 text-[11px] font-mono uppercase tracking-[0.10em] text-muted hover:text-red-light transition-colors ml-1">
          <X className="w-3.5 h-3.5" strokeWidth={1.6} />
          Clear ({activeCount})
        </button>
      )}
    </div>
  )
}
