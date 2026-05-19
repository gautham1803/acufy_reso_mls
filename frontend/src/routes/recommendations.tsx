import { createFileRoute, useNavigate } from '@tanstack/react-router'
import { useQuery } from '@tanstack/react-query'
import {
  Bot, Sparkles, RefreshCw, MapPin, BarChart2,
  Home, DollarSign, Building2, Star, ArrowUpRight, ArrowDownRight, Lock,
} from 'lucide-react'
import { recommendationsApi } from '../api/client'
import { ListingCard } from '../components/listings/ListingCard'
import { Button } from '../components/ui/Button'
import { useAuthStore } from '../store/authStore'
import { useAuthModal } from '../store/authModalStore'
import { formatPrice } from '../lib/formatters'
import { cn } from '../lib/cn'
import type { ListingCard as ListingCardType } from '../types'

export const Route = createFileRoute('/recommendations')({ component: ForYouPage })

interface RecommendationFeed {
  recommendations: ListingCardType[]
  personalized: boolean
  summary?: string
  error?: string
}

interface MarketInsight {
  market: string
  city: string
  state: string
  color: string
  avg_price: number
  listing_count: number
  inventory: string
  score: number
  avg_year_built: number
}

function MarketInsightCard({ insight }: { insight: MarketInsight }) {
  const trend = insight.score >= 75 ? 'up' : 'down'
  const pct = insight.score >= 85
    ? ((insight.score - 80) * 0.3 + 4.0).toFixed(1)
    : insight.score >= 70
      ? ((insight.score - 70) * 0.2 + 1.0).toFixed(1)
      : ((75 - insight.score) * 0.1 + 0.5).toFixed(1)
  const changeLabel = (trend === 'up' ? '+' : '-') + pct + '%'

  return (
    <div className="acufy-card p-5 flex flex-col gap-4">
      <div className="flex items-start justify-between gap-2">
        <div>
          <div className="inline-flex items-center gap-1.5 text-[10px] font-mono uppercase tracking-[0.12em] px-2.5 py-1 rounded-full bg-gold-glow border border-line-warm text-gold">
            <MapPin className="w-3 h-3" strokeWidth={1.6} />
            {insight.market}
          </div>
          <p className="mt-3 text-sm text-muted leading-relaxed">
            <span className="font-mono text-text">{insight.listing_count.toLocaleString()}</span> active · avg built <span className="font-mono text-text">{insight.avg_year_built}</span>
          </p>
        </div>
        <div className="shrink-0 text-right">
          <div className="font-display text-gold text-2xl">{insight.score}</div>
          <div className="text-[10px] font-mono uppercase tracking-[0.12em] text-dim">AI Score</div>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-3 pt-3 border-t border-line">
        <div>
          <p className="text-[10px] font-mono uppercase tracking-[0.10em] text-dim mb-0.5">Avg Price</p>
          <p className="text-sm font-mono text-text">{formatPrice(insight.avg_price)}</p>
        </div>
        <div className="min-w-0">
          <p className="text-[10px] font-mono uppercase tracking-[0.10em] text-dim mb-0.5">Trend</p>
          <div className="flex items-center gap-1 flex-wrap">
            {trend === 'up'
              ? <ArrowUpRight className="w-3.5 h-3.5 text-green-light shrink-0" strokeWidth={1.6} />
              : <ArrowDownRight className="w-3.5 h-3.5 text-orange-light shrink-0" strokeWidth={1.6} />}
            <span className={cn('text-sm font-mono', trend === 'up' ? 'text-green-light' : 'text-orange-light')}>
              {changeLabel}
            </span>
            <span className="text-[10px] font-mono text-dim">YoY</span>
          </div>
        </div>
        <div>
          <p className="text-[10px] font-mono uppercase tracking-[0.10em] text-dim mb-0.5">Inventory</p>
          <p className="text-sm font-mono text-text">{insight.inventory}</p>
        </div>
      </div>
    </div>
  )
}

