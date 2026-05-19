import { createFileRoute } from '@tanstack/react-router'
import { useState, useRef } from 'react'
import {
  Home, TrendingUp, CheckCircle2, ArrowRight, DollarSign, Users, Star,
  X, ChevronRight, Upload, Loader2, Building2, UserCircle, Tag,
  CheckCircle, Image as ImageIcon,
} from 'lucide-react'
import { Button } from '../components/ui/Button'
import { Input } from '../components/ui/Input'
import { formatPrice } from '../lib/formatters'
import { cn } from '../lib/cn'

export const Route = createFileRoute('/sell')({ component: SellPage })

const STEPS = [
  { icon: Home,         title: 'Get Your Home Value',    desc: 'Enter your address for an AI-powered estimate based on recent comparable sales.' },
  { icon: TrendingUp,   title: 'Review Market Analysis', desc: 'See pricing trends, days-on-market, and competition in your neighborhood.' },
  { icon: Users,        title: 'Connect with an Agent',  desc: 'Match with a top-rated local agent who knows your market.' },
  { icon: CheckCircle2, title: 'List & Close',           desc: 'Professional photography, listing syndication, and negotiation support.' },
]

const STATS = [
  { value: '14 days', label: 'Avg. days to offer' },
  { value: '98.2%',  label: 'List-to-sale price ratio' },
  { value: '4.9★',   label: 'Agent rating average' },
  { value: '$487K',  label: 'Median sale price' },
]

const REASONS = ['Upgrading to larger home', 'Downsizing', 'Relocating', 'Investment/financial', 'Family changes', 'Other']

type PopupStep = 'choice' | 'personal' | 'property' | 'price' | 'success' | 'agent_form' | 'agent_success'

interface PersonalData { name: string; occupation: string; reason: string }
interface PropertyData {
  address: string; city: string; state: string
  yearBuilt: string; beds: string; baths: string; sqft: string; hasPool: boolean
  images: File[]
}
interface PriceData { pricePerSqft: string; totalPrice: string }

function parseAddress(raw: string): { city: string; state: string } {
  const parts = raw.split(',').map((p) => p.trim())
  if (parts.length >= 3) {
    const city = parts[parts.length - 2]
    const statePart = parts[parts.length - 1].trim().split(' ')[0]
    return { city, state: statePart }
  }
  if (parts.length === 2) {
    const tokens = parts[1].trim().split(' ')
    if (tokens.length >= 2) return { city: tokens.slice(0, -1).join(' '), state: tokens[tokens.length - 1] }
    return { city: parts[0], state: parts[1] }
  }
  return { city: '', state: '' }
}

