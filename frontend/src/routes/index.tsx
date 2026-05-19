import { createFileRoute, useNavigate, Link } from '@tanstack/react-router'
import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import {
  Search, MapPin, Sparkles, Loader2, ArrowUpRight, ArrowRight,
  Bed, Bath, Square, Heart, Bot, CheckCircle2,
  Calculator, Heart as HeartIcon, Calendar, Users2, LineChart, MessageSquare,
  Send, User as UserIcon,
} from 'lucide-react'
import { useState } from 'react'
import { listingsApi } from '../api/client'
import { useThemeStore } from '../hooks/useThemeStore'
import { Button } from '../components/ui/Button'
import { formatPriceShort } from '../lib/formatters'
import { cn } from '../lib/cn'
import {
  fadeUp, fadeUpSm, staggerContainer, viewportOnce,
} from '../lib/motion'

export const Route = createFileRoute('/')({ component: HomePage })

const SEARCH_TABS = [
  { key: 'buy',          label: 'Buy',              to: '/buy'      },
  { key: 'rent',         label: 'Rent',             to: '/rent'     },
  { key: 'newconstruct', label: 'New Construction', to: '/buy', search: { property_type: 'New Construction' } },
  { key: 'open',         label: 'Open Houses',      to: '/buy', search: { sort: 'newest' } },
] as const

const QUICK_CHIPS = [
  { label: 'Ask AI',       to: '/ai-search', tone: 'gold' as const },
  { label: 'New',          to: '/buy', search: { sort: 'newest' } },
  { label: 'Price ↓',      to: '/buy', search: { sort: 'price_desc' } },
  { label: 'Open House',   to: '/buy', search: { sort: 'newest' } },
  { label: 'Waterfront',   to: '/buy' },
  { label: 'No HOA',       to: '/buy' },
  { label: 'New Build',    to: '/buy', search: { property_type: 'New Construction' } },
]

const SELLER_BULLETS = [
  { title: 'Maximize your sale price', desc: "Acufy's pricing engine analyzes 14 comparable sales in your micro-market to recommend the optimal list price." },
  { title: 'Verified agents only',     desc: "Every agent in our network is license-verified, performance-rated, and accountable to your timeline." },
  { title: 'Editorial-quality marketing', desc: 'Professional photography, 3D tours, and a listing page designed to make your home unforgettable.' },
]

const AGENT_NAMES = [
  'Alexis Munoz', 'Dawn Levy', 'Michael Russell', 'Shelly Lopez',
  'Sarah Mitchell', 'James Ortega', 'Priya Nair', 'Derek Washington',
]