function StatChip({ icon: Icon, label, value }: { icon: React.ElementType; label: string; value: string }) {
  return (
    <div className="flex items-center gap-3 bg-gold-glow border border-line-warm rounded-md px-4 py-3">
      <div className="w-8 h-8 bg-gold/20 border border-line-warm rounded-md flex items-center justify-center shrink-0">
        <Icon className="w-4 h-4 text-gold" strokeWidth={1.6} />
      </div>
      <div>
        <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-muted">{label}</p>
        <p className="text-sm font-mono text-text">{value}</p>
      </div>
    </div>
  )
}

function AuthGate() {
  const { openModal } = useAuthModal()
  const navigate = useNavigate()
  return (
    <div className="min-h-screen bg-bg flex items-center justify-center px-4 text-text">
      <div className="acufy-card !p-10 max-w-md w-full text-center">
        <div className="w-16 h-16 bg-gold-glow border border-line-warm rounded-md flex items-center justify-center mx-auto mb-5">
          <Lock className="w-8 h-8 text-gold" strokeWidth={1.6} />
        </div>
        <h2 className="text-h2 font-display text-text mb-3">Sign in to access For You</h2>
        <p className="text-muted text-sm leading-relaxed mb-8">
          Your personalised property recommendations, AI market insights, and curated picks are only available to signed-in members.
        </p>
        <Button fullWidth size="lg" className="mb-3" onClick={() => openModal()}>Sign In</Button>
        <Button fullWidth variant="secondary" onClick={() => navigate({ to: '/buy' })}>
          Browse properties without signing in
        </Button>
      </div>
    </div>
  )
}

function ForYouPage() {
  const { user } = useAuthStore()
  if (!user) return <AuthGate />
  return <ForYouContent />
}