function SellModal({ onClose }: { onClose: () => void }) {
  const [step, setStep] = useState<PopupStep>('choice')
  const [personal, setPersonal] = useState<PersonalData>({ name: '', occupation: '', reason: '' })
  const [property, setProperty] = useState<PropertyData>({
    address: '', city: '', state: '', yearBuilt: '', beds: '', baths: '', sqft: '', hasPool: false, images: [],
  })
  const [price, setPrice] = useState<PriceData>({ pricePerSqft: '', totalPrice: '' })
  const [submitting, setSubmitting] = useState(false)
  const [previewUrls, setPreviewUrls] = useState<string[]>([])
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [agentForm, setAgentForm] = useState({ name: '', email: '', phone: '', address: '', city: '', totalPrice: '' })

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files ?? [])
    const combined = [...property.images, ...files].slice(0, 10)
    setProperty((p) => ({ ...p, images: combined }))
    setPreviewUrls(combined.map((f) => URL.createObjectURL(f)))
  }

  const removeImage = (idx: number) => {
    const next = property.images.filter((_, i) => i !== idx)
    setProperty((p) => ({ ...p, images: next }))
    setPreviewUrls(next.map((f) => URL.createObjectURL(f)))
  }

  const handlePricePerSqft = (val: string) => {
    const pps = parseFloat(val)
    const sqft = parseFloat(property.sqft)
    if (!isNaN(pps) && !isNaN(sqft) && sqft > 0) {
      setPrice({ pricePerSqft: val, totalPrice: String(Math.round(pps * sqft)) })
    } else {
      setPrice((p) => ({ ...p, pricePerSqft: val }))
    }
  }

  const handleSubmit = async () => {
    setSubmitting(true)
    try {
      const formData = new FormData()
      formData.append('name', personal.name)
      formData.append('occupation', personal.occupation)
      formData.append('reason', personal.reason)
      formData.append('address', property.address)
      formData.append('city', property.city)
      formData.append('state', property.state)
      formData.append('year_built', property.yearBuilt)
      formData.append('beds', property.beds)
      formData.append('baths', property.baths)
      formData.append('sqft', property.sqft)
      formData.append('has_pool', String(property.hasPool))
      formData.append('price_per_sqft', price.pricePerSqft)
      formData.append('total_price', price.totalPrice)
      property.images.forEach((img) => formData.append('images', img))

      await fetch('/api/v1/sell/submit', { method: 'POST', body: formData })
      setStep('success')
    } catch {
      setStep('success')
    } finally {
      setSubmitting(false)
    }
  }

  const canProceedPersonal = personal.name.trim() && personal.reason
  const canProceedProperty = property.address.trim() && property.city.trim() && property.beds && property.baths

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm">
      <div className="bg-elevated border border-line-warm rounded-lg shadow-float w-full max-w-lg max-h-[90vh] overflow-y-auto relative text-text">

        {step === 'choice' && (
          <div className="p-8">
            <button onClick={onClose} aria-label="Close" className="absolute top-5 right-5 text-muted hover:text-text transition-colors">
              <X className="w-5 h-5" strokeWidth={1.6} />
            </button>
            <div className="text-center mb-8">
              <div className="w-14 h-14 bg-gold-glow border border-line-warm rounded-md flex items-center justify-center mx-auto mb-4">
                <Home className="w-6 h-6 text-gold" strokeWidth={1.6} />
              </div>
              <h2 className="text-h3 font-display text-text mb-2">How would you like to sell?</h2>
              <p className="text-sm text-muted">Choose the option that works best for you</p>
            </div>
            <div className="space-y-3">
              <button
                onClick={() => setStep('personal')}
                className="w-full text-left p-5 border border-line hover:border-line-warm hover:bg-gold-glow/40 rounded-md transition-all group"
              >
                <div className="flex items-start gap-4">
                  <div className="w-11 h-11 bg-gold-glow border border-line-warm rounded-md flex items-center justify-center shrink-0 group-hover:bg-gold/20 transition-colors">
                    <Building2 className="w-5 h-5 text-gold" strokeWidth={1.6} />
                  </div>
                  <div>
                    <p className="font-medium text-text mb-1">Post Directly</p>
                    <p className="text-sm text-muted leading-snug">List your property yourself — set your own price, upload photos, and manage inquiries.</p>
                  </div>
                  <ChevronRight className="w-5 h-5 text-muted group-hover:text-gold ml-auto shrink-0 mt-1 transition-colors" strokeWidth={1.6} />
                </div>
              </button>

              <button
                onClick={() => setStep('agent_form')}
                className="w-full text-left p-5 border border-line hover:border-line-warm hover:bg-gold-glow/40 rounded-md transition-all group"
              >
                <div className="flex items-start gap-4">
                  <div className="w-11 h-11 bg-[rgba(74,154,106,0.15)] border border-[rgba(74,154,106,0.35)] rounded-md flex items-center justify-center shrink-0 transition-colors">
                    <Users className="w-5 h-5 text-green-light" strokeWidth={1.6} />
                  </div>
                  <div>
                    <p className="font-medium text-text mb-1">Post with an Agent</p>
                    <p className="text-sm text-muted leading-snug">Connect with a top-rated local agent who handles everything — marketing, showings, and negotiations.</p>
                  </div>
                  <ChevronRight className="w-5 h-5 text-muted group-hover:text-gold ml-auto shrink-0 mt-1 transition-colors" strokeWidth={1.6} />
                </div>
              </button>
            </div>
          </div>
        )}

        {step === 'personal' && (
          <div className="p-8">
            <button onClick={onClose} aria-label="Close" className="absolute top-5 right-5 text-muted hover:text-text transition-colors">
              <X className="w-5 h-5" strokeWidth={1.6} />
            </button>
            <StepHeader icon={UserCircle} step={1} total={3} title="Your Details" />
            <div className="space-y-4 mt-6">
              <Input label="Full name *" value={personal.name} onChange={(e) => setPersonal((p) => ({ ...p, name: e.target.value }))} placeholder="Jane Smith" />
              <Input label="Occupation" value={personal.occupation} onChange={(e) => setPersonal((p) => ({ ...p, occupation: e.target.value }))} placeholder="Software Engineer, Teacher, etc." />
              <div>
                <label className="text-label block mb-2">Reason for selling *</label>
                <div className="grid grid-cols-2 gap-2">
                  {REASONS.map((r) => (
                    <button
                      key={r}
                      type="button"
                      onClick={() => setPersonal((p) => ({ ...p, reason: r }))}
                      className={cn(
                        'py-2.5 px-3 text-[12px] rounded-md border transition-all text-left',
                        personal.reason === r
                          ? 'border-gold bg-gold-glow text-gold'
                          : 'border-line text-muted hover:border-line-warm hover:text-text',
                      )}
                    >
                      {r}
                    </button>
                  ))}
                </div>
              </div>
            </div>
            <ModalFooter
              onBack={() => setStep('choice')}
              onNext={() => setStep('property')}
              nextDisabled={!canProceedPersonal}
              nextLabel="Next: Property Details"
            />
          </div>
        )}

        {step === 'property' && (
          <div className="p-8">
            <button onClick={onClose} aria-label="Close" className="absolute top-5 right-5 text-muted hover:text-text transition-colors">
              <X className="w-5 h-5" strokeWidth={1.6} />
            </button>
            <StepHeader icon={Home} step={2} total={3} title="Property Details" />
            <div className="space-y-4 mt-6">
              <Input label="Street address *" value={property.address} onChange={(e) => setProperty((p) => ({ ...p, address: e.target.value }))} placeholder="123 Maple St" />
              <div className="grid grid-cols-2 gap-3">
                <Input label="City *" value={property.city} onChange={(e) => setProperty((p) => ({ ...p, city: e.target.value }))} placeholder="Dallas" />
                <Input label="State" value={property.state} onChange={(e) => setProperty((p) => ({ ...p, state: e.target.value.toUpperCase() }))} placeholder="TX" maxLength={2} />
              </div>
              <div className="grid grid-cols-3 gap-3">
                <Input label="Bedrooms *" type="number" min={0} value={property.beds} onChange={(e) => setProperty((p) => ({ ...p, beds: e.target.value }))} placeholder="3" />
                <Input label="Bathrooms *" type="number" min={0} step={0.5} value={property.baths} onChange={(e) => setProperty((p) => ({ ...p, baths: e.target.value }))} placeholder="2" />
                <Input label="Year built" type="number" min={1800} max={2025} value={property.yearBuilt} onChange={(e) => setProperty((p) => ({ ...p, yearBuilt: e.target.value }))} placeholder="2005" />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <Input label="Sq ft" type="number" min={0} value={property.sqft} onChange={(e) => setProperty((p) => ({ ...p, sqft: e.target.value }))} placeholder="1800" />
                <div className="flex flex-col justify-end pb-0.5">
                  <label className="flex items-center gap-2.5 cursor-pointer py-3 px-4 border border-line rounded-md hover:border-line-warm hover:bg-[rgba(200,160,80,0.04)] transition-colors">
                    <div className={cn(
                      'w-5 h-5 rounded-sm flex items-center justify-center border transition-colors',
                      property.hasPool ? 'bg-gold border-gold' : 'border-line',
                    )}>
                      {property.hasPool && <CheckCircle className="w-3 h-3 text-bg" strokeWidth={2.4} />}
                    </div>
                    <span className="text-sm text-text">Has a pool</span>
                    <input
                      type="checkbox"
                      checked={property.hasPool}
                      onChange={(e) => setProperty((p) => ({ ...p, hasPool: e.target.checked }))}
                      className="sr-only"
                    />
                  </label>
                </div>
              </div>

              {/* Image upload */}
              <div>
                <label className="text-label block mb-2">Photos (up to 10)</label>
                <div
                  onClick={() => fileInputRef.current?.click()}
                  className="border-2 border-dashed border-line rounded-md p-5 text-center cursor-pointer hover:border-line-warm hover:bg-gold-glow/30 transition-all"
                >
                  <Upload className="w-6 h-6 text-gold mx-auto mb-2" strokeWidth={1.6} />
                  <p className="text-sm text-muted">Click to upload photos</p>
                  <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-dim mt-1">JPG · PNG · HEIC · Max 10 images</p>
                </div>
                <input ref={fileInputRef} type="file" multiple accept="image/*" onChange={handleImageChange} className="sr-only" />
                {previewUrls.length > 0 && (
                  <div className="grid grid-cols-4 gap-2 mt-3">
                    {previewUrls.map((url, idx) => (
                      <div key={idx} className="relative aspect-square rounded-md overflow-hidden group border border-line">
                        <img src={url} alt="" className="w-full h-full object-cover" />
                        <button
                          onClick={() => removeImage(idx)}
                          aria-label="Remove image"
                          className="absolute top-1 right-1 w-5 h-5 bg-black/65 text-white rounded-full flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity"
                        >
                          <X className="w-3 h-3" strokeWidth={1.6} />
                        </button>
                      </div>
                    ))}
                    {previewUrls.length < 10 && (
                      <button
                        onClick={() => fileInputRef.current?.click()}
                        className="aspect-square rounded-md border-2 border-dashed border-line flex items-center justify-center hover:border-line-warm transition-colors"
                      >
                        <ImageIcon className="w-5 h-5 text-gold" strokeWidth={1.6} />
                      </button>
                    )}
                  </div>
                )}
              </div>
            </div>
            <ModalFooter
              onBack={() => setStep('personal')}
              onNext={() => setStep('price')}
              nextDisabled={!canProceedProperty}
              nextLabel="Next: Set Your Price"
            />
          </div>
        )}

        {step === 'price' && (
          <div className="p-8">
            <button onClick={onClose} aria-label="Close" className="absolute top-5 right-5 text-muted hover:text-text transition-colors">
              <X className="w-5 h-5" strokeWidth={1.6} />
            </button>
            <StepHeader icon={Tag} step={3} total={3} title="Set Your Price" />
            <div className="space-y-5 mt-6">
              <div className="bg-gold-glow border border-line-warm rounded-md p-4 text-sm">
                <p className="text-gold font-medium mb-1">Pricing tip</p>
                <p className="text-muted leading-relaxed">
                  The average price per sqft in your area is typically $150–$350. Our AI can help estimate a competitive price based on comparable sales.
                </p>
              </div>
              <div>
                <label className="text-label block mb-2">Price per sq ft</label>
                <div className="relative">
                  <span className="absolute left-4 top-1/2 -translate-y-1/2 text-gold font-mono">$</span>
                  <input
                    type="number"
                    min={0}
                    value={price.pricePerSqft}
                    onChange={(e) => handlePricePerSqft(e.target.value)}
                    placeholder="250"
                    className="acufy-input !pl-8"
                  />
                </div>
                {property.sqft && (
                  <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-dim mt-1">Sq ft entered: {property.sqft}</p>
                )}
              </div>
              <div>
                <label className="text-label block mb-2">Total asking price</label>
                <div className="relative">
                  <span className="absolute left-4 top-1/2 -translate-y-1/2 text-gold font-mono">$</span>
                  <input
                    type="number"
                    min={0}
                    value={price.totalPrice}
                    onChange={(e) => setPrice((p) => ({ ...p, totalPrice: e.target.value }))}
                    placeholder="450000"
                    className="acufy-input !pl-8"
                  />
                </div>
                {price.totalPrice && (
                  <p className="text-[11px] font-mono uppercase tracking-[0.12em] text-gold mt-1">
                    Listed at {formatPrice(Number(price.totalPrice))}
                  </p>
                )}
              </div>
            </div>
            <div className="mt-8 flex gap-3">
              <Button variant="secondary" fullWidth onClick={() => setStep('property')}>Back</Button>
              <Button fullWidth onClick={handleSubmit} disabled={submitting || !price.totalPrice}
                leftIcon={submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : undefined}
                rightIcon={!submitting ? <ArrowRight className="w-4 h-4" strokeWidth={1.6} /> : undefined}>
                {submitting ? 'Submitting…' : 'Submit Listing'}
              </Button>
            </div>
            <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-center text-dim mt-3">
              Your listing will be reviewed before going live on Acufy Homes.
            </p>
          </div>
        )}

        {step === 'success' && (
          <div className="p-10 text-center">
            <div className="w-20 h-20 bg-[rgba(74,154,106,0.15)] border border-[rgba(74,154,106,0.35)] rounded-full flex items-center justify-center mx-auto mb-6">
              <CheckCircle className="w-10 h-10 text-green-light" strokeWidth={1.6} />
            </div>
            <h2 className="text-h3 font-display text-text mb-3">Listing Submitted!</h2>
            <p className="text-muted text-sm leading-relaxed max-w-xs mx-auto mb-2">
              <span className="font-medium text-text">{property.address}, {property.city}</span>
            </p>
            <p className="text-muted text-sm leading-relaxed max-w-xs mx-auto mb-8">
              Your listing is under review. We'll notify you once it's live on Acufy Homes — usually within 24 hours.
            </p>
            {price.totalPrice && (
              <div className="bg-gold-glow border border-line-warm rounded-md px-6 py-4 mb-8 inline-block">
                <p className="text-label !text-gold mb-1">Asking Price</p>
                <p className="text-h3 font-display text-gold">{formatPrice(Number(price.totalPrice))}</p>
              </div>
            )}
            <Button fullWidth onClick={onClose}>Close</Button>
          </div>
        )}

        {step === 'agent_form' && (
          <div className="p-8">
            <button onClick={onClose} aria-label="Close" className="absolute top-5 right-5 text-muted hover:text-text transition-colors">
              <X className="w-5 h-5" strokeWidth={1.6} />
            </button>
            <div className="flex items-center gap-3 mb-6">
              <div className="w-11 h-11 bg-[rgba(74,154,106,0.15)] border border-[rgba(74,154,106,0.35)] rounded-md flex items-center justify-center">
                <Users className="w-6 h-6 text-green-light" strokeWidth={1.6} />
              </div>
              <div>
                <h2 className="text-h3 font-display text-text">Post with an Agent</h2>
                <p className="text-[11px] font-mono uppercase tracking-[0.10em] text-dim">An agent will contact you within 24 hours</p>
              </div>
            </div>
            <div className="space-y-4">
              <Input label="Full Name *" value={agentForm.name} onChange={(e) => setAgentForm((f) => ({ ...f, name: e.target.value }))} placeholder="Jane Smith" />
              <div className="grid grid-cols-2 gap-3">
                <Input label="Email" type="email" value={agentForm.email} onChange={(e) => setAgentForm((f) => ({ ...f, email: e.target.value }))} placeholder="jane@email.com" />
                <Input label="Phone" type="tel" value={agentForm.phone} onChange={(e) => setAgentForm((f) => ({ ...f, phone: e.target.value }))} placeholder="(555) 000-0000" />
              </div>
              <Input
                label="Property Address *"
                value={agentForm.address}
                onChange={(e) => { const v = e.target.value; setAgentForm((f) => ({ ...f, address: v, city: parseAddress(v).city || f.city })) }}
                placeholder="123 Main St, Chicago, IL"
              />
              <div className="grid grid-cols-2 gap-3">
                <Input label="City" value={agentForm.city} onChange={(e) => setAgentForm((f) => ({ ...f, city: e.target.value }))} placeholder="Chicago" />
                <Input label="Asking Price" type="number" value={agentForm.totalPrice} onChange={(e) => setAgentForm((f) => ({ ...f, totalPrice: e.target.value }))} placeholder="500000" />
              </div>
              <Button
                fullWidth
                disabled={!agentForm.name.trim() || !agentForm.address.trim() || submitting}
                leftIcon={submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : undefined}
                onClick={async () => {
                  setSubmitting(true)
                  try {
                    await fetch('/api/v1/sell/agent-request', {
                      method: 'POST',
                      headers: { 'Content-Type': 'application/json' },
                      body: JSON.stringify({
                        name: agentForm.name,
                        email: agentForm.email || null,
                        phone: agentForm.phone || null,
                        address: agentForm.address,
                        city: agentForm.city || null,
                        total_price: agentForm.totalPrice ? Number(agentForm.totalPrice) : null,
                      }),
                    })
                  } catch { /* best-effort */ } finally {
                    setSubmitting(false)
                    setStep('agent_success')
                  }
                }}
              >
                Request Agent Assistance
              </Button>
            </div>
          </div>
        )}

        {step === 'agent_success' && (
          <div className="p-10 text-center">
            <div className="w-20 h-20 bg-[rgba(74,154,106,0.15)] border border-[rgba(74,154,106,0.35)] rounded-full flex items-center justify-center mx-auto mb-6">
              <CheckCircle className="w-10 h-10 text-green-light" strokeWidth={1.6} />
            </div>
            <h2 className="text-h3 font-display text-text mb-3">Request Sent!</h2>
            <p className="text-muted text-sm leading-relaxed max-w-xs mx-auto mb-8">
              A local agent will review your property and reach out within 24 hours to discuss next steps.
            </p>
            <div className="bg-[rgba(74,154,106,0.10)] border border-[rgba(74,154,106,0.35)] rounded-md px-6 py-4 mb-8">
              <p className="text-[11px] font-mono uppercase tracking-[0.10em] text-green-light mb-1">{agentForm.address}</p>
              {agentForm.totalPrice && (
                <p className="text-h3 font-display text-green-light">{formatPrice(Number(agentForm.totalPrice))}</p>
              )}
            </div>
            <Button fullWidth onClick={onClose}>Done</Button>
          </div>
        )}
      </div>
    </div>
  )
}

