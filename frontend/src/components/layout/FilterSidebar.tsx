import { useState, type ReactNode } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { SlidersHorizontal, X } from 'lucide-react'
import { cn } from '../../lib/cn'

export interface FilterSection {
  id: string
  label: string
  icon?: any  // kept for backwards compatibility, no longer rendered
  hint?: string
  content: ReactNode
}

interface Props {
  sections: FilterSection[]
  activeCount?: number
  onClearAll?: () => void
  defaultOpen?: boolean
  header?: ReactNode
}

export function FilterSidebar({
  sections, activeCount = 0, onClearAll, defaultOpen = false, header,
}: Props) {
  const [open, setOpen] = useState(defaultOpen)

  return (
    <div className="relative shrink-0 flex">
      {/* Slim rail with one button */}
      <div className={cn(
        'w-12 h-full flex flex-col items-center py-4 z-20',
        'bg-card border-r border-line shrink-0',
      )}>
        <button
          onClick={() => setOpen((v) => !v)}
          aria-label={open ? 'Close filters' : 'Open filters'}
          title={open ? 'Close filters' : 'Open filters'}
          className={cn(
            'relative w-10 h-10 rounded-full flex items-center justify-center transition-colors',
            open
              ? 'bg-gold text-bg'
              : 'text-muted hover:text-gold hover:bg-gold-glow border border-line-warm',
          )}
        >
          <SlidersHorizontal className="w-4 h-4" strokeWidth={1.6} />
          {!open && activeCount > 0 && (
            <span className="absolute -top-1 -right-1 min-w-[18px] h-[18px] px-1 rounded-full bg-gold text-bg text-[10px] font-mono font-bold flex items-center justify-center border-2 border-card">
              {activeCount}
            </span>
          )}
        </button>
      </div>

      {/* Sliding panel */}
      <AnimatePresence initial={false}>
        {open && (
          <motion.aside
            initial={{ width: 0, opacity: 0 }}
            animate={{ width: 320, opacity: 1 }}
            exit={{ width: 0, opacity: 0 }}
            transition={{ duration: 0.25, ease: [0.4, 0, 0.2, 1] }}
            className="w-80 h-full overflow-hidden bg-card border-r border-line z-10 shrink-0"
          >
            <div className="h-full flex flex-col">
              <div className="px-5 pt-5 pb-3 flex items-center justify-between border-b border-line shrink-0">
                <div className="flex items-center gap-2">
                  <SlidersHorizontal className="w-4 h-4 text-gold" strokeWidth={1.6} />
                  <p className="text-label !text-text">Filters</p>
                  {activeCount > 0 && (
                    <span className="text-[10px] font-mono uppercase tracking-[0.10em] bg-gold-glow border border-line-warm text-gold px-2 py-0.5 rounded-full">
                      {activeCount} active
                    </span>
                  )}
                </div>
                <button
                  onClick={() => setOpen(false)}
                  aria-label="Close filters"
                  className="text-muted hover:text-gold transition-colors"
                >
                  <X className="w-4 h-4" strokeWidth={1.6} />
                </button>
              </div>

              {header && (
                <div className="px-5 py-3 border-b border-line shrink-0">{header}</div>
              )}

              <div className="flex-1 overflow-y-auto px-5 py-4 space-y-6">
                {sections.map((s) => (
                  <section key={s.id}>
                    <header className="flex items-center justify-between mb-3">
                      <span className="text-[11px] font-mono uppercase tracking-[0.14em] text-text">
                        {s.label}
                      </span>
                      {s.hint && (
                        <span className="text-[10px] font-mono uppercase tracking-[0.10em] text-dim">
                          {s.hint}
                        </span>
                      )}
                    </header>
                    <div>{s.content}</div>
                  </section>
                ))}
              </div>

              {onClearAll && activeCount > 0 && (
                <div className="px-5 py-3 border-t border-line shrink-0">
                  <button
                    onClick={onClearAll}
                    className="w-full text-[11px] font-mono uppercase tracking-[0.12em] text-muted hover:text-red-light flex items-center justify-center gap-1.5 py-2 rounded-md border border-line hover:border-line-warm transition-colors"
                  >
                    <X className="w-3.5 h-3.5" strokeWidth={1.6} />
                    Clear all filters
                  </button>
                </div>
              )}
            </div>
          </motion.aside>
        )}
      </AnimatePresence>
    </div>
  )
}