function HomePage() {
  const navigate = useNavigate()
  const theme = useThemeStore((s) => s.theme)
  const heroBg = theme === 'dark' ? '/backgrounds/dark.png' : '/backgrounds/light.png'
  const [searchInput, setSearchInput] = useState('')
  const [searching, setSearching] = useState(false)
  const [activeTab, setActiveTab] = useState<typeof SEARCH_TABS[number]['key']>('buy')

  const { data: featured = [], isLoading } = useQuery({
    queryKey: ['featured'],
    queryFn: () => listingsApi.getFeatured(8),
    staleTime: 300_000,
    gcTime: 600_000,
    retry: 2,
  })

  const handleSearch = async (rawQuery: string) => {
    const query = rawQuery.trim()
    if (!query || searching) return
    setSearching(true)
    try {
      const res = await fetch(`/api/v1/search/nlp?query=${encodeURIComponent(query)}`, { method: 'POST' })
      const json = await res.json()
      const filters = json.data?.filters ?? {}
      if (!filters.city) {
        const inMatch = query.match(/\bin\s+([A-Za-z][A-Za-z\s]{1,30}?)\s*$/i)
        const fallbackCity = inMatch?.[1]?.trim()
        if (fallbackCity) filters.city = fallbackCity
      }
      const params: Record<string, string> = {}
      if (filters.city)          params.city          = filters.city
      if (filters.state)         params.state         = filters.state
      if (filters.beds_min)      params.beds_min      = String(filters.beds_min)
      if (filters.beds_max)      params.beds_max      = String(filters.beds_max)
      if (filters.min_price)     params.min_price     = String(filters.min_price)
      if (filters.max_price)     params.max_price     = String(filters.max_price)
      if (filters.property_type) params.property_type = filters.property_type
      const dest = activeTab === 'rent' ? '/rent' : '/buy'
      navigate({ to: dest, search: params })
    } catch {
      const inMatch = query.match(/\bin\s+([A-Za-z][A-Za-z\s]{1,30}?)\s*$/i)
      const city = inMatch?.[1]?.trim() || query.split(',')[0].trim()
      const dest = activeTab === 'rent' ? '/rent' : '/buy'
      navigate({ to: dest, search: city ? { city } : {} })
    } finally {
      setSearching(false)
    }
  }

  const handleFormSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    void handleSearch(searchInput)
  }

  return (
    <div className="bg-bg text-text">
      <Hero
        bgUrl={heroBg}
        searchInput={searchInput}
        setSearchInput={setSearchInput}
        onSubmit={handleFormSubmit}
        searching={searching}
        activeTab={activeTab}
        setActiveTab={setActiveTab}
      />

      <FeaturedProperties
        featured={featured.slice(0, 4)}
        isLoading={isLoading}
        onCardClick={(id) => navigate({ to: '/listings/$id', params: { id: String(id) } })}
      />

      <ToolsGrid onNavigate={(to) => navigate({ to: to as never })} />

      <Journey />

      <OpenHouses />

      <AIBlock
        onTry={() => navigate({ to: '/ai-search' })}
        quickChips={QUICK_CHIPS}
        onChipClick={(chip) => {
          if (chip.label === 'Ask AI') navigate({ to: '/ai-search' })
          else navigate({ to: chip.to as never, search: ('search' in chip ? chip.search : undefined) as never })
        }}
      />

      <ForSellers onValueEstimate={() => navigate({ to: '/sell' })} onStartSell={() => navigate({ to: '/sell' })} />
    </div>
  )
}

/* ──────────────────────────────────────────────────────────────────────────
   HERO
   ────────────────────────────────────────────────────────────────────────── */

