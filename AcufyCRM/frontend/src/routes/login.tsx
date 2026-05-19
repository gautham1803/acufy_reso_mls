import { createFileRoute } from '@tanstack/react-router'
import { useNavigate } from '@tanstack/react-router'
import React from 'react'
import { useAuth0 } from '@auth0/auth0-react'

export const Route = createFileRoute('/login')({
  component: LoginPage,
})

function LoginPage() {
  const navigate = useNavigate()
  const [isLoading, setIsLoading] = React.useState(false)
  const hasAuth0 = Boolean(
    import.meta.env.VITE_AUTH0_DOMAIN && import.meta.env.VITE_AUTH0_CLIENT_ID && import.meta.env.VITE_AUTH0_AUDIENCE,
  )
  const { loginWithRedirect } = useAuth0()

  const handleQuickLogin = async () => {
    setIsLoading(true)
    // Development fallback
    localStorage.setItem('auth_token', 'quick-login-token')
    navigate({ to: '/dashboard' })
  }

  const handleAuth0Login = async () => {
    setIsLoading(true)
    try {
      await loginWithRedirect()
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-bg-primary to-bg-secondary">
      <div className="bg-bg-secondary rounded-2xl shadow-2xl p-10 w-full max-w-md flex flex-col items-center gap-8 border border-bg-tertiary">
        {/* Logo / Brand */}
        <div className="flex flex-col items-center gap-2">
          <div className="w-14 h-14 rounded-2xl bg-accent-primary flex items-center justify-center">
            <span className="text-white text-2xl font-bold">A</span>
          </div>
          <h1 className="text-2xl font-bold text-text-primary">Acufy CRM</h1>
          <p className="text-text-secondary text-sm">Agentic AI-powered CRM</p>
        </div>

        {/* Sign in button */}
        <button
          onClick={hasAuth0 ? handleAuth0Login : handleQuickLogin}
          disabled={isLoading}
          className="w-full py-3 px-6 bg-accent-primary hover:brightness-110 disabled:opacity-50 text-white font-semibold rounded-lg transition-all duration-200 shadow-sm"
        >
          {isLoading ? 'Logging in…' : hasAuth0 ? 'Sign in with Auth0' : 'Quick Login (Dev Mode)'}
        </button>

        <p className="text-xs text-text-muted text-center">
          {hasAuth0 ? 'Sign in with your Auth0 account to continue.' : 'Development mode: Quick login enabled'}
        </p>
      </div>
    </div>
  )
}
