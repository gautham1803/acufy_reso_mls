import { Link } from '@tanstack/react-router'
import { Brand } from '../ui/Brand'

const FOOTER_PLATFORM: Array<{ label: string; to: string }> = [
  { label: 'Buy',              to: '/buy' },
  { label: 'Rent',             to: '/rent' },
  { label: 'Sell',             to: '/sell' },
  { label: 'New Construction', to: '/buy' },
  { label: 'Open Houses',      to: '/buy' },
  { label: 'Find an Agent',    to: '/agents' },
  { label: 'For You',          to: '/recommendations' },
  { label: 'Feed',             to: '/feed' },
]

const FOOTER_TOOLS: Array<{ label: string; to: string }> = [
  { label: 'AI Search',          to: '/ai-search' },
  { label: 'Mortgage Calculator', to: '/mortgage' },
  { label: 'Home Value Tool',    to: '/sell' },
  { label: 'Market Reports',     to: '/recommendations' },
  { label: 'Saved Homes',        to: '/feed' },
]

const FOOTER_COMPANY = ['About', 'Careers', 'Blog', 'Contact', 'Privacy Policy', 'Terms of Use', 'Do Not Sell My Info', 'Sitemap', 'Mobile Apps']

export function Footer() {
  return (
    <footer className="border-t border-line bg-bg-2 mt-auto">
      <div className="max-w-page mx-auto px-4 sm:px-6 lg:px-12 py-16 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-10">
        <div>
          <div className="mb-5">
            <Link to="/" aria-label="Acufy home" className="inline-block">
              <Brand size="xl" />
            </Link>
          </div>
          <p className="text-sm text-muted leading-relaxed max-w-xs">
            The modern way to find your home. Curated US listings, real-time market data, and verified agent connections.
          </p>
        </div>

        <div>
          <p className="text-[10px] font-mono uppercase tracking-[0.16em] text-gold mb-4">Platform</p>
          <ul className="space-y-2.5">
            {FOOTER_PLATFORM.map((i) => (
              <li key={i.label}>
                <Link to={i.to as never} className="text-sm text-muted hover:text-gold transition-colors">
                  {i.label}
                </Link>
              </li>
            ))}
          </ul>
        </div>

        <div>
          <p className="text-[10px] font-mono uppercase tracking-[0.16em] text-gold mb-4">Tools</p>
          <ul className="space-y-2.5">
            {FOOTER_TOOLS.map((i) => (
              <li key={i.label}>
                <Link to={i.to as never} className="text-sm text-muted hover:text-gold transition-colors">
                  {i.label}
                </Link>
              </li>
            ))}
          </ul>
        </div>

        <div>
          <p className="text-[10px] font-mono uppercase tracking-[0.16em] text-gold mb-4">Company</p>
          <ul className="space-y-2.5">
            {FOOTER_COMPANY.map((i) => (
              <li key={i}>
                <a href="#" className="text-sm text-muted hover:text-gold transition-colors">{i}</a>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="border-t border-line">
        <div className="max-w-page mx-auto px-4 sm:px-6 lg:px-12 py-5 flex flex-col sm:flex-row items-center justify-between gap-3">
          <p className="text-[11px] font-mono uppercase tracking-[0.12em] text-dim">
            © 2026 Acufy Inc. · All listings verified
          </p>
          <div className="flex items-center gap-4 text-[11px] font-mono uppercase tracking-[0.12em] text-dim">
            <span className="flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-green-light animate-pulse" />
              Live data
            </span>
            <span>iOS</span>
            <span>Android</span>
          </div>
        </div>
      </div>
    </footer>
  )
}
