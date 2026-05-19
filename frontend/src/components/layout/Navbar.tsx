import { forwardRef, useEffect, useState } from 'react'
import { Link, useRouterState, useNavigate } from '@tanstack/react-router'
import {
  AnimatePresence,
  motion,
  useScroll,
  useMotionValueEvent,
} from 'framer-motion'
import {
  Bell,
  Heart,
  Menu,
  X,
  ChevronDown,
  Sparkles,
} from 'lucide-react'
import { useAuth0 } from '@auth0/auth0-react'

import { Brand } from '../ui/Brand'
import { Button } from '../ui/Button'
import { IconButton } from '../ui/IconButton'
import { ThemeToggle } from '../ui/ThemeToggle'
import { Tooltip } from '../ui/Tooltip'
import { useAuthStore } from '../../store/authStore'
import { useAuthModal } from '../../store/authModalStore'
import { useFeedStore } from '../../store/feedStore'
import { useUIStore } from '../../hooks/useUIStore'
import { cn } from '../../lib/cn'
import {
  mobileMenuItem,
  mobileMenuOverlay,
  mobileMenuStagger,
} from '../../lib/motion'

const hasAuth0 = Boolean(
  import.meta.env.VITE_AUTH0_DOMAIN && import.meta.env.VITE_AUTH0_CLIENT_ID,
)

// Target project nav items — preserved in full. "For You" and "Feed" are
// target-only items that don't exist in the Acufy sample.
const NAV_LINKS = [
  { to: '/buy',             label: 'Buy' },
  { to: '/rent',            label: 'Rent' },
  { to: '/sell',            label: 'Sell' },
  { to: '/mortgage',        label: 'Mortgage' },
  { to: '/agents',          label: 'Agents' },
  { to: '/recommendations', label: 'For You' },
  { to: '/feed',            label: 'Feed' },
]

function isActive(pathname: string, to: string): boolean {
  const path = to.split('?')[0]
  if (path === '/') return pathname === '/'
  return pathname.startsWith(path)
}

