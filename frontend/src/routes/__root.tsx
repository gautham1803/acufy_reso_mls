import { createRootRoute, Outlet, Link, useRouterState } from '@tanstack/react-router'
import { Bot } from 'lucide-react'
import { useEffect } from 'react'
import { useAuth0 } from '@auth0/auth0-react'
import { Navbar } from '../components/layout/Navbar'
import { Footer } from '../components/layout/Footer'
import { AuthModal } from '../components/auth/AuthModal'
import { useAuthStore } from '../store/authStore'
import { TooltipProvider } from '../components/ui/Tooltip'
import { ToastViewport } from '../components/ui/Toast'

const hasAuth0 = Boolean(
  import.meta.env.VITE_AUTH0_DOMAIN && import.meta.env.VITE_AUTH0_CLIENT_ID
)

function Auth0Sync() {
  const { isAuthenticated, isLoading, user: auth0User, getAccessTokenSilently } = useAuth0()
  const { user, setAuth, clearAuth } = useAuthStore()

  useEffect(() => {
    if (!hasAuth0 || isLoading) return

    if (isAuthenticated && auth0User && !user) {
      getAccessTokenSilently()
        .then((token) => {
          setAuth(
            {
              id: 0,
              email: auth0User.email ?? '',
              username: auth0User.nickname ?? auth0User.email?.split('@')[0] ?? '',
              full_name: auth0User.name ?? auth0User.email ?? '',
            },
            token
          )
        })
        .catch(console.error)
    } else if (!isAuthenticated && !isLoading && user) {
      clearAuth()
    }
  }, [isAuthenticated, isLoading, auth0User, user])

  return null
}

function FloatingAIButton() {
  const router = useRouterState()
  if (router.location.pathname === '/ai-search') return null
  return (
    <Link
      to="/ai-search"
      className="fixed bottom-6 right-6 z-50 inline-flex items-center gap-2 h-11 pl-4 pr-5 rounded-full font-mono text-[11px] uppercase tracking-[0.12em] bg-gold text-bg hover:bg-gold-light hover:shadow-gold transition-all duration-300 ease-smooth"
    >
      <Bot className="w-4 h-4" strokeWidth={1.8} />
      <span>AI Search</span>
    </Link>
  )
}

export const Route = createRootRoute({
  component: () => (
    <TooltipProvider>
      <div className="min-h-screen flex flex-col">
        <Auth0Sync />
        <Navbar />
        <main className="flex-1 flex flex-col">
          <Outlet />
        </main>
        <Footer />
        <FloatingAIButton />
        <AuthModal />
        <ToastViewport />
      </div>
    </TooltipProvider>
  ),
})