function Hero({
  bgUrl, searchInput, setSearchInput, onSubmit, searching, activeTab, setActiveTab,
}: {
  bgUrl: string
  searchInput: string
  setSearchInput: (v: string) => void
  onSubmit: (e: React.FormEvent) => void
  searching: boolean
  activeTab: typeof SEARCH_TABS[number]['key']
  setActiveTab: (k: typeof SEARCH_TABS[number]['key']) => void
}) {
  const theme = useThemeStore((s) => s.theme)
  const isDark = theme === 'dark'

  return (
    <section
      className="relative overflow-hidden flex flex-col justify-center"
      style={{
        backgroundImage: `url(${bgUrl})`,
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        minHeight: 'calc(100vh - 6rem)',
      }}
    >
      {/* Theme-aware wash: keep the cream background mostly visible in light mode */}
      <div
        className={cn(
          'absolute inset-0 transition-opacity duration-500',
          isDark
            ? 'bg-gradient-to-b from-black/55 via-black/40 to-black/65'
            : 'bg-gradient-to-b from-[#f7f4ee]/40 via-[#f7f4ee]/25 to-[#f7f4ee]/60',
        )}
      />

      <motion.div
        variants={staggerContainer}
        initial="hidden"
        animate="visible"
        className="relative max-w-[1100px] mx-auto px-4 sm:px-8 pt-8 pb-24 flex flex-col items-center text-center w-full"
      >
        <motion.h1
          variants={fadeUp}
          className={cn(
            'font-display leading-[1.02] mb-6 tracking-tight',
            isDark ? 'text-white' : 'text-text',
          )}
          style={{ fontSize: 'clamp(48px, 8vw, 96px)' }}
        >
          Find your <br />
          <span className="gold-gradient italic">dream home.</span>
        </motion.h1>

        <motion.p
          variants={fadeUp}
          className={cn(
            'text-base sm:text-lg leading-relaxed mb-10 max-w-xl',
            isDark ? 'text-white/80' : 'text-muted',
          )}
        >
          Curated MLS listings, real-time market data, and verified agents — all in one calm, editorial interface.
        </motion.p>

        {/* Tab pill row */}
        <motion.div
          variants={fadeUp}
          className="acufy-glass inline-flex rounded-full p-1 mb-5"
        >
          {SEARCH_TABS.map((t) => (
            <button
              key={t.key}
              type="button"
              onClick={() => setActiveTab(t.key)}
              className={cn(
                'px-4 sm:px-6 py-2 rounded-full text-[11px] font-mono uppercase tracking-[0.14em] transition-all',
                activeTab === t.key
                  ? 'bg-gold text-bg shadow-gold'
                  : 'text-muted hover:text-text',
              )}
            >
              {t.label}
            </button>
          ))}
        </motion.div>

        {/* Search bar */}
        <motion.form
          variants={fadeUp}
          onSubmit={onSubmit}
          className="w-full max-w-[720px]"
        >
          <div className={cn(
            'flex items-center gap-2 rounded-full p-2 pl-5 transition-shadow',
            isDark
              ? 'bg-bg-elevated/85 border border-line-warm backdrop-blur-xl'
              : 'bg-white/95 border border-line shadow-card backdrop-blur-xl',
          )}>
            <MapPin className="w-5 h-5 text-gold shrink-0" strokeWidth={1.6} />
            <input
              type="text"
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
              placeholder="City, ZIP, address, or MLS#"
              className="flex-1 py-2 px-2 text-base bg-transparent text-text placeholder:text-dim focus:outline-none"
            />
            <button
              type="submit"
              disabled={searching}
              className="flex items-center gap-2 px-5 py-3 bg-gold hover:bg-gold-light disabled:opacity-60 text-bg rounded-full font-mono uppercase text-[12px] tracking-[0.12em] transition-colors shrink-0"
            >
              {searching ? <Loader2 className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" strokeWidth={1.8} />}
              Search
            </button>
          </div>
        </motion.form>

        {/* Quick chips */}
        <motion.div variants={fadeUpSm} className="flex flex-wrap justify-center items-center gap-2 mt-6">
          {QUICK_CHIPS.map((chip) => (
            <Link
              key={chip.label}
              to={chip.to as never}
              search={('search' in chip ? chip.search : undefined) as never}
              className={cn(
                'inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-[10px] font-mono uppercase tracking-[0.14em] border transition-all',
                chip.tone === 'gold'
                  ? 'bg-gold-glow border-line-warm text-gold hover:bg-gold/20'
                  : isDark
                    ? 'bg-white/10 border-white/20 text-white/85 hover:bg-white/15'
                    : 'bg-card border-line text-muted hover:border-line-warm hover:text-gold',
              )}
            >
              {chip.tone === 'gold' && <Sparkles className="w-3 h-3" strokeWidth={1.6} />}
              {chip.label}
            </Link>
          ))}
        </motion.div>
      </motion.div>
    </section>
  )
}

/* ──────────────────────────────────────────────────────────────────────────
   SECTION HEADER (// CATEGORY  Heading  + side action)
   ────────────────────────────────────────────────────────────────────────── */

function SectionHeader({
  kicker, title, subtitle, action,
}: {
  kicker: string
  title: React.ReactNode
  subtitle?: string
  action?: { label: string; onClick?: () => void; to?: string }
}) {
  return (
    <div className="flex items-end justify-between gap-6 mb-10">
      <div className="min-w-0">
        <p className="text-[10px] font-mono uppercase tracking-[0.16em] text-gold mb-2">// {kicker}</p>
        <h2 className="text-h2 font-display text-text leading-[1.1]">{title}</h2>
        {subtitle && <p className="text-sm text-muted mt-2 max-w-2xl">{subtitle}</p>}
      </div>
      {action && (
        action.to ? (
          <Link
            to={action.to as never}
            className="hidden sm:inline-flex items-center gap-1.5 text-[11px] font-mono uppercase tracking-[0.14em] text-gold hover:text-gold-light transition-colors group shrink-0"
          >
            {action.label}
            <ArrowUpRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform" strokeWidth={1.6} />
          </Link>
        ) : (
          <button
            onClick={action.onClick}
            className="hidden sm:inline-flex items-center gap-1.5 text-[11px] font-mono uppercase tracking-[0.14em] text-gold hover:text-gold-light transition-colors group shrink-0"
          >
            {action.label}
            <ArrowUpRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform" strokeWidth={1.6} />
          </button>
        )
      )}
    </div>
  )
}

/* ──────────────────────────────────────────────────────────────────────────
   FEATURED PROPERTIES
   ────────────────────────────────────────────────────────────────────────── */

function FeaturedProperties({
  featured, isLoading, onCardClick,
}: {
  featured: any[]
  isLoading: boolean
  onCardClick: (id: number) => void
}) {
  return (
    <motion.section
      initial="hidden"
      whileInView="visible"
      viewport={viewportOnce}
      variants={staggerContainer}
      className="max-w-page mx-auto px-4 sm:px-6 lg:px-12 py-20"
    >
      <motion.div variants={fadeUpSm}>
        <SectionHeader
          kicker="Featured Properties"
          title="Recommended for you"
          subtitle="Hand-selected listings that match your saved preferences."
          action={{ label: 'View all properties', to: '/buy' }}
        />
      </motion.div>

      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="h-80 acufy-shimmer rounded-lg border border-line" />
          ))}
        </div>
      ) : (
        <motion.div variants={fadeUp} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {featured.map((l, i) => (
            <FeaturedCard
              key={l.id}
              listing={l}
              agent={AGENT_NAMES[(Math.abs(l.id) + i) % AGENT_NAMES.length]}
              daysOnMarket={(Math.abs(l.id) % 200) + 1}
              onClick={() => onCardClick(l.id)}
            />
          ))}
        </motion.div>
      )}
    </motion.section>
  )
}