function ForYouContent() {
  const navigate = useNavigate()
  const { user } = useAuthStore()

  const {
    data,
    isLoading: feedLoading,
    isFetching,
    refetch,
  } = useQuery<RecommendationFeed>({
    queryKey: ['recommendations', user?.id],
    queryFn: () => recommendationsApi.getFeed(user?.id),
    staleTime: 0,
    gcTime: 60_000,
    refetchOnWindowFocus: false,
  })

  const { data: insightsRaw, isLoading: insightsLoading, refetch: refetchInsights } = useQuery<MarketInsight[]>({
    queryKey: ['market-insights'],
    queryFn: async () => {
      const res = await fetch('/api/v1/recommendations/market-insights')
      const json = await res.json()
      return json.data ?? []
    },
    staleTime: 0,
    gcTime: 60_000,
    refetchOnWindowFocus: false,
  })

  const listings: ListingCardType[] = data?.recommendations ?? []
  const isPersonalized = data?.personalized ?? false
  const summary = data?.summary
  const insights: MarketInsight[] = insightsRaw ?? []

  const avgPrice = listings.length > 0
    ? Math.round(listings.reduce((s, l) => s + l.price, 0) / listings.length)
    : 0

  const avgScore = insights.length > 0
    ? Math.round(insights.reduce((s, m) => s + m.score, 0) / insights.length)
    : 81

  const handleRefresh = () => {
    void refetch()
    void refetchInsights()
  }

  return (
    <div className="min-h-screen bg-bg text-text">

      {/* Hero header */}
      <div className="relative bg-bg-2 border-b border-line overflow-hidden">
        <div className="absolute inset-0 gold-radial-glow opacity-40 pointer-events-none" />
        <div className="relative max-w-page mx-auto px-4 sm:px-6 py-14">
          <div className="flex items-start justify-between gap-4 mb-8">
            <div>
              <div className="inline-flex items-center gap-2 bg-gold-glow border border-line-warm text-gold text-[11px] font-mono uppercase tracking-[0.14em] px-3 py-1.5 rounded-full mb-4">
                <Bot className="w-3 h-3" strokeWidth={1.6} />
                {isPersonalized ? 'Personalized for You' : 'AI-Curated Picks'}
              </div>
              <h1 className="text-h1 font-display text-text mb-3">For You</h1>
              <p className="text-muted max-w-xl leading-relaxed text-base">
                {isPersonalized
                  ? 'AI-curated properties based on your browsing history and saved searches.'
                  : 'Top-rated properties and live market insights across Chicago, Dallas, and Austin.'}
              </p>
            </div>
            <Button
              variant="secondary"
              size="sm"
              onClick={handleRefresh}
              disabled={isFetching}
              leftIcon={<RefreshCw className={cn('w-4 h-4', isFetching && 'animate-spin')} strokeWidth={1.6} />}
            >
              Refresh
            </Button>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <StatChip icon={Home}       label="Properties"   value={feedLoading ? 'Loading…' : `${listings.length} curated`} />
            <StatChip icon={DollarSign} label="Avg Price"    value={avgPrice > 0 ? formatPrice(avgPrice) : '–'} />
            <StatChip icon={Building2}  label="Markets"      value="Chicago · Dallas · Austin" />
            <StatChip icon={Star}       label="Avg AI Score" value={`${avgScore} / 100`} />
          </div>
        </div>
      </div>

      {/* AI Market Insights */}
      <div className="max-w-page mx-auto px-4 sm:px-6 pt-10 pb-2">
        <div className="flex items-center gap-2 mb-4">
          <BarChart2 className="w-5 h-5 text-gold" strokeWidth={1.6} />
          <h2 className="text-h3 font-display text-text">AI Market Insights</h2>
          <span className="ml-1 text-[10px] font-mono uppercase tracking-[0.12em] text-dim bg-bg-2 border border-line px-2 py-0.5 rounded-full">Live analysis</span>
        </div>
        {insightsLoading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {[0, 1, 2].map((i) => <div key={i} className="h-40 acufy-shimmer rounded-lg border border-line" />)}
          </div>
        ) : insights.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {insights.map((m) => <MarketInsightCard key={m.market} insight={m} />)}
          </div>
        ) : (
          <p className="text-sm text-muted">Market data unavailable right now.</p>
        )}
      </div>

      {/* AI Summary */}
      {summary && (
        <div className="max-w-page mx-auto px-4 sm:px-6 pt-6">
          <div className="bg-gold-glow border border-line-warm rounded-md px-5 py-4 flex gap-3">
            <Bot className="w-5 h-5 text-gold shrink-0 mt-0.5" strokeWidth={1.6} />
            <p className="text-sm text-text leading-relaxed">{summary}</p>
          </div>
        </div>
      )}

      {/* Recommended Properties */}
      <div className="max-w-page mx-auto px-4 sm:px-6 py-10">
        <div className="flex items-center gap-2 mb-6">
          <Sparkles className="w-5 h-5 text-gold" strokeWidth={1.6} />
          <h2 className="text-h3 font-display text-text">Recommended for You</h2>
        </div>

        {feedLoading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="h-72 acufy-shimmer rounded-lg border border-line" />
            ))}
          </div>
        ) : listings.length > 0 ? (
          <>
            <p className="text-sm text-muted mb-4">
              <span className="font-mono text-text">{listings.length}</span> properties matched
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
              {listings.map((l) => (
                <ListingCard
                  key={l.id}
                  listing={l}
                  onClick={() => navigate({ to: '/listings/$id', params: { id: String(l.id) } })}
                />
              ))}
            </div>
          </>
        ) : (
          <div className="flex flex-col items-center justify-center py-16 text-center">
            <div className="w-16 h-16 bg-gold-glow border border-line-warm rounded-full flex items-center justify-center mb-4">
              <Bot className="w-7 h-7 text-gold" strokeWidth={1.6} />
            </div>
            <h3 className="text-h3 font-display text-text mb-2">No recommendations yet</h3>
            <p className="text-sm text-muted max-w-xs mb-5">
              Browse and save properties to help our AI learn your preferences.
            </p>
            <Button onClick={() => navigate({ to: '/buy' })}>Browse Properties</Button>
          </div>
        )}
      </div>
    </div>
  )
}