function StepHeader({ icon: Icon, step, total, title }: { icon: React.ElementType; step: number; total: number; title: string }) {
  return (
    <div>
      <div className="flex items-center gap-2 mb-4">
        {Array.from({ length: total }).map((_, i) => (
          <div key={i} className={cn('h-1 flex-1 rounded-full transition-colors', i < step ? 'bg-gold' : 'bg-line')} />
        ))}
      </div>
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 bg-gold-glow border border-line-warm rounded-md flex items-center justify-center">
          <Icon className="w-5 h-5 text-gold" strokeWidth={1.6} />
        </div>
        <div>
          <p className="text-[10px] font-mono uppercase tracking-[0.14em] text-dim">Step {step} of {total}</p>
          <h2 className="text-h3 font-display text-text">{title}</h2>
        </div>
      </div>
    </div>
  )
}

function ModalFooter({ onBack, onNext, nextDisabled, nextLabel }: {
  onBack: () => void; onNext: () => void; nextDisabled: boolean; nextLabel: string
}) {
  return (
    <div className="mt-8 flex gap-3">
      <Button variant="secondary" fullWidth onClick={onBack}>Back</Button>
      <Button fullWidth onClick={onNext} disabled={nextDisabled} rightIcon={<ArrowRight className="w-4 h-4" strokeWidth={1.6} />}>
        {nextLabel}
      </Button>
    </div>
  )
}