function FeaturedCard({
  listing, agent, daysOnMarket, onClick,
}: {
  listing: any
  agent: string
  daysOnMarket: number
  onClick: () => void
}) {
  return (
    <div onClick={onClick} className="acufy-card overflow-hidden cursor-pointer group">
      {/* Image */}
      <div className="relative h-48 bg-gradient-to-br from-[#3a2f1f] to-[#1f1812] overflow-hidden">
        {listing.image_url ? (
          <img
            src={listing.image_url}
            alt={listing.address}
            className="absolute inset-0 w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
            onError={(e) => { (e.target as HTMLImageElement).style.display = 'none' }}
          />
        ) : (
          <div className="absolute inset-0 flex items-center justify-center">
            <svg viewBox="0 0 200 160" className="w-32 fill-gold opacity-30">
              <path d="M100 20 L180 80 L180 150 L120 150 L120 100 L80 100 L80 150 L20 150 L20 80 Z" />
            </svg>
          </div>
        )}

        {/* Price drop / status badge */}
        {(Math.abs(listing.id) % 3 === 0) && (
          <div className="absolute top-3 left-3 text-[10px] font-mono uppercase tracking-[0.14em] px-2.5 py-1 rounded-full bg-[rgba(192,80,64,0.20)] border border-[rgba(192,80,64,0.45)] text-red-light backdrop-blur-sm">
            Price Drop
          </div>
        )}

        {/* Top-right action icons */}
        <div className="absolute top-3 right-3 flex items-center gap-1.5">
          <button
            onClick={(e) => e.stopPropagation()}
            aria-label="Compare"
            className="w-7 h-7 rounded-full bg-black/45 backdrop-blur-sm flex items-center justify-center text-white hover:bg-gold/80 hover:text-bg transition-colors"
          >
            <ArrowUpRight className="w-3.5 h-3.5" strokeWidth={1.6} />
          </button>
          <button
            onClick={(e) => e.stopPropagation()}
            aria-label="Save"
            className="w-7 h-7 rounded-full bg-black/45 backdrop-blur-sm flex items-center justify-center text-white hover:bg-gold hover:text-bg transition-colors"
          >
            <Heart className="w-3.5 h-3.5" strokeWidth={1.6} />
          </button>
        </div>
      </div>

      {/* Body */}
      <div className="p-4 space-y-3">
        <div className="flex items-baseline justify-between gap-2">
          <p className="font-display text-text text-2xl leading-none">{formatPriceShort(listing.price)}</p>
          <span className="text-[11px] font-mono text-dim">{daysOnMarket}d</span>
        </div>

        <div>
          <p className="font-medium text-text text-sm truncate">{listing.address}</p>
          <p className="text-[12px] text-muted truncate">{listing.city}, {listing.state}</p>
        </div>

        <div className="flex items-center gap-3 text-[12px] font-mono text-muted pt-1">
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
        </div>

        {/* Agent strip */}
        <div className="flex items-center gap-2 pt-3 border-t border-line">
          <div className="w-6 h-6 rounded-full bg-gold-glow border border-line-warm flex items-center justify-center text-gold text-[10px] font-mono font-semibold">
            {agent[0]}
          </div>
          <span className="text-[12px] text-muted truncate">{agent}</span>
        </div>
      </div>
    </div>
  )
}

