import { useThemeStore } from '../../hooks/useThemeStore'
import { cn } from '../../lib/cn'

interface Props {
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl' | '2xl'
  className?: string
}

const HEIGHTS: Record<NonNullable<Props['size']>, string> = {
  xs:  'h-6',     // 24px
  sm:  'h-8',     // 32px
  md:  'h-12',    // 48px
  lg:  'h-20',    // 80px  — Navbar default (in h-24 / 96px navbar, 8px each side)
  xl:  'h-32',    // 128px — Footer
  '2xl': 'h-40',  // 160px — Hero
}

export function Brand({ size = 'md', className }: Props) {
  const theme = useThemeStore((s) => s.theme)
  const src = theme === 'dark' ? '/logo/dark.png' : '/logo/light.png'

  return (
    <img
      src={src}
      alt="Acufy"
      className={cn('w-auto object-contain select-none transition-opacity duration-300', HEIGHTS[size], className)}
      draggable={false}
    />
  )
}