function SellPage() {
  const [address, setAddress]     = useState('')
  const [beds, setBeds]           = useState('')
  const [baths, setBaths]         = useState('')
  const [sqft, setSqft]           = useState('')
  const [loading, setLoading]     = useState(false)
  const [estimate, setEstimate]   = useState<{ low: number; mid: number; high: number; comps?: number; pricePerSqft?: number } | null>(null)
  const [error, setError]         = useState('')
  const [showModal, setShowModal] = useState(false)

  const handleEstimate = async () => {
    if (!address.trim()) return
    setLoading(true)
    setError('')
    setEstimate(null)
    try {
      const { city, state } = parseAddress(address)
      const params = new URLSearchParams({ address, city, state })
      if (beds)  params.set('beds',  beds)
      if (baths) params.set('baths', baths)
      if (sqft)  params.set('sqft',  sqft)
      const res  = await fetch(`/api/v1/valuation/custom?${params.toString()}`)
      const json = await res.json()
      const d = json.data
      if (d?.estimate && d.estimate > 0) {
        setEstimate({ low: d.low, mid: d.estimate, high: d.high, comps: d.comps_used, pricePerSqft: d.price_per_sqft })
      } else {
        setError('Not enough comparable data for this address. Try broadening your search or a major city.')
      }
    } catch {
      setError('Unable to fetch estimate right now. Please try again.')
    }
    setLoading(false)
  }

  return (
    <div className="min-h-screen bg-bg text-text">

      {/* Hero */}
      <section className="relative bg-bg-2 border-b border-line py-20 px-4 overflow-hidden">
        <div className="absolute inset-0 gold-radial-glow opacity-40 pointer-events-none" />
        <div className="relative max-w-3xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 bg-gold-glow border border-line-warm text-gold text-[11px] font-mono uppercase tracking-[0.14em] px-4 py-1.5 rounded-full mb-6">
            <Star className="w-3 h-3 fill-current" strokeWidth={1.5} />
            Trusted by 10,000+ sellers
          </div>
          <h1 className="font-display text-text mb-5 leading-[1.05]" style={{ fontSize: 'clamp(40px, 6vw, 64px)' }}>
            Sell Smarter.<br />
            <span className="gold-gradient italic">Get More for Your Home.</span>
          </h1>
          <p className="text-muted text-lg mb-8 max-w-xl mx-auto">
            AI-powered valuations, top local agents, and a seamless process from listing to close.
          </p>

          {/* Estimate card */}
          <div className="acufy-card max-w-xl mx-auto overflow-hidden text-left">
            <div className="flex items-center gap-3 px-4 pt-4 pb-3 border-b border-line">
              <Home className="w-4 h-4 text-gold shrink-0" strokeWidth={1.6} />
              <input
                type="text"
                value={address}
                onChange={(e) => setAddress(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && void handleEstimate()}
                placeholder="Enter your home address, City, State…"
                className="flex-1 text-text placeholder:text-dim bg-transparent outline-none text-sm"
              />
            </div>
            <div className="grid grid-cols-3 divide-x divide-line border-b border-line">
              <div className="flex flex-col items-center px-3 py-2.5">
                <label className="text-[10px] font-mono uppercase tracking-[0.12em] text-dim mb-1">Beds</label>
                <input type="number" min={0} max={20} value={beds} onChange={(e) => setBeds(e.target.value)} placeholder="e.g. 3"
                  className="w-full text-center text-sm text-text placeholder:text-dim bg-transparent outline-none" />
              </div>
              <div className="flex flex-col items-center px-3 py-2.5">
                <label className="text-[10px] font-mono uppercase tracking-[0.12em] text-dim mb-1">Baths</label>
                <input type="number" min={0} max={20} step={0.5} value={baths} onChange={(e) => setBaths(e.target.value)} placeholder="e.g. 2"
                  className="w-full text-center text-sm text-text placeholder:text-dim bg-transparent outline-none" />
              </div>
              <div className="flex flex-col items-center px-3 py-2.5">
                <label className="text-[10px] font-mono uppercase tracking-[0.12em] text-dim mb-1">Sq Ft</label>
                <input type="number" min={0} value={sqft} onChange={(e) => setSqft(e.target.value)} placeholder="e.g. 1800"
                  className="w-full text-center text-sm text-text placeholder:text-dim bg-transparent outline-none" />
              </div>
            </div>
            <div className="px-3 py-3">
              <Button
                fullWidth
                onClick={() => void handleEstimate()}
                disabled={loading || !address.trim()}
                leftIcon={loading ? <div className="w-4 h-4 border-2 border-bg/40 border-t-bg rounded-full animate-spin" /> : undefined}
                rightIcon={!loading ? <ArrowRight className="w-4 h-4" strokeWidth={1.6} /> : undefined}
              >
                {loading ? 'Estimating…' : 'Get Estimate'}
              </Button>
            </div>
          </div>
          {error && <p className="text-red-light text-sm mt-3">{error}</p>}
        </div>
      </section>

      {/* Estimate result */}
      {estimate && (
        <section className="max-w-3xl mx-auto px-4 -mt-8">
          <div className="acufy-card p-6">
            <p className="text-label mb-1">AI Estimate for</p>
            <p className="text-sm text-text mb-4 font-medium">{address}</p>
            <div className="flex flex-wrap gap-2 mb-5">
              {estimate.comps !== undefined && (
                <span className="text-[11px] font-mono uppercase tracking-[0.10em] text-dim bg-bg-2 border border-line px-2.5 py-1 rounded-full">Based on {estimate.comps} comparable sales</span>
              )}
              {estimate.pricePerSqft && (
                <span className="text-[11px] font-mono uppercase tracking-[0.10em] text-dim bg-bg-2 border border-line px-2.5 py-1 rounded-full">${estimate.pricePerSqft.toLocaleString()}/sqft avg</span>
              )}
            </div>
            <div className="grid grid-cols-3 gap-3 mb-6">
              {[
                { label: 'Low',  value: estimate.low,  tone: 'border-[rgba(200,100,40,0.30)] text-orange-light' },
                { label: 'Mid',  value: estimate.mid,  tone: 'border-line-warm text-gold' },
                { label: 'High', value: estimate.high, tone: 'border-[rgba(74,154,106,0.30)] text-green-light' },
              ].map(({ label, value, tone }) => (
                <div key={label} className={cn('rounded-md p-4 text-center bg-bg-2 border', tone.split(' ')[0])}>
                  <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-dim mb-1">{label}</p>
                  <p className={cn('font-display text-xl', tone.split(' ').slice(1).join(' '))}>{formatPrice(value)}</p>
                </div>
              ))}
            </div>
            <div className="flex gap-3">
              <Button fullWidth onClick={() => setShowModal(true)}>Start Selling Now</Button>
              <Button variant="secondary" fullWidth onClick={() => setEstimate(null)}>Try Another Address</Button>
            </div>
            <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-dim text-center mt-4">
              Estimate based on comparable sales. For accuracy, get a free agent CMA.
            </p>
          </div>
        </section>
      )}

      {/* Stats */}
      <section className="max-w-4xl mx-auto px-4 py-16">
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {STATS.map(({ value, label }) => (
            <div key={label} className="acufy-card p-5 text-center">
              <p className="font-display text-gold text-2xl mb-1">{value}</p>
              <p className="text-[11px] font-mono uppercase tracking-[0.10em] text-muted">{label}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How it works */}
      <section className="max-w-5xl mx-auto px-4 pb-20">
        <div className="text-center mb-12">
          <p className="text-label mb-2">Process</p>
          <h2 className="text-h2 font-display text-text">How Selling Works</h2>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {STEPS.map(({ icon: Icon, title, desc }, i) => (
            <div key={title} className="acufy-card p-6 relative">
              <div className="absolute -top-3 -left-3 w-7 h-7 bg-gold rounded-full flex items-center justify-center text-bg text-[11px] font-mono font-bold">
                {i + 1}
              </div>
              <div className="w-12 h-12 bg-gold-glow border border-line-warm rounded-md flex items-center justify-center mb-4">
                <Icon className="w-5 h-5 text-gold" strokeWidth={1.6} />
              </div>
              <h3 className="font-display text-text text-lg mb-2">{title}</h3>
              <p className="text-sm text-muted leading-relaxed">{desc}</p>
            </div>
          ))}
        </div>

        <div className="mt-12 text-center">
          <Button
            size="lg"
            onClick={() => setShowModal(true)}
            leftIcon={<DollarSign className="w-5 h-5" strokeWidth={1.6} />}
          >
            Start Selling Now
          </Button>
        </div>
      </section>

      {showModal && <SellModal onClose={() => setShowModal(false)} />}
    </div>
  )
}