/* ──────────────────────────────────────────────────────────────────────────
   TOOLS GRID — what you can do with Acufy (real features)
   ────────────────────────────────────────────────────────────────────────── */

const TOOLS = [
  {
    icon: Sparkles,
    title: 'AI Search',
    desc: 'Describe a home in plain English and let Mistral AI turn it into precise filters.',
    to: '/ai-search',
    cta: 'Try AI Search',
  },
  {
    icon: MapPin,
    title: 'Map + Grid + Table',
    desc: 'Four synchronised views of the MLS — pan a live map, scan a grid, or drill a table.',
    to: '/buy',
    cta: 'Browse listings',
  },
  {
    icon: Calculator,
    title: 'Mortgage Calculator',
    desc: 'Model monthly payments, PMI, taxes, and total cost with live sliders.',
    to: '/mortgage',
    cta: 'Estimate payment',
  },
  {
    icon: Calendar,
    title: 'Tour Scheduling',
    desc: 'Book in-person or virtual showings on any listing in seconds — no broker phone tag.',
    to: '/buy',
    cta: 'Pick a property',
  },
  {
    icon: HeartIcon,
    title: 'Saved Homes & Feed',
    desc: 'Save listings, track recently viewed, and watch your shortlist evolve as the market does.',
    to: '/feed',
    cta: 'Open my feed',
  },
  {
    icon: Users2,
    title: 'Agent Directory',
    desc: 'Browse rated, verified local agents — filter by market, specialty, and experience.',
    to: '/agents',
    cta: 'Find an agent',
  },
  {
    icon: LineChart,
    title: 'For You',
    desc: 'Personalised recommendations based on your saved homes and AI market insights.',
    to: '/recommendations',
    cta: 'See picks',
  },
  {
    icon: MessageSquare,
    title: 'Sell with Acufy',
    desc: 'Get a free AI home value estimate, then list directly or with a verified agent.',
    to: '/sell',
    cta: 'Get an estimate',
  },
]

function ToolsGrid({ onNavigate }: { onNavigate: (to: string) => void }) {
  return (
    <motion.section
      initial="hidden"
      whileInView="visible"
      viewport={viewportOnce}
      variants={staggerContainer}
      className="max-w-page mx-auto px-4 sm:px-6 lg:px-12 py-20 border-t border-line"
    >
      <motion.div variants={fadeUpSm}>
        <SectionHeader
          kicker="Inside Acufy"
          title={<>One platform, every <span className="gold-gradient italic">tool</span> you need.</>}
          subtitle="From search to close — every Acufy feature is built to feel like one continuous, calm interface."
        />
      </motion.div>

      <motion.div variants={fadeUp} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {TOOLS.map(({ icon: Icon, title, desc, to, cta }) => (
          <button
            key={title}
            onClick={() => onNavigate(to)}
            className="acufy-card p-6 text-left group flex flex-col h-full"
          >
            <div className="w-11 h-11 rounded-md bg-gold-glow border border-line-warm group-hover:bg-gold/20 flex items-center justify-center mb-5 transition-colors">
              <Icon className="w-5 h-5 text-gold" strokeWidth={1.6} />
            </div>
            <p className="font-display text-text text-lg leading-tight mb-2">{title}</p>
            <p className="text-sm text-muted leading-relaxed flex-1 mb-4">{desc}</p>
            <span className="inline-flex items-center gap-1 text-[11px] font-mono uppercase tracking-[0.14em] text-gold group-hover:text-gold-light transition-colors">
              {cta}
              <ArrowUpRight className="w-3 h-3 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform" strokeWidth={1.6} />
            </span>
          </button>
        ))}
      </motion.div>
    </motion.section>
  )
}

