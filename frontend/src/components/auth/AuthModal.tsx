import { useEffect, useState } from 'react'
import { X, Loader2, LogIn } from 'lucide-react'
import { useAuth0 } from '@auth0/auth0-react'
import { useAuthModal } from '../../store/authModalStore'
import { useAuthStore } from '../../store/authStore'
import { Button } from '../ui/Button'

const TRIGGER_MESSAGES: Record<string, string> = {
  save:    'Sign in to save properties and access them anytime.',
  tour:    'Sign in to schedule property tours.',
  sell:    'Sign in to list your property for sale.',
  general: 'Sign in to unlock all features.',
}

const hasAuth0 = Boolean(
  import.meta.env.VITE_AUTH0_DOMAIN && import.meta.env.VITE_AUTH0_CLIENT_ID,
)

export function AuthModal() {
  const { open, trigger, closeModal } = useAuthModal()
  const { setAuth } = useAuthStore()
  const { loginWithRedirect } = useAuth0()
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (!open) return
    const handler = (e: KeyboardEvent) => { if (e.key === 'Escape') closeModal() }
    document.addEventListener('keydown', handler)
    return () => document.removeEventListener('keydown', handler)
  }, [open, closeModal])

  const handleDemoLogin = () => {
    setLoading(true)
    setTimeout(() => {
      setAuth(
        { id: 0, email: 'demo@acufy.com', username: 'demo_user', full_name: 'Demo User' },
        'demo-token',
      )
      setLoading(false)
      closeModal()
    }, 500)
  }

  const handleAuth0Login = async () => {
    setLoading(true)
    try {
      closeModal()
      await loginWithRedirect()
    } finally {
      setLoading(false)
    }
  }

  if (!open) return null

  const subtext = TRIGGER_MESSAGES[trigger] ?? TRIGGER_MESSAGES.general

  return (
    <>
      <div className="fixed inset-0 z-[200] bg-black/70 backdrop-blur-sm" onClick={closeModal} />
      <div className="fixed inset-0 z-[201] flex items-center justify-center p-4 pointer-events-none">
        <div
          className="pointer-events-auto w-full max-w-sm bg-elevated border border-line-warm rounded-lg shadow-float overflow-hidden"
          onClick={(e) => e.stopPropagation()}
        >
          {/* Header */}
          <div className="relative px-8 pt-7 pb-5 border-b border-line">
            <p className="text-[10px] font-mono uppercase tracking-[0.18em] text-gold mb-2">Acufy Homes</p>
            <h2 className="text-h3 font-display text-text">Join or sign in</h2>
            <p className="text-sm text-muted mt-1">{subtext}</p>
            <button
              onClick={closeModal}
              aria-label="Close"
              className="absolute top-4 right-4 p-1.5 rounded-full text-muted hover:text-text hover:bg-[rgba(200,160,80,0.08)] transition-colors"
            >
              <X className="w-5 h-5" strokeWidth={1.6} />
            </button>
          </div>

          <div className="px-8 py-6 space-y-3">
            <Button
              variant="primary"
              size="lg"
              fullWidth
              onClick={hasAuth0 ? handleAuth0Login : handleDemoLogin}
              disabled={loading}
              leftIcon={loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <LogIn className="w-4 h-4" strokeWidth={1.6} />}
            >
              {hasAuth0 ? 'Sign in with Auth0' : 'Demo Login'}
            </Button>
            <p className="text-center text-[11px] font-mono uppercase tracking-[0.10em] text-dim">
              {hasAuth0 ? 'Redirects to your Auth0 account' : 'Instant access · no credentials needed'}
            </p>
          </div>

          <div className="px-8 pb-6 text-center border-t border-line pt-4">
            <p className="text-[11px] text-dim">
              By continuing you agree to Acufy Homes'{' '}
              <span className="underline cursor-pointer hover:text-gold transition-colors">Terms of Use</span> and{' '}
              <span className="underline cursor-pointer hover:text-gold transition-colors">Privacy Policy</span>
            </p>
          </div>
        </div>
      </div>
    </>
  )
}
