import { createFileRoute } from '@tanstack/react-router'
import { useState } from 'react'
import {
  Star, MapPin, Phone, Mail, Award, TrendingUp, Users,
  Shield, Search, Lock, ChevronRight, BadgeCheck,
  Briefcase, Building2, Trophy,
} from 'lucide-react'
import { Button } from '../components/ui/Button'
import { FilterSidebar, type FilterSection } from '../components/layout/FilterSidebar'
import { cn } from '../lib/cn'
import { useAuthStore } from '../store/authStore'
import { useAuthModal } from '../store/authModalStore'

export const Route = createFileRoute('/agents')({
  component: AgentsPage,
})

interface Agent {
  id: number
  name: string
  title: string
  rating: number
  reviews: number
  sales: number
  specialties: string[]
  markets: string[]
  yearsExp: number
  phone: string
  email: string
  initials: string
}

const AGENTS: Agent[] = [
  { id: 1, name: 'Sarah Mitchell',    title: 'Senior Real Estate Advisor',         rating: 4.9, reviews: 187, sales: 312, specialties: ["Buyer's Agent", 'Luxury'],          markets: ['Chicago', 'Dallas'], yearsExp: 14, phone: '(312) 555-0142', email: 'sarah.mitchell@realty.com',    initials: 'SM' },
  { id: 2, name: 'James Ortega',      title: 'Investment Property Specialist',      rating: 4.8, reviews: 134, sales: 278, specialties: ['Investment', "Buyer's Agent"],       markets: ['Dallas', 'Austin'],  yearsExp: 11, phone: '(214) 555-0389', email: 'james.ortega@realty.com',      initials: 'JO' },
  { id: 3, name: 'Priya Nair',        title: 'Luxury Homes Expert',                 rating: 5.0, reviews: 92,  sales: 156, specialties: ['Luxury', 'New Construction'],       markets: ['Chicago'],           yearsExp: 9,  phone: '(312) 555-0274', email: 'priya.nair@realty.com',        initials: 'PN' },
  { id: 4, name: 'Derek Washington',  title: 'First-Time Buyer Specialist',         rating: 4.9, reviews: 201, sales: 445, specialties: ["Buyer's Agent", 'Investment'],      markets: ['Austin', 'Dallas'],  yearsExp: 17, phone: '(512) 555-0167', email: 'derek.washington@realty.com',  initials: 'DW' },
  { id: 5, name: 'Mei-Ling Chen',     title: 'New Construction Advisor',            rating: 4.7, reviews: 78,  sales: 203, specialties: ['New Construction', "Buyer's Agent"],markets: ['Austin'],            yearsExp: 8,  phone: '(512) 555-0491', email: 'mei.chen@realty.com',          initials: 'MC' },
  { id: 6, name: 'Robert Finley',     title: 'Commercial & Residential Expert',     rating: 4.8, reviews: 115, sales: 389, specialties: ['Investment', 'Luxury'],             markets: ['Chicago', 'Dallas'], yearsExp: 20, phone: '(312) 555-0328', email: 'robert.finley@realty.com',     initials: 'RF' },
  { id: 7, name: 'Amara Johnson',     title: 'Neighborhood Relocation Guide',       rating: 4.9, reviews: 163, sales: 271, specialties: ["Buyer's Agent", 'New Construction'],markets: ['Dallas'],            yearsExp: 12, phone: '(214) 555-0055', email: 'amara.johnson@realty.com',     initials: 'AJ' },
  { id: 8, name: 'Carlos Reyes',      title: 'Luxury Portfolio Manager',            rating: 5.0, reviews: 57,  sales: 98,  specialties: ['Luxury', 'Investment'],             markets: ['Austin', 'Chicago'], yearsExp: 6,  phone: '(512) 555-0782', email: 'carlos.reyes@realty.com',      initials: 'CR' },
  { id: 9, name: 'Linda Kowalski',    title: 'Senior Buyer Representative',         rating: 4.8, reviews: 144, sales: 330, specialties: ["Buyer's Agent", 'Luxury'],          markets: ['Chicago'],           yearsExp: 15, phone: '(312) 555-0619', email: 'linda.kowalski@realty.com',    initials: 'LK' },
]

const SPECIALTIES = ["Buyer's Agent", 'Luxury', 'Investment', 'New Construction']
const MARKETS     = ['Chicago', 'Dallas', 'Austin']
const EXP_BUCKETS = ['Any', '5+ yrs', '10+ yrs', '15+ yrs']