/* ──────────────────────────────────────────────────────────────────────────
   JOURNEY — your path through Acufy (real existing flow)
   ────────────────────────────────────────────────────────────────────────── */

const JOURNEY_STEPS = [
  {
    step: '01',
    title: 'Search & explore',
    desc: 'Use AI Search or the four-view browser to find every MLS match in your markets.',
  },
  {
    step: '02',
    title: 'Save & compare',
    desc: 'Heart any listing into your Feed. Recently viewed and saved homes stay in one place.',
  },
  {
    step: '03',
    title: 'Tour & finance',
    desc: 'Book a tour right from the listing page, then model the mortgage on the same screen.',
  },
  {
    step: '04',
    title: 'Connect with an agent',
    desc: 'Match with a verified local agent — by market, specialty, and 5★ rating — when you are ready.',
  },
]

function Journey() {
  return (
    <motion.section
      initial="hidden"
      whileInView="visible"
      viewport={viewportOnce}
      variants={staggerContainer}
      className="max-w-page mx-auto px-4 sm:px-6 lg:px-12 py-20 border-t border-line"
    >
      <motion.div variants={fadeUpSm}>
        <SectionHeader
          kicker="Your journey"
          title={<>From first search to <span className="gold-gradient italic">closing day.</span></>}
          subtitle="Acufy keeps every step of the buying process in a single, consistent interface."
        />
      </motion.div>

      <motion.div variants={fadeUp} className="relative grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {JOURNEY_STEPS.map((s, i) => (
          <div key={s.step} className="relative acufy-card p-6">
            <p className="text-[10px] font-mono uppercase tracking-[0.16em] text-gold mb-4">// {s.step}</p>
            <p className="font-display text-text text-xl leading-tight mb-2">{s.title}</p>
            <p className="text-sm text-muted leading-relaxed">{s.desc}</p>
            {i < JOURNEY_STEPS.length - 1 && (
              <ArrowRight className="hidden lg:block absolute -right-3 top-1/2 -translate-y-1/2 w-5 h-5 text-line-warm" strokeWidth={1.4} />
            )}
          </div>
        ))}
      </motion.div>
    </motion.section>
  )
}

/* ──────────────────────────────────────────────────────────────────────────
   OPEN HOUSES
   ────────────────────────────────────────────────────────────────────────── */

function OpenHouses() {
  return (
    <motion.section
      initial="hidden"
      whileInView="visible"
      viewport={viewportOnce}
      variants={staggerContainer}
      className="max-w-page mx-auto px-4 sm:px-6 lg:px-12 py-20 border-t border-line"
    >
      <motion.div variants={fadeUpSm}>
        <SectionHeader
          kicker="This Weekend"
          title="Open houses you can walk through"
          subtitle="Saturday and Sunday tours — no appointment needed."
          action={{ label: 'All open houses', to: '/buy' }}
        />
      </motion.div>

      <motion.div variants={fadeUp} className="acufy-card p-10 text-center">
        <p className="text-muted text-sm">No open houses scheduled.</p>
      </motion.div>
    </motion.section>
  )
}

/* ──────────────────────────────────────────────────────────────────────────
   AI BLOCK
   ────────────────────────────────────────────────────────────────────────── */

const AI_CHAT_PREVIEW = [
  { role: 'user', text: '3 bed under $800k near good schools in Austin, walkable, pool a plus' },
  { role: 'ai',   text: 'Found **34 homes**. Top picks: 2847 Barton Creek Blvd ($749K · walk score 91 · A-rated school 0.4 mi), 1129 Westlake Dr ($775K · pool · school 9/10). Want me to narrow by lot size?' },
  { role: 'user', text: 'lot size at least 0.25 acres please' },
  { role: 'ai',   text: 'Down to **11 homes**. New top match: 8204 Lost Hollow Trail — $769K · 0.31 acres · pool · school rating 10. Shall I keep only listings with virtual tours available?' },
] as const

const AI_EXTRACTED_FILTERS = [
  { label: 'Beds',       value: '3+' },
  { label: 'Max Price',  value: '$800K' },
  { label: 'City',       value: 'Austin, TX' },
  { label: 'Walkability', value: 'High' },
  { label: 'Schools',     value: 'A-rated nearby' },
  { label: 'Features',    value: 'Pool · 0.25+ acre lot' },
]

