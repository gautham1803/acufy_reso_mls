import { createFileRoute, useNavigate } from '@tanstack/react-router'
import { Heart, Clock, Home, Trash2, Lock } from 'lucide-react'
import { useFeedStore } from '../store/feedStore'
import { useAuthStore } from '../store/authStore'
import { useAuthModal } from '../store/authModalStore'
import { Button } from '../components/ui/Button'
import { formatPrice } from '../lib/formatters'
import { cn } from '../lib/cn'

export const Route = createFileRoute('/feed')({ component: FeedPage })

function PropertyCard({
  id, address, city, state, price, beds, baths, sqft, status, property_type, image_url,
  onRemove, badge,
}: {
  id: number; address: string; city: string; state: string; price: number
  beds: number; baths: number; sqft: number; status: string; property_type: string
  image_url?: string | null; onRemove?: () => void; badge?: string
}) {
  const navigate = useNavigate()
  const statusKey = status.toLowerCase()
  const statusStyle = statusKey === 'active'  ? 'bg-[rgba(74,154,106,0.20)] border-[rgba(74,154,106,0.45)] text-green-light'
                    : statusKey === 'pending' ? 'bg-[rgba(200,100,40,0.20)] border-[rgba(200,100,40,0.45)] text-orange-light'
                    : 'bg-[rgba(80,72,64,0.45)] border-line text-dim'

  return (
    <div className="acufy-card overflow-hidden group">
      <div
        className="relative h-44 bg-gradient-to-br from-[#3a2f1f] to-[#1f1812] cursor-pointer"
        onClick={() => navigate({ to: '/listings/$id', params: { id: String(id) } })}
      >
        {image_url ? (
          <img src={image_url} alt={address} className="absolute inset-0 w-full h-full object-cover" />
        ) : (
          <div className="absolute inset-0 flex items-center justify-center">
            <Home className="w-12 h-12 text-gold opacity-40" strokeWidth={1.4} />
          </div>
        )}
        <span className={cn('absolute top-3 left-3 text-[10px] font-mono uppercase tracking-[0.12em] px-2 py-0.5 rounded-full border', statusStyle)}>
          {status}
        </span>
        {badge && (
          <span className="absolute top-3 right-3 text-[10px] font-mono uppercase tracking-[0.10em] bg-black/55 backdrop-blur-sm text-white px-2 py-0.5 rounded-full">
            {badge}
          </span>
        )}
      </div>

      <div className="p-4">
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0">
            <p className="font-display text-text text-lg leading-tight">{formatPrice(price)}</p>
            <p className="text-[12px] text-muted mt-0.5 truncate">{address}, {city}, {state}</p>
          </div>
          {onRemove && (
            <button
              onClick={onRemove}
              className="shrink-0 p-1.5 rounded-md text-muted hover:text-red-light hover:bg-[rgba(192,80,64,0.10)] transition-colors"
              title="Remove"
              aria-label="Remove"
            >
              <Trash2 className="w-4 h-4" strokeWidth={1.6} />
            </button>
          )}
        </div>
        <div className="flex items-center gap-3 mt-3 text-[12px] font-mono text-muted">
          <span>{beds} bd</span>
          <span className="text-line">·</span>
          <span>{baths} ba</span>
          {sqft > 0 && <>
            <span className="text-line">·</span>
            <span>{sqft.toLocaleString()} sqft</span>
          </>}
          <span className="ml-auto text-[10px] uppercase tracking-[0.10em] text-dim">{property_type}</span>
        </div>
        <Button
          fullWidth
          size="sm"
          className="mt-4"
          onClick={() => navigate({ to: '/listings/$id', params: { id: String(id) } })}
        >
          View Details
        </Button>
      </div>
    </div>
  )
}

function EmptyState({ icon: Icon, title, desc }: { icon: typeof Heart; title: string; desc: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      <div className="w-14 h-14 bg-gold-glow border border-line-warm rounded-full flex items-center justify-center mb-4">
        <Icon className="w-6 h-6 text-gold" strokeWidth={1.6} />
      </div>
      <p className="font-medium text-text mb-1">{title}</p>
      <p className="text-sm text-muted max-w-xs">{desc}</p>
    </div>
  )
}

export function FeedPage() {
  const { user } = useAuthStore()
  const { openModal } = useAuthModal()
  const { saved, recentlyViewed, unsaveListing } = useFeedStore()

  if (!user) {
    return (
      <div className="min-h-screen bg-bg flex flex-col items-center justify-center gap-4 text-center px-4 text-text">
        <div className="w-14 h-14 bg-gold-glow border border-line-warm rounded-full flex items-center justify-center">
          <Lock className="w-7 h-7 text-gold" strokeWidth={1.6} />
        </div>
        <h2 className="text-h2 font-display text-text">Sign in to view your Feed</h2>
        <p className="text-sm text-muted max-w-xs">Your saved homes and recently viewed properties are stored here.</p>
        <Button size="lg" onClick={() => openModal()}>Sign In</Button>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-bg text-text">
      <div className="max-w-page mx-auto px-4 sm:px-6 py-10 space-y-14">

        {/* Saved Homes */}
        <section>
          <div className="flex items-center gap-2.5 mb-6">
            <Heart className="w-5 h-5 text-gold fill-gold" strokeWidth={1.6} />
            <h2 className="text-h2 font-display text-text">Saved Homes</h2>
            {saved.length > 0 && (
              <span className="ml-1 px-2.5 py-0.5 bg-gold-glow border border-line-warm text-gold text-[11px] font-mono uppercase tracking-[0.10em] rounded-full">
                {saved.length}
              </span>
            )}
          </div>

          {saved.length === 0 ? (
            <EmptyState
              icon={Heart}
              title="No saved homes yet"
              desc="Tap the Save button on any listing to keep track of homes you love."
            />
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
              {saved.map((l) => (
                <PropertyCard
                  key={l.id}
                  {...l}
                  badge={new Date(l.savedAt).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                  onRemove={() => unsaveListing(l.id)}
                />
              ))}
            </div>
          )}
        </section>

        {/* Recently Viewed */}
        <section>
          <div className="flex items-center gap-2.5 mb-6">
            <Clock className="w-5 h-5 text-gold" strokeWidth={1.6} />
            <h2 className="text-h2 font-display text-text">Recently Viewed</h2>
            {recentlyViewed.length > 0 && (
              <span className="ml-1 px-2.5 py-0.5 bg-gold-glow border border-line-warm text-gold text-[11px] font-mono uppercase tracking-[0.10em] rounded-full">
                {recentlyViewed.length}
              </span>
            )}
          </div>

          {recentlyViewed.length === 0 ? (
            <EmptyState
              icon={Clock}
              title="No recently viewed homes"
              desc="Properties you view will appear here so you can easily find them again."
            />
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
              {recentlyViewed.map((l) => (
                <PropertyCard
                  key={l.id}
                  {...l}
                  badge={timeAgo(l.viewedAt)}
                />
              ))}
            </div>
          )}
        </section>

      </div>
    </div>
  )
}

function timeAgo(ts: number): string {
  const diff = Date.now() - ts
  const mins = Math.floor(diff / 60_000)
  if (mins < 1) return 'Just now'
  if (mins < 60) return `${mins}m ago`
  const hrs = Math.floor(mins / 60)
  if (hrs < 24) return `${hrs}h ago`
  return `${Math.floor(hrs / 24)}d ago`
}
