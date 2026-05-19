import { Bed, Bath, Square, Heart, MapPin, Camera, CheckCircle2 } from 'lucide-react'
import { cn } from '../../lib/cn'
import { formatPrice } from '../../lib/formatters'
import type { ListingCard as ListingCardType } from '../../types'
import { useFeedStore } from '../../store/feedStore'
import { useAuthStore } from '../../store/authStore'
import { usersApi } from '../../api/client'

interface Props {
  listing: ListingCardType
  onClick?: () => void
  className?: string
  variant?: 'buy' | 'rent'
}

const STATUS_STYLES: Record<string, string> = {
  active:  'bg-[rgba(74,154,106,0.20)] border border-[rgba(74,154,106,0.45)] text-green-light',
  pending: 'bg-[rgba(200,100,40,0.20)] border border-[rgba(200,100,40,0.45)] text-orange-light',
  sold:    'bg-[rgba(80,72,64,0.45)] border border-line text-dim',
  closed:  'bg-[rgba(80,72,64,0.45)] border border-line text-dim',
}

const PROPERTY_GRADIENTS = [
  'from-[#3a2f1f] to-[#1f1812]',
  'from-[#2e2820] to-[#1a1612]',
  'from-[#3d3326] to-[#211c15]',
  'from-[#352c1e] to-[#1c1812]',
  'from-[#332b1f] to-[#1e1813]',
  'from-[#3a311f] to-[#211a13]',
]