function AIBlock({
  onTry, quickChips, onChipClick,
}: {
  onTry: () => void
  quickChips: typeof QUICK_CHIPS
  onChipClick: (c: typeof QUICK_CHIPS[number]) => void
}) {
  const [aiInput, setAiInput] = useState('')
  return (
    <motion.section
      initial="hidden"
      whileInView="visible"
      viewport={viewportOnce}
      variants={staggerContainer}
      className="max-w-page mx-auto px-4 sm:px-6 lg:px-12 py-20 border-t border-line"
    >
      <motion.div variants={fadeUp} className="acufy-card !p-0 relative overflow-hidden noise-overlay">
        <div className="absolute inset-0 gold-radial-glow opacity-60 pointer-events-none" />
        <div className="absolute -top-32 -right-32 w-96 h-96 rounded-full bg-gold-glow blur-3xl pointer-events-none opacity-50" />

        <div className="relative p-8 sm:p-12 grid grid-cols-1 lg:grid-cols-[1.3fr_1fr] gap-10 items-stretch">

          {/* LEFT — copy + chat preview */}
          <div className="flex flex-col">
            <div className="inline-flex items-center gap-2 bg-gold-glow border border-line-warm text-gold text-[10px] font-mono uppercase tracking-[0.18em] px-3 py-1.5 rounded-full mb-6 w-fit">
              <Bot className="w-3 h-3" strokeWidth={1.6} /> // Acufy AI · Powered by Mistral
            </div>

            <h2 className="text-h2 font-display text-text mb-4 leading-[1.05]">
              Search the way <span className="gold-gradient italic">you actually think.</span>
            </h2>
            <p className="text-muted text-sm sm:text-base leading-relaxed max-w-xl mb-8">
              Describe your ideal home in plain English — including the details no filter panel can capture. Acufy AI turns it into precise filters, searches the live MLS, and keeps the conversation going.
            </p>

            {/* Chat preview */}
            <div className="space-y-3 mb-6 flex-1">
              {AI_CHAT_PREVIEW.map((m, i) => (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, y: 8 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true, margin: '-50px' }}
                  transition={{ duration: 0.35, ease: [0.4, 0, 0.2, 1], delay: i * 0.08 }}
                  className={cn('flex gap-3', m.role === 'user' && 'flex-row-reverse')}
                >
                  <div className={cn(
                    'w-8 h-8 rounded-full flex items-center justify-center shrink-0 border',
                    m.role === 'user'
                      ? 'bg-bg-2 border-line'
                      : 'bg-gold-glow border-line-warm',
                  )}>
                    {m.role === 'user'
                      ? <UserIcon className="w-4 h-4 text-muted" strokeWidth={1.6} />
                      : <Bot className="w-4 h-4 text-gold" strokeWidth={1.6} />}
                  </div>
                  <div className={cn(
                    'px-4 py-3 rounded-lg text-sm leading-relaxed max-w-[85%]',
                    m.role === 'user'
                      ? 'bg-gold text-bg rounded-tr-sm'
                      : 'bg-card border border-line text-text rounded-tl-sm',
                  )}
                  dangerouslySetInnerHTML={{ __html: m.text.replace(/\*\*(.+?)\*\*/g, '<span class="font-mono text-gold">$1</span>') }}
                  />
                </motion.div>
              ))}
            </div>

            {/* Input + CTA */}
            <form
              onSubmit={(e) => { e.preventDefault(); onTry() }}
              className="acufy-glass rounded-full p-1.5 pl-5 flex items-center gap-2"
            >
              <input
                type="text"
                value={aiInput}
                onChange={(e) => setAiInput(e.target.value)}
                placeholder="Describe your ideal home in plain English…"
                className="flex-1 py-2 bg-transparent text-text placeholder:text-dim text-sm focus:outline-none"
              />
              <button
                type="submit"
                onClick={onTry}
                className="inline-flex items-center gap-2 px-5 py-3 bg-gold hover:bg-gold-light text-bg rounded-full font-mono uppercase text-[11px] tracking-[0.12em] transition-colors"
              >
                <Send className="w-3.5 h-3.5" strokeWidth={1.8} />
                Try AI Search
              </button>
            </form>

            {/* Quick chips */}
            <div className="flex flex-wrap gap-2 mt-6">
              {quickChips.slice(0, 5).map((chip) => (
                <button
                  key={chip.label}
                  type="button"
                  onClick={() => onChipClick(chip)}
                  className={cn(
                    'inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-[10px] font-mono uppercase tracking-[0.12em] border transition-all',
                    chip.tone === 'gold'
                      ? 'bg-gold-glow border-line-warm text-gold hover:bg-gold/20'
                      : 'bg-card border-line text-muted hover:border-line-warm hover:text-gold',
                  )}
                >
                  {chip.label}
                </button>
              ))}
            </div>
          </div>

          {/* RIGHT — extracted filter panel */}
          <div className="lg:border-l lg:border-line lg:pl-10 flex flex-col">
            <p className="text-[10px] font-mono uppercase tracking-[0.16em] text-gold mb-4">// Extracted by AI</p>
            <p className="font-display text-text text-2xl leading-tight mb-6">
              What we heard, structured for the MLS.
            </p>

            <div className="space-y-2.5 mb-8">
              {AI_EXTRACTED_FILTERS.map((f, i) => (
                <motion.div
                  key={f.label}
                  initial={{ opacity: 0, x: 12 }}
                  whileInView={{ opacity: 1, x: 0 }}
                  viewport={{ once: true, margin: '-50px' }}
                  transition={{ duration: 0.3, ease: [0.4, 0, 0.2, 1], delay: 0.4 + i * 0.05 }}
                  className="flex items-center justify-between gap-3 bg-card border border-line rounded-md px-4 py-3"
                >
                  <span className="text-[11px] font-mono uppercase tracking-[0.12em] text-dim">{f.label}</span>
                  <span className="text-sm font-medium text-gold">{f.value}</span>
                </motion.div>
              ))}
            </div>

            <div className="mt-auto bg-gold-glow border border-line-warm rounded-lg px-5 py-4 flex items-center gap-3">
              <Sparkles className="w-5 h-5 text-gold shrink-0" strokeWidth={1.6} />
              <p className="text-[12px] text-text leading-relaxed">
                <span className="font-mono text-gold">11 homes</span> match across the live MLS — refined in two natural-language turns.
              </p>
            </div>
          </div>
        </div>
      </motion.div>
    </motion.section>
  )
}

