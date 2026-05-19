/**
 * Acufy Navbar — ported to React Router v6.
 *
 * IMPORTANT FOR THE PORT:
 *
 * 1. The `NAV_LINKS` list below uses Acufy's sample routes (Buy / Rent / Sell
 *    / Mortgage / Agents / Market). The target project will have its OWN nav
 *    items — keep ALL of them and re-map their `to` paths to the target's
 *    actual routes. Do not drop any of the target project's nav items just
 *    because they aren't in this sample.
 *
 * 2. The right cluster has slots for: AI Search, Theme, Favorites, Saved
 *    Searches, Notifications, Avatar. If the target doesn't have one of
 *    these features (e.g. no AI Search), remove that slot. If the target
 *    has EXTRA features (cart, chat, locale switcher), add new slots using
 *    the same `<Tooltip>` + `<NavIconLink>` pattern shown below.
 *
 * 3. `useAuthStore` reads from the included Zustand store. If the target
 *    project has its own auth context, swap this import for the project's
 *    own `useAuth()` / `useUser()` hook.
 *
 * 4. `useUIStore` is optional — only used to show badge counts. If the
 *    target has its own count source, use that instead.
 */

import { forwardRef, useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import {
  AnimatePresence,
  motion,
  useScroll,
  useMotionValueEvent,
} from "framer-motion";
import {
  Bell,
  Heart,
  Bookmark,
  Menu,
  X,
  User,
  ChevronDown,
  Sparkles,
} from "lucide-react";

import { Button } from "../ui/Button";
import { IconButton } from "../ui/IconButton";
import { ThemeToggle } from "../ui/ThemeToggle";
import { Tooltip } from "../ui/Tooltip";
import { useAuthStore } from "../../hooks/useAuthStore";
import { useUIStore } from "../../hooks/useUIStore";
import { cn } from "../../lib/cn";
import {
  mobileMenuItem,
  mobileMenuOverlay,
  mobileMenuStagger,
} from "../../lib/motion";

// ─── ADAPT THESE FOR THE TARGET PROJECT ────────────────────────────────
const NAV_LINKS = [
  { to: "/search?listing_type=sale", label: "Buy" },
  { to: "/search?listing_type=rent", label: "Rent" },
  { to: "/sell",                     label: "Sell" },
  { to: "/mortgage",                 label: "Mortgage" },
  { to: "/agents",                   label: "Agents" },
  { to: "/market",                   label: "Market" },
];

const BRAND_NAME = "Acufy"; // change to the target project's brand name
// ───────────────────────────────────────────────────────────────────────

interface NavbarProps {
  /** Optional override: pass a callback if AI Search opens something app-specific. */
  onOpenAISearch?: () => void;
  /** Hide the AI Search button if the target has no equivalent feature. */
  showAISearch?: boolean;
}

export function Navbar({ onOpenAISearch, showAISearch = true }: NavbarProps = {}) {
  const [scrolled, setScrolled] = useState(false);
  const [accountOpen, setAccountOpen] = useState(false);
  const location = useLocation();
  const pathname = location.pathname;
  const { scrollY } = useScroll();
  useMotionValueEvent(scrollY, "change", (v) => setScrolled(v > 40));

  const user = useAuthStore((s) => s.user);
  const signOut = useAuthStore((s) => s.signOut);
  const notifCount = useUIStore((s) => s.notificationCount);
  const savedCount = useUIStore((s) => s.savedHomesCount);
  const mobileOpen = useUIStore((s) => s.mobileMenuOpen);
  const setMobileOpen = useUIStore((s) => s.setMobileMenuOpen);

  useEffect(() => {
    setMobileOpen(false);
    setAccountOpen(false);
  }, [pathname, setMobileOpen]);

  return (
    <>
      <motion.header
        className={cn(
          "fixed top-0 left-0 right-0 z-40 transition-all duration-300 ease-out",
          scrolled
            ? "bg-glass backdrop-blur-xl border-b border-line-warm shadow-[0_1px_20px_rgba(0,0,0,0.3)]"
            : "bg-transparent",
        )}
      >
        <nav className="max-w-page mx-auto h-16 px-5 md:px-8 flex items-center gap-4">
          {/* Logo */}
          <Link
            to="/"
            className="flex items-baseline gap-1 font-display tracking-tight text-text shrink-0 mr-2"
          >
            <span className="text-[26px] leading-none font-medium">{BRAND_NAME}</span>
            <span className="w-1.5 h-1.5 bg-gold rounded-full self-end mb-[5px]" />
          </Link>

          {/* Desktop nav links (centered) */}
          <ul className="hidden lg:flex items-center gap-1 flex-1 justify-center">
            {NAV_LINKS.map((l) => {
              const active = isActive(pathname, l.to);
              return (
                <li key={l.to}>
                  <Link
                    to={l.to}
                    className={cn(
                      "relative px-3 py-1.5 rounded-md text-[13px] font-medium tracking-wide",
                      "inline-flex items-center transition-colors duration-150",
                      active
                        ? "text-text"
                        : "text-muted hover:text-text hover:bg-[rgba(255,255,255,0.04)]",
                    )}
                  >
                    {l.label}
                    {active && (
                      <motion.span
                        layoutId="acufy-nav-underline"
                        className="absolute left-2 right-2 -bottom-0.5 h-[1.5px] bg-gold rounded-full"
                        transition={{ type: "spring", stiffness: 380, damping: 30 }}
                      />
                    )}
                  </Link>
                </li>
              );
            })}
          </ul>

          {/* Right cluster */}
          <div className="flex items-center gap-1.5 shrink-0 ml-auto lg:ml-0">
            {showAISearch && (
              <>
                <Tooltip content="AI-powered search" side="bottom">
                  <button
                    onClick={onOpenAISearch}
                    aria-label="Open AI search"
                    className={cn(
                      "hidden sm:inline-flex items-center gap-2 h-8 px-3.5 rounded-full",
                      "bg-[rgba(200,160,80,0.08)] border border-[rgba(200,160,80,0.3)]",
                      "text-gold text-[11px] font-mono uppercase tracking-[0.12em]",
                      "hover:bg-[rgba(200,160,80,0.16)] hover:border-[rgba(200,160,80,0.5)]",
                      "hover:shadow-[0_0_16px_rgba(200,160,80,0.15)]",
                      "transition-all duration-200",
                    )}
                  >
                    <Sparkles size={12} strokeWidth={1.5} />
                    AI Search
                  </button>
                </Tooltip>
                <div className="hidden sm:block w-px h-5 bg-line-warm mx-1 opacity-70" />
              </>
            )}

            <ThemeToggle />

            {user && (
              <>
                <Tooltip content="Saved homes" side="bottom">
                  <NavIconLink to="/dashboard/favorites" ariaLabel={`Saved homes (${savedCount})`} badge={savedCount}>
                    <Heart size={16} strokeWidth={1.8} />
                  </NavIconLink>
                </Tooltip>
                <Tooltip content="Saved searches" side="bottom">
                  <NavIconLink to="/dashboard/searches" ariaLabel="Saved searches">
                    <Bookmark size={16} strokeWidth={1.8} />
                  </NavIconLink>
                </Tooltip>
                <Tooltip content="Notifications" side="bottom">
                  <NavIconLink to="/dashboard/notifications" ariaLabel={`Notifications (${notifCount})`} badge={notifCount}>
                    <Bell size={16} strokeWidth={1.8} />
                  </NavIconLink>
                </Tooltip>
              </>
            )}

            <div className="hidden sm:block w-px h-5 bg-line-warm mx-1 opacity-70" />

            {user ? (
              <div className="relative">
                <button
                  onClick={() => setAccountOpen((v) => !v)}
                  aria-label="Account menu"
                  className={cn(
                    "flex items-center gap-2 px-2 py-1 rounded-full transition-colors duration-150",
                    "hover:bg-[rgba(200,160,80,0.08)]",
                    accountOpen && "bg-[rgba(200,160,80,0.08)]",
                  )}
                >
                  <span className="w-7 h-7 rounded-full flex items-center justify-center bg-[rgba(200,160,80,0.12)] border border-[rgba(200,160,80,0.35)] text-gold text-[11px] font-mono uppercase font-semibold">
                    {user.name?.[0] ?? user.email[0]}
                  </span>
                  <ChevronDown
                    size={12}
                    strokeWidth={2}
                    className={cn(
                      "text-muted hidden sm:block transition-transform duration-200",
                      accountOpen && "rotate-180",
                    )}
                  />
                </button>

                <AnimatePresence>
                  {accountOpen && (
                    <motion.div
                      initial={{ opacity: 0, y: -6, scale: 0.97 }}
                      animate={{ opacity: 1, y: 0, scale: 1 }}
                      exit={{ opacity: 0, y: -6, scale: 0.97 }}
                      transition={{ duration: 0.15, ease: [0.4, 0, 0.2, 1] }}
                      className="absolute right-0 top-full mt-2 w-56 bg-elevated border border-line-warm rounded-lg shadow-float overflow-hidden"
                      onMouseLeave={() => setAccountOpen(false)}
                    >
                      <div className="px-4 py-3 border-b border-line">
                        <p className="text-[10px] text-dim font-mono uppercase tracking-wider mb-0.5">Signed in as</p>
                        <p className="text-[13px] text-text font-medium truncate">{user.name ?? user.email}</p>
                        <p className="text-[11px] text-muted truncate">{user.email}</p>
                      </div>
                      <div className="py-1">
                        <DropdownLink to="/dashboard">Dashboard</DropdownLink>
                        <DropdownLink to="/dashboard/favorites">Saved Homes</DropdownLink>
                        <DropdownLink to="/dashboard/searches">Saved Searches</DropdownLink>
                        <DropdownLink to="/dashboard/tours">Tours</DropdownLink>
                        <DropdownLink to="/dashboard/settings">Settings</DropdownLink>
                      </div>
                      <div className="border-t border-line py-1">
                        <button
                          onClick={() => { signOut(); setAccountOpen(false); }}
                          className="block w-full text-left px-4 py-2 text-[13px] text-muted hover:bg-[rgba(200,160,80,0.06)] hover:text-text transition-colors"
                        >
                          Sign Out
                        </button>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            ) : (
              <div className="hidden sm:flex items-center gap-2">
                <Link to="/sign-in">
                  <Button variant="ghost" size="sm">Sign In</Button>
                </Link>
                <Link to="/sign-in">
                  <Button variant="primary" size="sm">Get Started</Button>
                </Link>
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
  );
}

const NavIconLink = forwardRef<
  HTMLAnchorElement,
  { to: string; ariaLabel: string; badge?: number; children: React.ReactNode }
>(function NavIconLink({ to, ariaLabel, badge, children }, ref) {
  return (
    <Link
      ref={ref}
      to={to}
      aria-label={ariaLabel}
      className="hidden sm:inline-flex relative w-8 h-8 rounded-full items-center justify-center text-muted hover:text-gold hover:bg-[rgba(200,160,80,0.08)] transition-colors duration-150"
    >
      {children}
      {badge && badge > 0 ? <CountBadge value={badge} /> : null}
    </Link>
  );
});

function CountBadge({ value }: { value: number }) {
  return (
    <span className="absolute -top-0.5 -right-0.5 min-w-[15px] h-[15px] px-1 rounded-full bg-gold text-bg text-[9px] font-mono font-bold flex items-center justify-center shadow-sm">
      {value > 99 ? "99+" : value}
    </span>
  );
}

function DropdownLink({ to, children }: { to: string; children: React.ReactNode }) {
  return (
    <Link
      to={to}
      className="flex items-center px-4 py-2 text-[13px] text-muted hover:bg-[rgba(200,160,80,0.06)] hover:text-text transition-colors"
    >
      {children}
    </Link>
  );
}

function isActive(pathname: string, to: string): boolean {
  const path = to.split("?")[0];
  if (path === "/") return pathname === "/";
  return pathname.startsWith(path);
}

function MobileMenu({ open, onClose }: { open: boolean; onClose: () => void }) {
  const user = useAuthStore((s) => s.user);
  const signOut = useAuthStore((s) => s.signOut);
  const navigate = useNavigate();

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
          <div className="flex items-center justify-between h-16 px-5 border-b border-line">
            <Link to="/" onClick={onClose} className="flex items-baseline gap-1 font-display text-[26px]">
              {BRAND_NAME}
              <span className="w-1.5 h-1.5 bg-gold rounded-full self-end mb-[5px] inline-block" />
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
                  to={l.to}
                  onClick={onClose}
                  className="block py-3 text-h3 font-display text-text hover:text-gold transition-colors"
                >
                  {l.label}
                </Link>
              </motion.li>
            ))}
          </motion.ul>
          <div className="px-5 mt-4 space-y-3">
            {user ? (
              <>
                <Button
                  fullWidth
                  variant="secondary"
                  onClick={() => { onClose(); navigate("/dashboard"); }}
                  leftIcon={<User size={16} />}
                >
                  My Dashboard
                </Button>
                <Button fullWidth variant="ghost" onClick={() => { signOut(); onClose(); }}>
                  Sign Out
                </Button>
              </>
            ) : (
              <>
                <Button
                  fullWidth
                  variant="primary"
                  onClick={() => { onClose(); navigate("/sign-in"); }}
                >
                  Get Started
                </Button>
                <Button
                  fullWidth
                  variant="ghost"
                  onClick={() => { onClose(); navigate("/sign-in"); }}
                >
                  Sign In
                </Button>
              </>
            )}
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
