import { createFileRoute, useNavigate } from '@tanstack/react-router'
import { useQuery } from '@tanstack/react-query'
import { useState, useEffect } from 'react'
import {
  Bed, Bath, Square, MapPin, Calendar, ChevronLeft,
  Heart, Share2, Printer, CheckCircle2, Home, Ruler,
  TrendingUp, Phone, Mail, Camera,
} from 'lucide-react'
import { listingsApi, valuationApi, toursApi, usersApi } from '../api/client'
import { ListingCard } from '../components/listings/ListingCard'
import { Button } from '../components/ui/Button'
import { Input } from '../components/ui/Input'
import { formatPrice } from '../lib/formatters'
import { cn } from '../lib/cn'
import { useFeedStore } from '../store/feedStore'
import { useAuthStore } from '../store/authStore'

export const Route = createFileRoute('/listings/$id')({ component: ListingDetailPage })

const PROPERTY_GRADIENTS = [
  'from-[#3a2f1f] to-[#1f1812]',
  'from-[#2e2820] to-[#1a1612]',
  'from-[#3d3326] to-[#211c15]',
  'from-[#352c1e] to-[#1c1812]',
]

function ListingDetailPage() {
  const { id } = Route.useParams()
  const navigate = useNavigate()
  const listingId = parseInt(id)
  const { user } = useAuthStore()

  const [tourDate,         setTourDate]         = useState('')
  const [tourEmail,        setTourEmail]        = useState(user?.email || '')
  const [tourName,         setTourName]         = useState(user?.full_name || '')
  const [tourType,         setTourType]         = useState<'in-person' | 'virtual'>('in-person')
  const [tourDone,         setTourDone]         = useState(false)
  const [tourBudgetMin,    setTourBudgetMin]    = useState('')
  const [tourBudgetMax,    setTourBudgetMax]    = useState('')
  const [tourTimeline,     setTourTimeline]     = useState('')
  const [tourPropType,     setTourPropType]     = useState('')
  const [tourTimeSlot,     setTourTimeSlot]     = useState('')
  const [tourError,        setTourError]        = useState('')

  const TIME_SLOTS = [
    { id: 'morning',   label: 'Morning',   time: '9:00 AM – 11:00 AM' },
    { id: 'midday',    label: 'Midday',    time: '12:00 PM – 2:00 PM' },
    { id: 'afternoon', label: 'Afternoon', time: '3:00 PM – 5:00 PM' },
    { id: 'evening',   label: 'Evening',   time: '6:00 PM – 7:30 PM' },
  ]

  const { data: listing, isLoading, isError: listingError } = useQuery({
    queryKey: ['listing', listingId],
    queryFn:  () => listingsApi.getById(listingId),
    staleTime: 60_000,
    retry: 2,
    retryDelay: 2000,
    refetchOnWindowFocus: false,
  })

  const { isSaved, saveListing, unsaveListing, recordView } = useFeedStore()
  const liked = isSaved(listingId)

  useEffect(() => {
    if (!listing) return
    recordView({
      id: listing.id, address: listing.address, city: listing.city,
      state: listing.state, price: listing.price, beds: listing.beds,
      baths: listing.baths, sqft: listing.sqft, status: listing.status,
      property_type: listing.property_type, image_url: listing.image_url,
    })
  }, [listing?.id])

  const handleSave = () => {
    if (!listing) return
    if (liked) {
      unsaveListing(listing.id)
      usersApi.removeFavourite(listing.id).catch(() => {})
    } else {
      saveListing({
        id: listing.id, address: listing.address, city: listing.city,
        state: listing.state, price: listing.price, beds: listing.beds,
        baths: listing.baths, sqft: listing.sqft, status: listing.status,
        property_type: listing.property_type, image_url: listing.image_url,
      })
      usersApi.saveInterest(listing.id, {
        email: user?.email ?? undefined,
        name: user?.full_name ?? undefined,
      }).catch(() => {})
      usersApi.addFavourite(listing.id).catch(() => {})
    }
  }

  const handleShare = async () => {
    const url = window.location.href
    if (navigator.share) {
      await navigator.share({ title: listing?.address, url }).catch(() => {})
    } else {
      await navigator.clipboard.writeText(url)
      alert('Link copied to clipboard!')
    }
  }

  const { data: similar = [] } = useQuery({
    queryKey: ['similar', listingId],
    queryFn:  () => listingsApi.getSimilar(listingId, 4),
    enabled: !!listing,
  })

  const { data: valuation } = useQuery({
    queryKey: ['valuation', listingId],
    queryFn:  () => valuationApi.estimate(listingId),
    enabled: !!listing,
  })

  const handleTour = async () => {
    setTourError('')
    const slot = TIME_SLOTS.find((s) => s.id === tourTimeSlot)
    try {
      await toursApi.create(listingId, {
        preferred_date: tourDate,
        preferred_time: slot?.time,
        tour_type: tourType,
        contact_email: tourEmail,
        contact_name: tourName,
        budget_min: tourBudgetMin ? parseInt(tourBudgetMin) : undefined,
        budget_max: tourBudgetMax ? parseInt(tourBudgetMax) : undefined,
        timeline_months: tourTimeline ? parseInt(tourTimeline) : undefined,
        property_type_preference: tourPropType || undefined,
        user_id: user?.id,
      })
      setTourDone(true)
    } catch (err: any) {
      const msg = err?.response?.data?.detail || err?.message || ''
      if (msg.toLowerCase().includes('already have a tour') || err?.response?.status === 409) {
        setTourError(msg || 'You already have a tour scheduled on that date. Please choose a different date.')
      } else {
        setTourError('Unable to submit tour request. Please try again.')
      }
    }
  }

  if (isLoading) {
    return (
      <div className="max-w-6xl mx-auto px-4 py-8 space-y-4 bg-bg min-h-screen">
        <div className="h-96 acufy-shimmer rounded-lg border border-line" />
        <div className="h-8 acufy-shimmer rounded w-1/2" />
        <div className="h-4 acufy-shimmer rounded w-1/3" />
      </div>
    )
  }

  if (listingError || !listing) {
    return (
      <div className="bg-bg min-h-screen flex flex-col items-center justify-center py-32 text-center">
        <Home className="w-12 h-12 text-dim mb-4" strokeWidth={1.6} />
        <h2 className="text-h3 font-display text-text">{listingError ? 'Unable to load listing' : 'Listing not found'}</h2>
        <p className="text-sm text-muted mt-2">{listingError ? 'The server is taking too long to respond. Please try again.' : 'This listing may have been removed.'}</p>
        <Button variant="secondary" className="mt-5" onClick={() => listingError ? window.location.reload() : navigate({ to: '/buy' })}>
          {listingError ? 'Retry' : 'Back to search'}
        </Button>
      </div>
    )
  }

  const gradient = PROPERTY_GRADIENTS[Math.abs(listing.id) % PROPERTY_GRADIENTS.length]
  const statusKey = listing.status.toLowerCase()
  const statusStyle = statusKey === 'active' ? 'bg-[rgba(74,154,106,0.20)] border-[rgba(74,154,106,0.45)] text-green-light'
                    : statusKey === 'pending' ? 'bg-[rgba(200,100,40,0.20)] border-[rgba(200,100,40,0.45)] text-orange-light'
                    : 'bg-[rgba(80,72,64,0.30)] border-line text-dim'

  return (
    <div className="bg-bg min-h-screen pb-16 text-text">
      {/* Breadcrumb bar */}
      <div className="bg-card border-b border-line">
        <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
          <button onClick={() => navigate({ to: '/buy' })}
            className="flex items-center gap-1.5 text-[12px] font-mono uppercase tracking-[0.12em] text-muted hover:text-gold transition-colors">
            <ChevronLeft className="w-4 h-4" strokeWidth={1.6} /> Back to results
          </button>
          <div className="flex items-center gap-2">
            <button onClick={handleSave}
              className={cn('flex items-center gap-1.5 px-3 py-1.5 rounded-full text-[11px] font-mono uppercase tracking-[0.12em] border transition-colors',
                liked
                  ? 'text-gold border-line-warm bg-gold-glow'
                  : 'text-muted border-line hover:text-gold hover:border-line-warm')}>
              <Heart className={cn('w-4 h-4', liked && 'fill-gold')} strokeWidth={1.6} />
              {liked ? 'Saved' : 'Save'}
            </button>
            <button onClick={handleShare} className="flex items-center gap-1.5 px-3 py-1.5 rounded-full text-[11px] font-mono uppercase tracking-[0.12em] border border-line text-muted hover:text-gold hover:border-line-warm transition-colors">
              <Share2 className="w-4 h-4" strokeWidth={1.6} /> Share
            </button>
            <button onClick={() => window.print()} className="hidden sm:flex items-center gap-1.5 px-3 py-1.5 rounded-full text-[11px] font-mono uppercase tracking-[0.12em] border border-line text-muted hover:text-gold hover:border-line-warm transition-colors">
              <Printer className="w-4 h-4" strokeWidth={1.6} /> Print
            </button>
          </div>
        </div>
      </div>

      {/* Photo gallery */}
      <div className="max-w-6xl mx-auto px-4 pt-6">
        <div className="grid grid-cols-4 grid-rows-2 gap-2 h-[420px] rounded-lg overflow-hidden border border-line">
          <div className={cn('col-span-2 row-span-2 relative flex items-center justify-center bg-gradient-to-br', gradient)}>
            {listing.image_url && (
              <img
                src={listing.image_url}
                alt={listing.address}
                className="absolute inset-0 w-full h-full object-cover"
                onError={(e) => { (e.target as HTMLImageElement).style.display = 'none' }}
              />
            )}
            <div className="absolute inset-0 flex items-center justify-center opacity-20 pointer-events-none">
              <svg viewBox="0 0 300 240" className="w-56 fill-gold">
                <path d="M150 30 L270 120 L270 225 L180 225 L180 150 L120 150 L120 225 L30 225 L30 120 Z" />
                <rect x="122" y="150" width="56" height="75" opacity="0.5" />
              </svg>
            </div>
            <div className="absolute bottom-4 left-4 flex items-center gap-2 bg-black/55 backdrop-blur-sm text-white text-[11px] font-mono px-3 py-1.5 rounded-md z-10">
              <Camera className="w-4 h-4" strokeWidth={1.6} /> Photos
            </div>
          </div>
          {[...Array(4)].map((_, i) => (
            <div key={i} className={cn('relative overflow-hidden bg-gradient-to-br opacity-80', PROPERTY_GRADIENTS[(Math.abs(listing.id) + i + 1) % PROPERTY_GRADIENTS.length])}>
              {listing.image_url && (
                <img
                  src={listing.image_url}
                  alt=""
                  className="absolute inset-0 w-full h-full object-cover"
                  style={{ filter: `brightness(${0.7 + i * 0.1})` }}
                  onError={(e) => { (e.target as HTMLImageElement).style.display = 'none' }}
                />
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Main content */}
      <div className="max-w-6xl mx-auto px-4 mt-8 grid grid-cols-1 lg:grid-cols-3 gap-8">

        {/* Left / Main */}
        <div className="lg:col-span-2 space-y-6">

          {/* Price & basic info */}
          <div className="acufy-card p-6">
            <div className="flex items-start justify-between flex-wrap gap-4">
              <div>
                <div className="flex items-center gap-3 mb-3">
                  <span className={cn('px-3 py-1 rounded-full text-[10px] font-mono uppercase tracking-[0.12em] border', statusStyle)}>
                    {listing.status}
                  </span>
                  <span className="text-[10px] font-mono uppercase tracking-[0.12em] text-gold bg-gold-glow border border-line-warm px-3 py-1 rounded-full">
                    {listing.property_type}
                  </span>
                </div>
                <p className="font-display text-text" style={{ fontSize: 'clamp(32px, 4.5vw, 44px)', lineHeight: 1.1 }}>{formatPrice(listing.price)}</p>
                {listing.sqft > 0 && (
                  <p className="text-[12px] font-mono text-muted mt-2">
                    {formatPrice(Math.round(listing.price / listing.sqft))} / sqft
                  </p>
                )}
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-6 mt-5 pt-5 border-t border-line">
              {[
                { Icon: Bed,    val: `${listing.beds}`,        lbl: 'Beds' },
                { Icon: Bath,   val: `${listing.baths}`,       lbl: 'Baths' },
                { Icon: Square, val: listing.sqft > 0 ? listing.sqft.toLocaleString() : '—', lbl: 'Sq Ft' },
                { Icon: Ruler,  val: listing.lot_sqft > 0 ? listing.lot_sqft.toLocaleString() : '—', lbl: 'Lot' },
              ].map(({ Icon, val, lbl }) => (
                <div key={lbl} className="flex items-center gap-2.5">
                  <div className="w-10 h-10 bg-gold-glow border border-line-warm rounded-md flex items-center justify-center">
                    <Icon className="w-4 h-4 text-gold" strokeWidth={1.6} />
                  </div>
                  <div>
                    <p className="font-mono text-text leading-none">{val}</p>
                    <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-dim mt-1">{lbl}</p>
                  </div>
                </div>
              ))}
            </div>

            <div className="flex items-center gap-2 mt-5 pt-4 border-t border-line">
              <MapPin className="w-4 h-4 text-gold shrink-0" strokeWidth={1.6} />
              <p className="text-sm text-muted">
                <span className="font-medium text-text">{listing.address}</span>,{' '}
                {listing.city}, {listing.state} {listing.zip_code}
              </p>
            </div>
          </div>

          {/* Property details */}
          <div className="acufy-card p-6">
            <p className="text-label mb-4">Property Details</p>
            <h2 className="sr-only">Property Details</h2>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              {[
                ['Type',        listing.property_type],
                ['Year Built',  listing.year_built || '—'],
                ['Status',      listing.status],
                ['Bedrooms',    `${listing.beds}`],
                ['Bathrooms',   `${listing.baths}`],
                ['Living Area', listing.sqft > 0 ? `${listing.sqft.toLocaleString()} sqft` : '—'],
              ].map(([label, value]) => (
                <div key={String(label)} className="bg-bg-2 border border-line rounded-md p-3.5">
                  <p className="text-[10px] font-mono uppercase tracking-[0.14em] text-dim mb-1">{label}</p>
                  <p className="text-sm font-medium text-text">{value}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Description */}
          {listing.description && (
            <div className="acufy-card p-6">
              <p className="text-label mb-3">About this home</p>
              <p className="text-text text-[15px] leading-relaxed">{listing.description}</p>
            </div>
          )}

          {/* AVM estimate */}
          {valuation && valuation.estimate > 0 && (
            <div className="relative acufy-card !p-0 overflow-hidden">
              <div className="absolute inset-0 gold-radial-glow opacity-60 pointer-events-none" />
              <div className="relative p-6">
                <div className="flex items-center gap-2 mb-3">
                  <TrendingUp className="w-5 h-5 text-gold" strokeWidth={1.6} />
                  <p className="text-label !text-gold">HomeAI Estimate</p>
                  <span className="ml-auto text-[10px] font-mono uppercase tracking-[0.12em] bg-gold-glow border border-line-warm text-gold px-2 py-0.5 rounded-full">Beta</span>
                </div>
                <p className="font-display text-text mb-2" style={{ fontSize: 'clamp(32px, 4.5vw, 44px)', lineHeight: 1.05 }}>{formatPrice(valuation.estimate)}</p>
                <p className="text-muted text-sm">
                  Est. range: <span className="font-mono text-text">{formatPrice(valuation.low)} – {formatPrice(valuation.high)}</span>
                  {' · '}{valuation.confidence} confidence
                  {valuation.price_per_sqft && ` · $${valuation.price_per_sqft}/sqft`}
                </p>
              </div>
            </div>
          )}

          {/* Similar listings */}
          {similar.length > 0 && (
            <div>
              <p className="text-label mb-4">Similar Homes Nearby</p>
              <h2 className="sr-only">Similar Homes Nearby</h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {similar.map((s) => (
                  <ListingCard key={s.id} listing={s}
                    onClick={() => navigate({ to: '/listings/$id', params: { id: String(s.id) } })} />
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Right sidebar */}
        <div className="space-y-5">

          {/* Listing Agent */}
          <div className="acufy-card p-5">
            <p className="text-label mb-3">Listing Agent</p>
            <div className="flex items-center gap-3 mb-4">
              <div className="w-12 h-12 bg-gold-glow border border-line-warm rounded-full flex items-center justify-center text-gold font-mono text-lg flex-shrink-0">
                A
              </div>
              <div>
                <p className="font-medium text-text">Agent Name</p>
                <p className="text-[11px] font-mono uppercase tracking-[0.10em] text-dim">HomeAI Realty</p>
              </div>
            </div>
            <div className="flex gap-2">
              <Button variant="secondary" size="sm" fullWidth leftIcon={<Phone className="w-4 h-4" strokeWidth={1.6} />}>
                Call
              </Button>
              <Button variant="secondary" size="sm" fullWidth leftIcon={<Mail className="w-4 h-4" strokeWidth={1.6} />}>
                Email
              </Button>
            </div>
          </div>

          {/* Tour request card */}
          <div className="acufy-card p-6 sticky top-24">
            <h3 className="text-h3 font-display text-text mb-1">Schedule a Tour</h3>
            <p className="text-[12px] font-mono uppercase tracking-[0.10em] text-dim mb-5">Free · no-obligation viewing</p>

            {tourDone ? (
              <div className="flex flex-col items-center text-center py-4">
                <CheckCircle2 className="w-12 h-12 text-green-light mb-3" strokeWidth={1.6} />
                <p className="font-medium text-text">Request Submitted!</p>
                <p className="text-sm text-muted mt-1">A confirmation with your selected time slot has been sent to your email.</p>
              </div>
            ) : (
              <div className="space-y-3">
                <div className="flex gap-2 p-1 bg-bg-2 border border-line rounded-md">
                  {(['in-person', 'virtual'] as const).map((t) => (
                    <button key={t} onClick={() => setTourType(t)}
                      className={cn('flex-1 py-2 rounded-md text-[11px] font-mono uppercase tracking-[0.12em] transition-colors',
                        tourType === t ? 'bg-gold text-bg' : 'text-muted hover:text-text')}>
                      {t === 'in-person' ? 'In-Person' : 'Virtual'}
                    </button>
                  ))}
                </div>

                <Input label="Your Name" value={tourName} onChange={(e) => setTourName(e.target.value)} placeholder="Jane Smith" />
                <Input label="Email" type="email" value={tourEmail} onChange={(e) => setTourEmail(e.target.value)} placeholder="you@example.com" />
                <Input label="Preferred Date" type="date" value={tourDate} onChange={(e) => setTourDate(e.target.value)} min={new Date().toISOString().split('T')[0]} />

                <div>
                  <label className="text-label block mb-2">Select Time Slot</label>
                  <div className="grid grid-cols-2 gap-2">
                    {TIME_SLOTS.map((slot) => (
                      <button
                        key={slot.id}
                        type="button"
                        onClick={() => setTourTimeSlot(tourTimeSlot === slot.id ? '' : slot.id)}
                        className={cn(
                          'flex flex-col items-center justify-center py-2.5 px-2 rounded-md border text-[11px] font-mono uppercase tracking-[0.10em] transition-all',
                          tourTimeSlot === slot.id
                            ? 'border-gold bg-gold-glow text-gold'
                            : 'border-line text-muted hover:border-line-warm hover:text-text',
                        )}
                      >
                        <span>{slot.label}</span>
                        <span className="text-[9px] text-dim mt-0.5 normal-case tracking-normal">{slot.time}</span>
                      </button>
                    ))}
                  </div>
                </div>

                <div className="flex gap-2">
                  <Input label="Budget Min" type="number" value={tourBudgetMin} onChange={(e) => setTourBudgetMin(e.target.value)} placeholder="200000" />
                  <Input label="Budget Max" type="number" value={tourBudgetMax} onChange={(e) => setTourBudgetMax(e.target.value)} placeholder="500000" />
                </div>

                <div className="flex gap-2">
                  <div className="flex-1">
                    <label className="text-label block mb-2">Timeline</label>
                    <select value={tourTimeline} onChange={(e) => setTourTimeline(e.target.value)} className="acufy-input">
                      <option value="">Any</option>
                      <option value="1">1 month</option>
                      <option value="3">3 months</option>
                      <option value="6">6 months</option>
                      <option value="12">12 months</option>
                    </select>
                  </div>
                  <div className="flex-1">
                    <label className="text-label block mb-2">Property Type</label>
                    <select value={tourPropType} onChange={(e) => setTourPropType(e.target.value)} className="acufy-input">
                      <option value="">Any</option>
                      <option value="Single Family">Single Family</option>
                      <option value="Condo">Condo</option>
                      <option value="Townhouse">Townhouse</option>
                      <option value="Multi-Family">Multi-Family</option>
                    </select>
                  </div>
                </div>

                {tourError && (
                  <div className="rounded-md bg-[rgba(192,80,64,0.10)] border border-[rgba(192,80,64,0.35)] px-3 py-2 text-sm text-red-light">
                    {tourError}
                  </div>
                )}

                <Button fullWidth onClick={handleTour} leftIcon={<Calendar className="w-4 h-4" strokeWidth={1.6} />}>
                  Request {tourType === 'virtual' ? 'Virtual' : 'In-Person'} Tour
                </Button>

                <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-center text-dim">
                  By continuing you agree to our Terms of Use
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