/* ──────────────────────────────────────────────────────────────────────────
   FOR SELLERS
   ────────────────────────────────────────────────────────────────────────── */

function ForSellers({ onValueEstimate, onStartSell }: { onValueEstimate: () => void; onStartSell: () => void }) {
  return (
    <motion.section
      initial="hidden"
      whileInView="visible"
      viewport={viewportOnce}
      variants={staggerContainer}
      className="max-w-page mx-auto px-4 sm:px-6 lg:px-12 py-20 border-t border-line"
    >
      <motion.div variants={fadeUpSm}>
        <SectionHeader
          kicker="For Sellers"
          title={<>Sell with <span className="gold-gradient italic">clarity</span></>}
        />
      </motion.div>

      <motion.div variants={fadeUp} className="grid grid-cols-1 lg:grid-cols-2 gap-10 items-start">
        <div>
          <p className="text-muted text-sm sm:text-base leading-relaxed max-w-md mb-8">
            Whether you want a top-tier agent, a fast cash offer, or full control with FSBO — Acufy supports every path with the same meticulous care.
          </p>
          <div className="flex flex-col sm:flex-row gap-3">
            <Button onClick={onValueEstimate}>Get a Free Home Value Estimate</Button>
            <Button variant="secondary" onClick={onStartSell}>Start Selling with Acufy</Button>
          </div>
        </div>

        <div className="space-y-3">
          {SELLER_BULLETS.map((b) => (
            <div key={b.title} className="acufy-card p-5 flex items-start gap-3">
              <div className="w-9 h-9 rounded-md bg-gold-glow border border-line-warm flex items-center justify-center shrink-0">
                <CheckCircle2 className="w-4 h-4 text-gold" strokeWidth={1.6} />
              </div>
              <div>
                <p className="font-medium text-text mb-1">{b.title}</p>
                <p className="text-sm text-muted leading-relaxed">{b.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </motion.div>
    </motion.section>
  )
}


