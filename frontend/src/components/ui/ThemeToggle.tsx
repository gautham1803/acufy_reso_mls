import { useEffect, useRef, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Sun, Moon } from 'lucide-react'
import { useThemeStore } from '../../hooks/useThemeStore'
import { cn } from '../../lib/cn'

export function ThemeToggle({ className }: { className?: string }) {
  const theme = useThemeStore((s) => s.theme)
  const toggle = useThemeStore((s) => s.toggle)
  const [mounted, setMounted] = useState(false)
  const btnRef = useRef<HTMLButtonElement>(null)
  useEffect(() => setMounted(true), [])

  const handleClick = () => {
    // Capture the click origin so the wipe radiates from the button
    const html = document.documentElement
    const rect = btnRef.current?.getBoundingClientRect()
    if (rect) {
      const x = rect.left + rect.width / 2
      const y = rect.top + rect.height / 2
      const xPct = (x / window.innerWidth) * 100
      const yPct = (y / window.innerHeight) * 100
      html.style.setProperty('--switch-x', `${xPct}%`)
      html.style.setProperty('--switch-y', `${yPct}%`)
    }
    html.classList.add('theme-switching')
    toggle()
    window.setTimeout(() => html.classList.remove('theme-switching'), 650)
  }

  return (
    <button
      ref={btnRef}
      onClick={handleClick}
      aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`}
      className={cn(
        'relative w-10 h-10 rounded-full inline-flex items-center justify-center',
        'text-muted hover:text-gold transition-colors',
        'hover:bg-[rgba(200,160,80,0.10)]',
        className,
      )}
    >
      {mounted && (
        <AnimatePresence mode="wait" initial={false}>
          <motion.span
            key={theme}
            initial={{ rotate: -90, opacity: 0, scale: 0.6 }}
            animate={{ rotate: 0, opacity: 1, scale: 1 }}
            exit={{ rotate: 90, opacity: 0, scale: 0.6 }}
            transition={{ duration: 0.25, ease: [0.4, 0, 0.2, 1] }}
            className="inline-flex"
          >
            {theme === 'dark' ? <Moon size={18} strokeWidth={1.6} /> : <Sun size={19} strokeWidth={1.6} />}
          </motion.span>
        </AnimatePresence>
      )}
    </button>
  )
}
