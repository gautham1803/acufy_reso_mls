import { createFileRoute } from '@tanstack/react-router'
import { useState, useMemo } from 'react'
import { DollarSign, Percent, Calendar, TrendingDown, Home, ChevronDown, ChevronUp } from 'lucide-react'
import { formatPrice } from '../lib/formatters'

export const Route = createFileRoute('/mortgage')({ component: MortgagePage })

function Slider({ label, value, min, max, step, format, onChange }: {
  label: string; value: number; min: number; max: number; step: number
  format: (v: number) => string; onChange: (v: number) => void
}) {
  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <span className="text-[12px] font-mono uppercase tracking-[0.12em] text-muted">{label}</span>
        <span className="text-sm font-mono text-gold">{format(value)}</span>
      </div>
      <input type="range" min={min} max={max} step={step} value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-full h-1.5 bg-line rounded-full appearance-none cursor-pointer accent-gold" />
      <div className="flex justify-between text-[10px] font-mono text-dim">
        <span>{format(min)}</span><span>{format(max)}</span>
      </div>
    </div>
  )
}

function MortgagePage() {
  const [homePrice,    setHomePrice]    = useState(450_000)
  const [downPct,      setDownPct]      = useState(20)
  const [rate,         setRate]         = useState(6.8)
  const [termYears,    setTermYears]    = useState(30)
  const [showBreakdown, setShowBreakdown] = useState(false)

  const calc = useMemo(() => {
    const down      = homePrice * downPct / 100
    const principal = homePrice - down
    const monthly_r = rate / 100 / 12
    const n         = termYears * 12
    const payment   = monthly_r === 0
      ? principal / n
      : principal * (monthly_r * Math.pow(1 + monthly_r, n)) / (Math.pow(1 + monthly_r, n) - 1)
    const totalPaid   = payment * n
    const totalInterest = totalPaid - principal
    const taxes    = homePrice * 0.012 / 12
    const insurance = homePrice * 0.005 / 12
    const pmi      = downPct < 20 ? principal * 0.005 / 12 : 0
    return { down, principal, payment, totalPaid, totalInterest, taxes, insurance, pmi,
             fullPayment: payment + taxes + insurance + pmi }
  }, [homePrice, downPct, rate, termYears])

  const TERM_OPTS = [10, 15, 20, 30]

  return (
    <div className="min-h-screen bg-bg text-text">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 py-10">

        {/* Header */}
        <div className="mb-10">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-11 h-11 bg-gold-glow border border-line-warm rounded-md flex items-center justify-center">
              <Home className="w-5 h-5 text-gold" strokeWidth={1.6} />
            </div>
            <div>
              <p className="text-label mb-1">Mortgage Calculator</p>
              <h1 className="text-h2 font-display text-text">Estimate your monthly payment</h1>
            </div>
          </div>
          <p className="text-muted">Adjust the sliders to model your total cost of ownership.</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">

          {/* Inputs */}
          <div className="acufy-card p-6 space-y-7">
            <p className="text-label">Loan Details</p>

            <Slider label="Home Price" value={homePrice} min={100_000} max={3_000_000} step={10_000}
              format={(v) => formatPrice(v)} onChange={setHomePrice} />

            <Slider label="Down Payment" value={downPct} min={3} max={50} step={1}
              format={(v) => `${v}% (${formatPrice(homePrice * v / 100)})`} onChange={setDownPct} />

            <Slider label="Interest Rate" value={rate} min={2} max={12} step={0.1}
              format={(v) => `${v.toFixed(1)}%`} onChange={setRate} />

            <div>
              <span className="text-[12px] font-mono uppercase tracking-[0.12em] text-muted block mb-3">Loan Term</span>
              <div className="grid grid-cols-4 gap-2">
                {TERM_OPTS.map((y) => (
                  <button key={y} onClick={() => setTermYears(y)}
                    className={`py-2 rounded-md text-[12px] font-mono uppercase tracking-[0.10em] border transition-colors ${
                      termYears === y
                        ? 'bg-gold text-bg border-gold'
                        : 'bg-transparent text-muted border-line hover:border-line-warm hover:text-text'
                    }`}>
                    {y}yr
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Results */}
          <div className="space-y-4">

            {/* Monthly payment hero */}
            <div className="relative acufy-card !p-0 overflow-hidden">
              <div className="absolute inset-0 gold-radial-glow opacity-60 pointer-events-none" />
              <div className="relative p-6">
                <p className="text-label !text-gold mb-2">Estimated Monthly Payment</p>
                <p className="font-display text-text mb-2" style={{ fontSize: 'clamp(36px, 5.5vw, 56px)', lineHeight: 1 }}>{formatPrice(Math.round(calc.fullPayment))}</p>
                <p className="text-muted text-sm">Principal & Interest: <span className="font-mono text-text">{formatPrice(Math.round(calc.payment))}</span></p>
                {calc.pmi > 0 && (
                  <p className="text-orange-light text-[11px] font-mono uppercase tracking-[0.10em] mt-2">+ PMI required (down payment &lt; 20%)</p>
                )}
              </div>
            </div>

            {/* Breakdown cards */}
            <div className="grid grid-cols-2 gap-3">
              {[
                { Icon: DollarSign, label: 'Principal & Interest', value: formatPrice(Math.round(calc.payment))   },
                { Icon: Home,       label: 'Property Tax (est.)',  value: formatPrice(Math.round(calc.taxes))     },
                { Icon: Percent,    label: 'Homeowners Insurance', value: formatPrice(Math.round(calc.insurance)) },
                { Icon: Calendar,   label: 'Down Payment',         value: formatPrice(Math.round(calc.down))      },
              ].map(({ Icon, label, value }) => (
                <div key={label} className="acufy-card p-4">
                  <div className="w-8 h-8 bg-gold-glow border border-line-warm rounded-md flex items-center justify-center mb-2">
                    <Icon className="w-4 h-4 text-gold" strokeWidth={1.6} />
                  </div>
                  <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-dim">{label}</p>
                  <p className="text-base font-mono text-text mt-1">{value}</p>
                </div>
              ))}
            </div>

            {/* Totals toggle */}
            <div className="acufy-card !p-0 overflow-hidden">
              <button
                onClick={() => setShowBreakdown((v) => !v)}
                className="w-full flex items-center justify-between px-5 py-4 text-[12px] font-mono uppercase tracking-[0.12em] text-muted hover:bg-[rgba(200,160,80,0.04)] hover:text-text transition-colors">
                <span className="flex items-center gap-2">
                  <TrendingDown className="w-4 h-4 text-gold" strokeWidth={1.6} />
                  Full Loan Summary
                </span>
                {showBreakdown
                  ? <ChevronUp className="w-4 h-4 text-muted" strokeWidth={1.6} />
                  : <ChevronDown className="w-4 h-4 text-muted" strokeWidth={1.6} />}
              </button>
              {showBreakdown && (
                <div className="px-5 pb-5 space-y-3 border-t border-line">
                  {[
                    ['Loan Amount',       formatPrice(Math.round(calc.principal))],
                    ['Total Interest',    formatPrice(Math.round(calc.totalInterest))],
                    ['Total Cost',        formatPrice(Math.round(calc.totalPaid))],
                    ['Loan-to-Value',     `${(100 - downPct).toFixed(0)}%`],
                  ].map(([k, v]) => (
                    <div key={k} className="flex justify-between text-sm pt-3">
                      <span className="text-muted">{k}</span>
                      <span className="font-mono text-text">{v}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-dim text-center">
              Estimates only. Actual rates and payments may vary. Consult a lender for exact terms.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