function StarRow({ rating }: { rating: number }) {
  return (
    <div className="flex items-center gap-0.5">
      {[1, 2, 3, 4, 5].map((s) => (
        <Star
          key={s}
          className={cn('w-3 h-3', s <= Math.floor(rating) ? 'text-gold fill-gold' : 'text-line fill-line')}
          strokeWidth={1.5}
        />
      ))}
    </div>
  )
}

function SpecialtyPill({ label }: { label: string }) {
  return (
    <span className="inline-flex items-center gap-1 text-[10px] font-mono uppercase tracking-[0.10em] px-2 py-0.5 rounded-full bg-gold-glow border border-line-warm text-gold">
      <Award className="w-2.5 h-2.5" strokeWidth={1.6} />
      {label}
    </span>
  )
}

function AgentRow({ agent, locked }: { agent: Agent; locked: boolean }) {
  return (
    <div className={cn('flex items-center gap-5 p-5 acufy-card group', locked && 'blur-sm pointer-events-none select-none')}>
      <div className="w-12 h-12 rounded-full bg-gold-glow border border-line-warm flex items-center justify-center text-gold text-base font-mono font-semibold flex-shrink-0">
        {agent.initials}
      </div>
      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-1.5 mb-0.5">
          <span className="text-sm font-medium text-text truncate">{agent.name}</span>
          {agent.rating === 5.0 && <BadgeCheck className="w-3.5 h-3.5 text-gold flex-shrink-0" strokeWidth={1.6} />}
        </div>
        <p className="text-[12px] text-muted mb-1.5 truncate">{agent.title}</p>
        <div className="flex items-center gap-1 flex-wrap">
          {agent.markets.map((m) => (
            <span key={m} className="inline-flex items-center gap-1 text-[10px] font-mono uppercase tracking-[0.10em] text-gold bg-gold-glow border border-line-warm px-2 py-0.5 rounded-full">
              <MapPin className="w-2.5 h-2.5" strokeWidth={1.6} />{m}
            </span>
          ))}
        </div>
      </div>
      <div className="hidden md:flex items-center gap-1 flex-wrap max-w-[200px]">
        {agent.specialties.map((s) => <SpecialtyPill key={s} label={s} />)}
      </div>
      <div className="hidden lg:grid grid-cols-3 gap-4 text-center flex-shrink-0">
        <div>
          <div className="flex items-center justify-center gap-1 mb-0.5">
            <StarRow rating={agent.rating} />
            <span className="text-[12px] font-mono text-text ml-0.5">{agent.rating.toFixed(1)}</span>
          </div>
          <p className="text-[10px] font-mono uppercase tracking-[0.10em] text-dim">{agent.reviews} reviews</p>
        </div>
        <div>
          <div className="flex items-center justify-center gap-1 mb-0.5">
            <Users className="w-3 h-3 text-gold" strokeWidth={1.6} />
            <span className="text-[12px] font-mono text-text">{agent.sales}</span>
          </div>
          <p className="text-[10px] font-mono uppercase tracking-[0.10em] text-dim">Homes Sold</p>
        </div>
        <div>
          <div className="flex items-center justify-center gap-1 mb-0.5">
            <TrendingUp className="w-3 h-3 text-gold" strokeWidth={1.6} />
            <span className="text-[12px] font-mono text-text">{agent.yearsExp}</span>
          </div>
          <p className="text-[10px] font-mono uppercase tracking-[0.10em] text-dim">Yrs Exp</p>
        </div>
      </div>
      <div className="flex items-center gap-2 flex-shrink-0 ml-auto">
        <a href={`mailto:${agent.email}`} aria-label="Email" onClick={(e) => e.stopPropagation()}
          className="p-2 rounded-md border border-line text-muted hover:text-gold hover:border-line-warm transition-colors">
          <Mail className="w-4 h-4" strokeWidth={1.6} />
        </a>
        <a href={`tel:${agent.phone.replace(/\D/g, '')}`} onClick={(e) => e.stopPropagation()}
          className="flex items-center gap-1.5 px-3 py-2 bg-gold hover:bg-gold-light text-bg text-[11px] font-mono uppercase tracking-[0.10em] rounded-full transition-colors">
          <Phone className="w-3.5 h-3.5" strokeWidth={1.6} />
          Contact
        </a>
        <ChevronRight className="w-4 h-4 text-line group-hover:text-muted transition-colors hidden lg:block" strokeWidth={1.6} />
      </div>
    </div>
  )
}

