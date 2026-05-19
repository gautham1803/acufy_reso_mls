import { Bed, Bath, Square, Heart, ArrowUpRight } from 'lucide-react'
import { useFeedStore } from '../../store/feedStore'
import { useAuthStore } from '../../store/authStore'
import { usersApi } from '../../api/client'
import { formatPriceShort } from '../../lib/formatters'
import { cn } from '../../lib/cn'
import type { ListingCard as ListingCardType } from '../../types'

interface Props {
  listing: ListingCardType
  variant?: 'buy' | 'rent'
  onClick?: () => void
  className?: string
  /** "horizontal" = image left, content right (list view).
   *  "row"        = compact one-line row (table view). */
  layout?: 'horizontal' | 'row'
}

const PROPERTY_GRADIENTS = [
  'from-[#3a2f1f] to-[#1f1812]',
  'from-[#2e2820] to-[#1a1612]',
  'from-[#3d3326] to-[#211c15]',
  'from-[#352c1e] to-[#1c1812]',
]

export function ListingRow({ listing, variant = 'buy', onClick, className, layout = 'horizontal' }: Props) {
  const { isSaved, saveListing, unsaveListing } = useFeedStore()
  const { user } = useAuthStore()
  const liked = isSaved(listing.id)
  const gradient = PROPERTY_GRADIENTS[Math.abs(listing.id) % PROPERTY_GRADIENTS.length]
  const daysOnMarket = (Math.abs(listing.id) % 200) + 1
  const estimatedRent = Math.round(listing.price / 200)

  const handleToggleSave = (e: React.MouseEvent) => {
    e.stopPropagation()
    if (liked) {
      unsaveListing(listing.id)
      usersApi.removeFavourite(listing.id).catch(() => {})
    } else {
      saveListing({
        id: listing.id,
        address: listing.address,
        city: listing.city,
        state: listing.state,
        price: listing.price,
        beds: listing.beds,
        baths: listing.baths,
        sqft: listing.sqft,
        status: listing.status,
        property_type: listing.property_type,
        image_url: listing.image_url,
      })
      usersApi.saveInterest(listing.id, {
        email: user?.email ?? undefined,
        name: user?.full_name ?? undefined,
      }).catch(() => {})
      usersApi.addFavourite(listing.id).catch(() => {})
    }
  }

  if (layout === 'row') {
    return (
      <button
        onClick={onClick}
        className={cn(
          'w-full grid grid-cols-[1fr_auto_auto] sm:grid-cols-[1fr_auto_auto_auto] gap-4 items-center px-5 py-4 text-left',
          'border-b border-line last:border-0 hover:bg-gold-glow/40 transition-colors group',
          className,
        )}
      >
        <div className="min-w-0">
          <p className="text-sm font-medium text-text truncate">{listing.address}</p>
          <p className="text-[12px] text-muted truncate">{listing.city}, {listing.state}</p>
        </div>
        <div className="hidden sm:flex items-center gap-3 text-[12px] font-mono text-muted">
          <span>{listing.beds} bd</span>
          <span className="text-line">·</span>
          <span>{listing.baths} ba</span>
          {listing.sqft > 0 && (
            <>
              <span className="text-line">·</span>
              <span>{listing.sqft.toLocaleString()} sqft</span>
            </>
          )}
        </div>
        <span className="text-[11px] font-mono text-dim">{daysOnMarket}d</span>
        <p className="font-display text-text text-xl sm:text-2xl leading-none">
          {variant === 'rent' ? `~${formatPriceShort(estimatedRent)}/mo` : formatPriceShort(listing.price)}
        </p>
      </button>
    )
  }

  // horizontal layout
  return (
    <div
      onClick={onClick}
      className={cn(
        'acufy-card cursor-pointer group overflow-hidden',
        'flex flex-col sm:flex-row',
        className,
      )}
    >
      {/* Image */}
      <div className={cn(
        'relative w-full sm:w-64 h-48 sm:h-auto shrink-0 bg-gradient-to-br overflow-hidden',
        gradient,
      )}>
        {listing.image_url ? (
          <img
            src={listing.image_url}
            alt={listing.address}
            className="absolute inset-0 w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
            onError={(e) => { (e.target as HTMLImageElement).style.display = 'none' }}
          />
        ) : (
          <div className="absolute inset-0 flex items-center justify-center opacity-30">
            <svg viewBox="0 0 200 160" className="w-32 fill-gold">
              <path d="M100 20 L180 80 L180 150 L120 150 L120 100 L80 100 L80 150 L20 150 L20 80 Z" />
            </svg>
          </div>
        )}

        {Math.abs(listing.id) % 3 === 0 && (
          <span className="absolute top-3 left-3 text-[10px] font-mono uppercase tracking-[0.12em] px-2 py-0.5 rounded-full bg-[rgba(192,80,64,0.25)] border border-[rgba(192,80,64,0.45)] text-red-light backdrop-blur-sm">
            Price Drop
          </span>
        )}

        <button
          onClick={handleToggleSave}
          aria-label={liked ? 'Remove from favorites' : 'Add to favorites'}
          className="absolute top-3 right-3 w-8 h-8 bg-black/45 backdrop-blur-sm rounded-full flex items-center justify-center hover:bg-gold transition-colors"
        >
          <Heart className={cn('w-4 h-4 transition-colors', liked ? 'fill-gold text-gold' : 'text-white')} strokeWidth={1.6} />
        </button>
      </div>

      {/* Body */}
      <div className="flex-1 p-5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 min-w-0">
        <div className="min-w-0 flex-1">
          <p className="font-display text-text text-2xl sm:text-3xl leading-none mb-2">
            {variant === 'rent' ? `~${formatPriceShort(estimatedRent)}/mo` : formatPriceShort(listing.price)}
          </p>
          <p className="text-sm font-medium text-text truncate">{listing.address}</p>
          <p className="text-[12px] text-muted mt-0.5 truncate">{listing.city}, {listing.state}</p>

          <div className="flex items-center gap-3 mt-3 text-[12px] font-mono text-muted">
            <span className="flex items-center gap-1">
              <Bed className="w-3.5 h-3.5 text-dim" strokeWidth={1.6} />{listing.beds} <span className="text-dim">bd</span>
            </span>
            <span className="text-line">|</span>
            <span className="flex items-center gap-1">
              <Bath className="w-3.5 h-3.5 text-dim" strokeWidth={1.6} />{listing.baths} <span className="text-dim">ba</span>
            </span>
            {listing.sqft > 0 && (
              <>
                <span className="text-line">|</span>
                <span className="flex items-center gap-1">
                  <Square className="w-3.5 h-3.5 text-dim" strokeWidth={1.6} />{listing.sqft.toLocaleString()} <span className="text-dim">sqft</span>
                </span>
              </>
            )}
            <span className="text-line ml-2">|</span>
            <span className="text-dim">{daysOnMarket}d</span>
          </div>

          <p className="text-[11px] font-mono uppercase tracking-[0.10em] text-muted mt-3">
            Listed by <span className="text-text">{listing.source === 'seller' ? 'Owner' : 'Acufy Agent'}</span>
          </p>
        </div>

        <div className="hidden sm:flex items-start shrink-0">
          <span className="inline-flex items-center gap-1 text-[10px] font-mono uppercase tracking-[0.12em] text-gold bg-gold-glow border border-line-warm px-2 py-1 rounded-full">
            <ArrowUpRight className="w-3 h-3" strokeWidth={1.6} />
            View
          </span>
        </div>
      </div>
    </div>
  )
}