export function Navbar() {
  const [scrolled, setScrolled] = useState(false)
  const [accountOpen, setAccountOpen] = useState(false)
  const pathname = useRouterState({ select: (s) => s.location.pathname })
  const { scrollY } = useScroll()
  useMotionValueEvent(scrollY, 'change', (v) => setScrolled(v > 40))

  const user = useAuthStore((s) => s.user)
  const clearAuth = useAuthStore((s) => s.clearAuth)
  const { logout: auth0Logout } = useAuth0()
  const { openModal } = useAuthModal()
  const savedCount = useFeedStore((s) => s.saved.length)
  const notifCount = useUIStore((s) => s.notificationCount)
  const mobileOpen = useUIStore((s) => s.mobileMenuOpen)
  const setMobileOpen = useUIStore((s) => s.setMobileMenuOpen)

  useEffect(() => {
    setMobileOpen(false)
    setAccountOpen(false)
  }, [pathname, setMobileOpen])

  const handleSignOut = () => {
    clearAuth()
    if (hasAuth0) {
      auth0Logout({ logoutParams: { returnTo: window.location.origin } })
    }
    setAccountOpen(false)
  }

  const displayName = user ? (user.full_name || user.username || user.email) : ''
  const initial = displayName?.[0]?.toUpperCase() ?? '?'

  return (
    <>
      <motion.header
        className={cn(
          'sticky top-0 left-0 right-0 z-40 transition-shadow duration-300 ease-out',
          'bg-bg-2 border-b',
          scrolled
            ? 'border-line-warm shadow-[0_2px_24px_rgba(0,0,0,0.10)]'
            : 'border-line',
        )}
      >
        {/* Subtle gold accent line that intensifies on scroll */}
        <div
          aria-hidden
          className={cn(
            'absolute bottom-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-gold/30 to-transparent transition-opacity duration-300',
            scrolled ? 'opacity-100' : 'opacity-40',
          )}
        />

        <nav className="max-w-page mx-auto h-24 px-5 md:px-8 grid grid-cols-[1fr_auto_1fr] items-center gap-6">
          {/* Logo — left column */}
          <div className="justify-self-start">
            <Link to="/" className="flex items-center" aria-label="Acufy home">
              <Brand size="lg" />
            </Link>
          </div>

          {/* Desktop nav links — center column, page-centered */}
          <ul className="hidden lg:flex items-center gap-1 justify-self-center">
            {NAV_LINKS.map((l) => {
              const active = isActive(pathname, l.to)
              return (
                <li key={l.to}>
                  <Link
                    to={l.to as never}
                    className={cn(
                      'relative px-4 py-2 rounded-full text-[13px] font-medium tracking-wide',
                      'inline-flex items-center transition-colors duration-150',
                      active
                        ? 'text-text'
                        : 'text-muted hover:text-text hover:bg-[rgba(180,140,60,0.08)]',
                    )}
                  >
                    {l.label}
                    {active && (
                      <motion.span
                        layoutId="acufy-nav-underline"
                        className="absolute left-3 right-3 -bottom-0.5 h-[2px] bg-gold rounded-full"
                        transition={{ type: 'spring', stiffness: 380, damping: 30 }}
                      />
                    )}
                  </Link>
                </li>
              )
            })}
          </ul>

          {/* Right cluster — right column */}
          <div className="flex items-center gap-1.5 justify-self-end">
            <Tooltip content="AI-powered search" side="bottom">
              <Link
                to="/ai-search"
                aria-label="Open AI search"
                className={cn(
                  'hidden sm:inline-flex items-center gap-2 h-8 px-3.5 rounded-full',
                  'bg-[rgba(200,160,80,0.08)] border border-[rgba(200,160,80,0.3)]',
                  'text-gold text-[11px] font-mono uppercase tracking-[0.12em]',
                  'hover:bg-[rgba(200,160,80,0.16)] hover:border-[rgba(200,160,80,0.5)]',
                  'hover:shadow-[0_0_16px_rgba(200,160,80,0.15)]',
                  'transition-all duration-200',
                )}
              >
                <Sparkles size={12} strokeWidth={1.5} />
                AI Search
              </Link>
            </Tooltip>
            <div className="hidden sm:block w-px h-5 bg-line-warm mx-1 opacity-70" />

            <ThemeToggle />

            {user && (
              <>
                <Tooltip content="Saved homes" side="bottom">
                  <NavIconLink to="/feed" ariaLabel={`Saved homes (${savedCount})`} badge={savedCount}>
                    <Heart size={16} strokeWidth={1.8} />
                  </NavIconLink>
                </Tooltip>
                {notifCount > 0 && (
                  <Tooltip content="Notifications" side="bottom">
                    <NavIconLink to="/feed" ariaLabel={`Notifications (${notifCount})`} badge={notifCount}>
                      <Bell size={16} strokeWidth={1.8} />
                    </NavIconLink>
                  </Tooltip>
                )}
              </>
            )}

            <div className="hidden sm:block w-px h-5 bg-line-warm mx-1 opacity-70" />

            {user ? (
              <div className="relative">
                <button
                  onClick={() => setAccountOpen((v) => !v)}
                  aria-label="Account menu"
                  className={cn(
                    'flex items-center gap-2 px-2 py-1 rounded-full transition-colors duration-150',
                    'hover:bg-[rgba(200,160,80,0.08)]',
                    accountOpen && 'bg-[rgba(200,160,80,0.08)]',
                  )}
                >
                  <span className="w-7 h-7 rounded-full flex items-center justify-center bg-[rgba(200,160,80,0.12)] border border-[rgba(200,160,80,0.35)] text-gold text-[11px] font-mono uppercase font-semibold">
                    {initial}
                  </span>
                  <ChevronDown
                    size={12}
                    strokeWidth={2}
                    className={cn(
                      'text-muted hidden sm:block transition-transform duration-200',
                      accountOpen && 'rotate-180',
                    )}
                  />
                </button>

                <AnimatePresence>
                  {accountOpen && (
                    <>
                      <div className="fixed inset-0 z-40" onClick={() => setAccountOpen(false)} />
                      <motion.div
                        initial={{ opacity: 0, y: -6, scale: 0.97 }}
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        exit={{ opacity: 0, y: -6, scale: 0.97 }}
                        transition={{ duration: 0.15, ease: [0.4, 0, 0.2, 1] }}
                        className="absolute right-0 top-full mt-2 w-56 bg-elevated border border-line-warm rounded-lg shadow-float overflow-hidden z-50"
                      >
                        <div className="px-4 py-3 border-b border-line">
                          <p className="text-[10px] text-dim font-mono uppercase tracking-wider mb-0.5">Signed in as</p>
                          <p className="text-[13px] text-text font-medium truncate">{displayName}</p>
                          {user.email && (
                            <p className="text-[11px] text-muted truncate">{user.email}</p>
                          )}
                        </div>
                        <div className="py-1">
                          <button
                            onClick={handleSignOut}
                            className="block w-full text-left px-4 py-2 text-[13px] text-muted hover:bg-[rgba(200,160,80,0.06)] hover:text-text transition-colors"
                          >
                            Sign Out
                          </button>
                        </div>
                      </motion.div>
                    </>
                  )}
                </AnimatePresence>
              </div>
            ) : (
              <div className="hidden sm:flex items-center gap-2">
                <Button variant="ghost" size="sm" onClick={() => openModal()}>Sign In</Button>
                <Button variant="primary" size="sm" onClick={() => openModal()}>Get Started</Button>
              </div>
            )}

            <IconButton
              ariaLabel="Open menu"
              variant="ghost"
              size="sm"
              className="lg:hidden"
              onClick={() => setMobileOpen(true)}
            >
              <Menu size={20} />
            </IconButton>
          </div>
        </nav>
      </motion.header>

      <MobileMenu open={mobileOpen} onClose={() => setMobileOpen(false)} />
    </>
  )
}