function AgentsPage() {
  const { user }     = useAuthStore()
  const { openModal } = useAuthModal()
  const [search,    setSearch]    = useState('')
  const [specialty, setSpecialty] = useState<string | null>(null)
  const [market,    setMarket]    = useState<string | null>(null)
  const [expBucket, setExpBucket] = useState<string>('Any')
  const [verifiedOnly, setVerifiedOnly] = useState(false)

  const expMin = expBucket === '5+ yrs' ? 5 : expBucket === '10+ yrs' ? 10 : expBucket === '15+ yrs' ? 15 : 0

  const filtered = AGENTS.filter((a) => {
    const q = search.trim().toLowerCase()
    const matchesSearch     = !q || a.name.toLowerCase().includes(q) || a.markets.some((m) => m.toLowerCase().includes(q))
    const matchesSpecialty  = !specialty || a.specialties.includes(specialty)
    const matchesMarket     = !market || a.markets.includes(market)
    const matchesExp        = a.yearsExp >= expMin
    const matchesVerified   = !verifiedOnly || a.rating === 5.0
    return matchesSearch && matchesSpecialty && matchesMarket && matchesExp && matchesVerified
  })

  const visibleLimit = user ? filtered.length : 4
  const visible      = filtered.slice(0, visibleLimit)
  const hiddenCount  = filtered.length - visibleLimit

  const activeCount = [specialty, market, expBucket !== 'Any', verifiedOnly].filter(Boolean).length

  const handleClearAll = () => {
    setSpecialty(null)
    setMarket(null)
    setExpBucket('Any')
    setVerifiedOnly(false)
  }

  const filterSections: FilterSection[] = [
    {
      id: 'specialty', label: 'Specialty', icon: Briefcase,
      content: (
        <div className="space-y-2">
          {SPECIALTIES.map((s) => {
            const isActive = specialty === s
            return (
              <button
                key={s}
                onClick={() => setSpecialty(isActive ? null : s)}
                className={cn(
                  'w-full text-left px-3 py-2 rounded-md text-sm border transition-colors',
                  isActive ? 'bg-gold-glow border-line-warm text-gold' : 'bg-transparent border-line text-muted hover:border-line-warm hover:text-text',
                )}
              >
                {s}
              </button>
            )
          })}
        </div>
      ),
    },
    {
      id: 'market', label: 'Market', icon: Building2,
      content: (
        <div className="space-y-2">
          {MARKETS.map((m) => {
            const isActive = market === m
            return (
              <button
                key={m}
                onClick={() => setMarket(isActive ? null : m)}
                className={cn(
                  'w-full text-left px-3 py-2 rounded-md text-sm border transition-colors',
                  isActive ? 'bg-gold-glow border-line-warm text-gold' : 'bg-transparent border-line text-muted hover:border-line-warm hover:text-text',
                )}
              >
                {m}
              </button>
            )
          })}
        </div>
      ),
    },
    {
      id: 'experience', label: 'Experience', icon: TrendingUp,
      content: (
        <div className="grid grid-cols-2 gap-2">
          {EXP_BUCKETS.map((e) => {
            const isActive = expBucket === e
            return (
              <button
                key={e}
                onClick={() => setExpBucket(e)}
                className={cn(
                  'py-2 rounded-md text-[12px] font-mono uppercase tracking-[0.10em] border transition-colors',
                  isActive ? 'bg-gold text-bg border-gold' : 'bg-transparent border-line text-muted hover:border-line-warm hover:text-text',
                )}
              >
                {e}
              </button>
            )
          })}
        </div>
      ),
    },
    {
      id: 'verified', label: 'Verified Top-Rated', icon: Trophy,
      content: (
        <button
          onClick={() => setVerifiedOnly((v) => !v)}
          className={cn(
            'w-full text-left px-3 py-2 rounded-md text-sm border transition-colors flex items-center justify-between',
            verifiedOnly ? 'bg-gold-glow border-line-warm text-gold' : 'bg-transparent border-line text-muted hover:border-line-warm hover:text-text',
          )}
        >
          5.0★ rated only
          <div className={cn(
            'w-9 h-5 rounded-full transition-colors relative',
            verifiedOnly ? 'bg-gold' : 'bg-line',
          )}>
            <span className={cn(
              'absolute top-0.5 w-4 h-4 rounded-full bg-bg shadow transition-all',
              verifiedOnly ? 'left-[18px]' : 'left-0.5',
            )} />
          </div>
        </button>
      ),
    },
  ]

  return (
    <div className="bg-bg text-text flex" style={{ minHeight: 'calc(100vh - 6rem)' }}>
      {/* Sticky sidebar — pins to viewport height below the navbar */}
      <div className="sticky top-24 h-[calc(100vh-6rem)] flex shrink-0">
        <FilterSidebar
          sections={filterSections}
          activeCount={activeCount}
          onClearAll={handleClearAll}
          header={
            <div>
              <p className="text-[10px] font-mono uppercase tracking-[0.14em] text-dim mb-1">Filter directory</p>
              <p className="text-sm text-muted">{filtered.length} agents match</p>
            </div>
          }
        />
      </div>

      <div className="flex-1 min-w-0 flex flex-col">
        {/* Hero */}
        <div className="relative bg-bg-2 border-b border-line overflow-hidden">
          <div className="absolute inset-0 gold-radial-glow opacity-40 pointer-events-none" />
          <div className="relative max-w-[1200px] mx-auto px-4 sm:px-6 lg:px-10 py-14">
            <p className="text-label mb-3">Agent Directory</p>
            <h1 className="text-h1 font-display text-text mb-3">Find Your Real Estate Expert</h1>
            <p className="text-muted text-base max-w-xl">
              Work with top-rated local agents who know your market. Verified reviews, real transaction history.
            </p>
          </div>
        </div>

        {/* Stats bar */}
        <div className="bg-card border-b border-line">
          <div className="max-w-[1200px] mx-auto px-4 sm:px-6 lg:px-10 py-4 overflow-x-auto">
            <div className="flex items-center gap-8 text-sm whitespace-nowrap">
              {[
                { icon: Users,     label: '500+ Agents',       sub: 'Nationwide network' },
                { icon: Star,      label: '4.9 Avg Rating',    sub: 'Verified reviews' },
                { icon: TrendingUp,label: '10,000+ Homes Sold',sub: 'Proven track record' },
                { icon: Shield,    label: '100% Verified',     sub: 'Background checked' },
              ].map(({ icon: Icon, label, sub }) => (
                <div key={label} className="flex items-center gap-2">
                  <Icon className="w-4 h-4 text-gold flex-shrink-0" strokeWidth={1.6} />
                  <div>
                    <span className="font-medium text-text">{label}</span>
                    <span className="text-dim text-[11px] ml-2 font-mono uppercase tracking-[0.10em]">{sub}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Search + summary toolbar */}
        <div className="sticky top-24 z-30 bg-card border-b border-line">
          <div className="max-w-[1200px] mx-auto px-4 sm:px-6 lg:px-10 py-3 flex flex-col sm:flex-row gap-3 items-start sm:items-center">
            <div className="relative w-full sm:w-72 flex-shrink-0">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted pointer-events-none" strokeWidth={1.6} />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Name or market…"
                className="acufy-input !pl-9 !py-2 !text-sm"
              />
            </div>
            <p className="text-[11px] font-mono uppercase tracking-[0.12em] text-muted ml-auto">
              <span className="text-text">{filtered.length}</span> agent{filtered.length !== 1 ? 's' : ''}
              {market && <> in <span className="text-text">{market}</span></>}
              {specialty && <> · <span className="text-gold">{specialty}</span></>}
            </p>
          </div>
        </div>

        {/* Agent list */}
        <div className="max-w-[1200px] mx-auto px-4 sm:px-6 lg:px-10 py-8 w-full">
          {filtered.length === 0 ? (
            <div className="flex flex-col items-center py-24 text-center">
              <div className="w-14 h-14 bg-gold-glow border border-line-warm rounded-full flex items-center justify-center mb-4">
                <Search className="w-6 h-6 text-gold" strokeWidth={1.6} />
              </div>
              <h3 className="text-h3 font-display text-text mb-1">No agents match</h3>
              <p className="text-sm text-muted">Try adjusting your filters or search term.</p>
            </div>
          ) : (
            <div className="relative">
              <div className="space-y-3">
                {visible.map((agent, i) => (
                  <AgentRow key={agent.id} agent={agent} locked={!user && i >= 4} />
                ))}
              </div>

              {!user && hiddenCount > 0 && (
                <div className="absolute bottom-0 left-0 right-0 h-64 bg-gradient-to-t from-bg via-bg/80 to-transparent flex flex-col items-center justify-end pb-8 gap-3">
                  <div className="w-10 h-10 bg-gold-glow border border-line-warm rounded-full flex items-center justify-center">
                    <Lock className="w-5 h-5 text-gold" strokeWidth={1.6} />
                  </div>
                  <p className="font-medium text-text text-sm">
                    Sign in to view {hiddenCount} more agent{hiddenCount !== 1 ? 's' : ''}
                  </p>
                  <Button onClick={() => openModal()}>Sign In Free</Button>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
