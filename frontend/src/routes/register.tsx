import { createFileRoute, useNavigate, Link } from '@tanstack/react-router'
import { useState } from 'react'
import { Eye, EyeOff, ArrowRight, CheckCircle2, Star } from 'lucide-react'
import { authApi } from '../api/client'
import { useAuthStore } from '../store/authStore'
import { Button } from '../components/ui/Button'
import { Input } from '../components/ui/Input'

export const Route = createFileRoute('/register')({
  component: RegisterPage,
})

const STATS = [
  { value: '25K+', label: 'Active listings' },
  { value: '3',    label: 'Major markets' },
  { value: 'AI',   label: 'Powered search' },
]

function RegisterPage() {
  const navigate = useNavigate()
  const { setAuth } = useAuthStore()
  const [form, setForm] = useState({ email: '', username: '', password: '', full_name: '', phone: '' })
  const [showPw, setShowPw] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const update = (key: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement>) =>
    setForm({ ...form, [key]: e.target.value })

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const data = await authApi.register(form.email, form.username, form.password, form.full_name, form.phone || undefined)
      setAuth(data.user, data.access_token)
      navigate({ to: '/' })
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Registration failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-[calc(100vh-6rem)] flex bg-bg text-text">
      {/* Left decorative panel */}
      <div className="hidden lg:flex lg:w-[45%] xl:w-[40%] bg-bg-2 border-r border-line flex-col justify-between p-12 relative overflow-hidden">
        <div className="absolute inset-0 gold-radial-glow opacity-50 pointer-events-none" />

        <div className="relative">
          <Link to="/" className="flex items-baseline gap-1 font-display text-text mb-16">
            <span className="text-[26px] leading-none font-medium">Acufy</span>
            <span className="w-1.5 h-1.5 bg-gold rounded-full self-end mb-[5px]" />
          </Link>

          <p className="text-label mb-3">New here</p>
          <h2 className="text-h1 font-display text-text mb-3 leading-[1.05]">
            Start your home<br />
            <span className="gold-gradient italic">search today</span>
          </h2>
          <p className="text-muted text-sm leading-relaxed mb-10 max-w-sm">
            Join thousands of buyers and renters who found their perfect home using our AI-powered platform.
          </p>

          <div className="grid grid-cols-3 gap-3 mb-10">
            {STATS.map((s) => (
              <div key={s.label} className="acufy-card p-4 text-center">
                <p className="font-display text-gold text-2xl mb-0.5">{s.value}</p>
                <p className="text-[10px] font-mono uppercase tracking-[0.10em] text-muted">{s.label}</p>
              </div>
            ))}
          </div>

          <div className="space-y-3">
            {[
              'Search with natural language (e.g. "3 bed near good schools")',
              'Browse Chicago, Dallas, and Austin markets',
              'Compare listings side-by-side on the map',
            ].map((t) => (
              <div key={t} className="flex items-start gap-3">
                <CheckCircle2 className="w-4 h-4 text-gold shrink-0 mt-0.5" strokeWidth={1.6} />
                <span className="text-text text-sm">{t}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="relative acufy-glass rounded-lg p-5">
          <div className="flex mb-2">
            {[...Array(5)].map((_, i) => (
              <Star key={i} className="w-3.5 h-3.5 text-gold fill-gold" strokeWidth={1.4} />
            ))}
          </div>
          <p className="text-text text-sm italic leading-relaxed mb-3">
            "The AI understood 'cozy condo near downtown' better than any filter panel. Closed in 30 days."
          </p>
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-full bg-gold-glow border border-line-warm flex items-center justify-center text-gold text-[11px] font-mono font-semibold">J</div>
            <div>
              <p className="text-text text-[12px] font-medium">James R.</p>
              <p className="text-dim text-[10px] font-mono uppercase tracking-[0.12em]">Dallas, TX</p>
            </div>
          </div>
        </div>
      </div>

      {/* Right: form panel */}
      <div className="flex-1 flex items-center justify-center px-6 py-12">
        <div className="w-full max-w-md">
          {/* Mobile logo */}
          <Link to="/" className="flex items-baseline gap-1 font-display text-text mb-8 lg:hidden">
            <span className="text-[22px] leading-none font-medium">Acufy</span>
            <span className="w-1.5 h-1.5 bg-gold rounded-full self-end mb-[5px]" />
          </Link>

          <div className="acufy-card p-8">
            <div className="mb-7">
              <h1 className="text-h3 font-display text-text mb-1">Create your account</h1>
              <p className="text-sm text-muted">Free forever — no credit card required</p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
              <Input label="Full Name" value={form.full_name} onChange={update('full_name')} placeholder="Jane Smith" />
              <Input label="Email address" type="email" value={form.email} onChange={update('email')} required placeholder="you@example.com" />
              <Input label="Username" type="text" value={form.username} onChange={update('username')} required placeholder="janesmith" />
              <Input label="Phone number" type="tel" value={form.phone} onChange={update('phone')} placeholder="+1 (555) 000-0000" />

              <div>
                <label className="text-label block mb-2">Password</label>
                <div className="relative">
                  <input
                    type={showPw ? 'text' : 'password'}
                    value={form.password}
                    onChange={update('password')}
                    required
                    placeholder="At least 8 characters"
                    className="acufy-input pr-11"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPw((v) => !v)}
                    aria-label={showPw ? 'Hide password' : 'Show password'}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-muted hover:text-gold transition-colors"
                  >
                    {showPw ? <EyeOff className="w-4 h-4" strokeWidth={1.6} /> : <Eye className="w-4 h-4" strokeWidth={1.6} />}
                  </button>
                </div>
              </div>

              {error && (
                <div className="bg-[rgba(192,80,64,0.10)] border border-[rgba(192,80,64,0.35)] rounded-md px-4 py-3">
                  <p className="text-sm text-red-light">{error}</p>
                </div>
              )}

              <Button
                type="submit"
                fullWidth
                size="lg"
                disabled={loading}
                loading={loading}
                rightIcon={!loading ? <ArrowRight className="w-4 h-4" strokeWidth={1.6} /> : undefined}
              >
                {loading ? 'Creating account…' : 'Create free account'}
              </Button>
            </form>

            <p className="text-center text-sm text-muted mt-6">
              Already have an account?{' '}
              <Link to="/login" className="text-gold font-medium hover:text-gold-light">
                Sign in
              </Link>
            </p>
          </div>

          <p className="text-center text-[10px] font-mono uppercase tracking-[0.12em] text-dim mt-4">
            By signing up you agree to our Terms of Service and Privacy Policy.
          </p>
        </div>
      </div>
    </div>
  )
}