const NavIconLink = forwardRef<
  HTMLAnchorElement,
  { to: string; ariaLabel: string; badge?: number; children: React.ReactNode }
>(function NavIconLink({ to, ariaLabel, badge, children }, ref) {
  return (
    <Link
      ref={ref}
      to={to as never}
      aria-label={ariaLabel}
      className="hidden sm:inline-flex relative w-8 h-8 rounded-full items-center justify-center text-muted hover:text-gold hover:bg-[rgba(200,160,80,0.08)] transition-colors duration-150"
    >
      {children}
      {badge && badge > 0 ? <CountBadge value={badge} /> : null}
    </Link>
  )
})

function CountBadge({ value }: { value: number }) {
  return (
    <span className="absolute -top-0.5 -right-0.5 min-w-[15px] h-[15px] px-1 rounded-full bg-gold text-bg text-[9px] font-mono font-bold flex items-center justify-center shadow-sm">
      {value > 99 ? '99+' : value}
    </span>
  )
}

function MobileMenu({ open, onClose }: { open: boolean; onClose: () => void }) {
  const user = useAuthStore((s) => s.user)
  const clearAuth = useAuthStore((s) => s.clearAuth)
  const { openModal } = useAuthModal()
  const { logout: auth0Logout } = useAuth0()
  const navigate = useNavigate()

  const handleSignOut = () => {
    clearAuth()
    if (hasAuth0) {
      auth0Logout({ logoutParams: { returnTo: window.location.origin } })
    }
    onClose()
  }

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          variants={mobileMenuOverlay}
          initial="hidden"
          animate="visible"
          exit="exit"
          className="fixed inset-0 z-50 bg-bg lg:hidden"
        >
          <div className="flex items-center justify-between h-24 px-5 border-b border-line">
            <Link to="/" onClick={onClose} className="flex items-center" aria-label="Acufy home">
              <Brand size="lg" />
            </Link>
            <div className="flex items-center gap-1">
              <ThemeToggle />
              <IconButton ariaLabel="Close menu" onClick={onClose}>
                <X size={20} />
              </IconButton>
            </div>
          </div>
          <motion.ul
            variants={mobileMenuStagger}
            initial="hidden"
            animate="visible"
            className="px-5 py-6 space-y-1"
          >
            {NAV_LINKS.map((l) => (
              <motion.li key={l.to} variants={mobileMenuItem}>
                <Link
                  to={l.to as never}
                  onClick={onClose}
                  className="block py-3 text-h3 font-display text-text hover:text-gold transition-colors"
                >
                  {l.label}
                </Link>
              </motion.li>
            ))}
            <motion.li variants={mobileMenuItem}>
              <Link
                to="/ai-search"
                onClick={onClose}
                className="flex items-center gap-2 py-3 text-h3 font-display text-gold hover:text-gold-light transition-colors"
              >
                <Sparkles size={20} strokeWidth={1.6} />
                AI Search
              </Link>
            </motion.li>
          </motion.ul>
          <div className="px-5 mt-4 space-y-3">
            {user ? (
              <>
                <Button
                  fullWidth
                  variant="secondary"
                  onClick={() => { onClose(); navigate({ to: '/' }) }}
                >
                  My Dashboard
                </Button>
                <Button fullWidth variant="ghost" onClick={handleSignOut}>
                  Sign Out
                </Button>
              </>
            ) : (
              <>
                <Button
                  fullWidth
                  variant="primary"
                  onClick={() => { onClose(); openModal() }}
                >
                  Get Started
                </Button>
                <Button
                  fullWidth
                  variant="ghost"
                  onClick={() => { onClose(); openModal() }}
                >
                  Sign In
                </Button>
              </>
            )}
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