export function ListingCard({ listing, onClick, className, variant = 'buy' }: Props) {
  const { isSaved, saveListing, unsaveListing } = useFeedStore()
  const { user } = useAuthStore()
  const liked = isSaved(listing.id)
  const gradient = PROPERTY_GRADIENTS[Math.abs(listing.id) % PROPERTY_GRADIENTS.length]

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
  const statusKey = listing.status.toLowerCase()
  const statusStyle = STATUS_STYLES[statusKey] ?? 'bg-[rgba(80,72,64,0.45)] border border-line text-dim'
  const emi = Math.round((listing.price * 0.8 * 0.068 / 12) / (1 - Math.pow(1 + 0.068 / 12, -360)))
  const estimatedRent = Math.round(listing.price / 200)

  return (
    <div
      onClick={onClick}
      className={cn(
        'acufy-card overflow-hidden cursor-pointer group',
        className,
      )}
    >
      {/* Image area */}
      <div className={cn('relative h-52 bg-gradient-to-br overflow-hidden', gradient)}>
        {listing.image_url ? (
          <img
            src={listing.image_url}
            alt={listing.address}
            className="absolute inset-0 w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
            onError={(e) => { (e.target as HTMLImageElement).style.display = 'none' }}
          />
        ) : (
          <div className="absolute inset-0 flex items-center justify-center opacity-20">
            <svg viewBox="0 0 200 160" className="w-40 fill-gold">
              <path d="M100 20 L180 80 L180 150 L120 150 L120 100 L80 100 L80 150 L20 150 L20 80 Z" />
              <rect x="85" y="100" width="30" height="50" fill="currentColor" opacity="0.5" />
              <rect x="120" y="90" width="30" height="25" fill="currentColor" opacity="0.5" />
              <rect x="50" y="90" width="25" height="25" fill="currentColor" opacity="0.5" />
            </svg>
          </div>
        )}

        {/* Price overlay */}
        <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/85 via-black/45 to-transparent p-4">
          {variant === 'rent' ? (
            <>
              <p className="text-white text-xl font-display">~{formatPrice(estimatedRent)}/mo</p>
              <p className="text-white/70 text-[11px] font-mono uppercase tracking-[0.10em] mt-0.5">Est. monthly rent</p>
            </>
          ) : (
            <>
              <p className="text-white text-xl font-display">{formatPrice(listing.price)}</p>
              <p className="text-white/70 text-[11px] font-mono mt-0.5">~{formatPrice(emi)}/mo</p>
            </>
          )}
        </div>

        {/* Status badge */}
        <div className={cn('absolute top-3 left-3 px-2.5 py-1 rounded-full text-[10px] font-mono uppercase tracking-[0.14em]', statusStyle)}>
          {listing.status}
        </div>

        {/* Owner Listed / AI score badge */}
        {listing.source === 'seller' ? (
          <div className="absolute top-10 left-3 mt-1 bg-gold-glow border border-line-warm text-gold text-[10px] px-2 py-0.5 rounded-md font-mono uppercase tracking-[0.10em] backdrop-blur-sm">
            Owner Listed
          </div>
        ) : (
          Math.abs(listing.id) % 7 < 4 && (
            <div className="absolute top-10 left-3 mt-1 bg-gold/85 text-bg text-[10px] px-2 py-0.5 rounded-md font-mono font-bold uppercase tracking-[0.10em] backdrop-blur-sm">
              AI ★{75 + (Math.abs(listing.id) % 25)}
            </div>
          )
        )}

        {/* Photo count */}
        <div className="absolute bottom-3 right-3 flex items-center gap-1 bg-black/45 backdrop-blur-sm text-white text-[11px] font-mono px-2 py-1 rounded-md">
          <Camera className="w-3 h-3" strokeWidth={1.6} />
          <span>12</span>
        </div>

        {/* Favorite */}
        <button
          onClick={handleToggleSave}
          aria-label={liked ? 'Remove from favorites' : 'Add to favorites'}
          className="absolute top-3 right-3 w-8 h-8 bg-bg/85 backdrop-blur-sm rounded-full flex items-center justify-center border border-line-warm hover:bg-gold-glow transition-colors"
        >
          <Heart className={cn('w-4 h-4 transition-colors', liked ? 'fill-gold text-gold' : 'text-muted')} strokeWidth={1.6} />
        </button>
      </div>

      {/* Card body */}
      <div className="p-4 space-y-3">
        {/* Stats row — flex-wrap with whitespace-nowrap per item so nothing truncates */}
        <div className="flex flex-wrap items-center gap-x-2.5 gap-y-1 text-[12px] font-mono text-text">
          <span className="inline-flex items-center gap-1 whitespace-nowrap">
            <Bed className="w-3.5 h-3.5 text-dim shrink-0" strokeWidth={1.6} />
            {listing.beds} <span className="text-dim font-normal">bd</span>
          </span>
          <span className="text-line" aria-hidden>·</span>
          <span className="inline-flex items-center gap-1 whitespace-nowrap">
            <Bath className="w-3.5 h-3.5 text-dim shrink-0" strokeWidth={1.6} />
            {listing.baths} <span className="text-dim font-normal">ba</span>
          </span>
          {listing.sqft > 0 && (
            <>
              <span className="text-line" aria-hidden>·</span>
              <span className="inline-flex items-center gap-1 whitespace-nowrap">
                <Square className="w-3.5 h-3.5 text-dim shrink-0" strokeWidth={1.6} />
                {listing.sqft.toLocaleString()} <span className="text-dim font-normal">sqft</span>
              </span>
            </>
          )}
        </div>

        {/* Address — two clean lines, never truncates mid-word */}
        <div className="flex items-start gap-1.5 min-w-0">
          <MapPin className="w-3.5 h-3.5 text-gold mt-0.5 shrink-0" strokeWidth={1.6} />
          <div className="min-w-0 flex-1">
            {listing.address && (
              <p className="text-[13px] text-text font-medium truncate leading-snug">{listing.address}</p>
            )}
            <p className="text-[11px] font-mono uppercase tracking-[0.08em] text-muted truncate mt-0.5">
              {listing.city}, {listing.state}
            </p>
          </div>
        </div>

        {/* Property type tag + verified line on the same row */}
        <div className="flex items-center justify-between gap-2 pt-1">
          <span className="inline-block text-[10px] font-mono uppercase tracking-[0.12em] text-gold bg-gold-glow border border-line-warm px-2 py-0.5 rounded-md truncate max-w-[55%]">
            {listing.property_type}
          </span>
          {listing.source === 'seller' ? (
            <span className="inline-flex items-center gap-1 text-[10px] font-mono uppercase tracking-[0.10em] text-gold shrink-0">
              <CheckCircle2 className="w-3 h-3" strokeWidth={1.6} />
              Owner
            </span>
          ) : (
            <span className="inline-flex items-center gap-1 text-[10px] font-mono uppercase tracking-[0.10em] text-green-light shrink-0">
              <CheckCircle2 className="w-3 h-3" strokeWidth={1.6} />
              MLS Verified
            </span>
          )}
        </div>
      </div>
    </div>
  )
}
