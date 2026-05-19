import { createFileRoute, useNavigate, Link } from '@tanstack/react-router'
import { useState } from 'react'
import { Eye, EyeOff, ArrowRight, CheckCircle2 } from 'lucide-react'
import { authApi } from '../api/client'
import { useAuthStore } from '../store/authStore'
import { Button } from '../components/ui/Button'
import { Input } from '../components/ui/Input'

export const Route = createFileRoute('/login')({
  component: LoginPage,
})

const PERKS = [
  'Save and track your favorite homes',
  'Get personalized AI recommendations',
  'Schedule tours with one click',
  'Receive instant price-drop alerts',
]

function LoginPage() {
  const navigate = useNavigate()
  const { setAuth } = useAuthStore()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPw, setShowPw] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const data = await authApi.login(email, password)
      setAuth(data.user, data.access_token)
      navigate({ to: '/' })
    } catch {
      setError('Invalid email or password. Please try again.')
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

          <p className="text-label mb-3">Welcome back</p>
          <h2 className="text-h1 font-display text-text mb-3 leading-[1.05]">
            Find your perfect<br />
            <span className="gold-gradient italic">home with AI</span>
          </h2>
          <p className="text-muted text-sm leading-relaxed mb-10 max-w-sm">
            Access thousands of MLS listings, get AI-powered recommendations, and connect with top agents.
          </p>

          <ul className="space-y-4">
            {PERKS.map((perk) => (
              <li key={perk} className="flex items-center gap-3">
                <CheckCircle2 className="w-5 h-5 text-gold shrink-0" strokeWidth={1.6} />
                <span className="text-text text-sm">{perk}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="relative acufy-glass rounded-lg p-5">
          <p className="text-text text-sm italic leading-relaxed mb-3">
            "Found our dream home in 2 weeks using the AI search. It understood exactly what we were looking for!"
          </p>
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-full bg-gold-glow border border-line-warm flex items-center justify-center text-gold text-[11px] font-mono font-semibold">S</div>
            <div>
              <p className="text-text text-[12px] font-medium">Sarah M.</p>
              <p className="text-dim text-[10px] font-mono uppercase tracking-[0.12em]">Chicago, IL</p>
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
              <h1 className="text-h3 font-display text-text mb-1">Welcome back</h1>
              <p className="text-sm text-muted">Sign in to your account to continue</p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-5">
              <Input
                label="Email address"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                placeholder="you@example.com"
              />

              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="text-label">Password</label>
                  <button type="button" className="text-[11px] font-mono uppercase tracking-[0.10em] text-gold hover:text-gold-light">
                    Forgot password?
                  </button>
                </div>
                <div className="relative">
                  <input
                    type={showPw ? 'text' : 'password'}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                    placeholder="Enter your password"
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
                {loading ? 'Signing in…' : 'Sign in'}
              </Button>
            </form>

            <p className="text-center text-sm text-muted mt-6">
              Don't have an account?{' '}
              <Link to="/register" className="text-gold font-medium hover:text-gold-light">
                Sign up free
              </Link>
            </p>
          </div>

          <p className="text-center text-[10px] font-mono uppercase tracking-[0.12em] text-dim mt-4">
            By signing in you agree to our Terms of Service and Privacy Policy.
          </p>
        </div>
      </div>
    </div>
  )
}
