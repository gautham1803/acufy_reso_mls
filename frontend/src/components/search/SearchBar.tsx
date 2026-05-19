import { useState, useEffect, useRef } from 'react'
import { Search, X, MapPin } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { searchApi } from '../../api/client'
import { cn } from '../../lib/cn'

interface Props {
  value?: string
  onSearch: (query: string) => void
  placeholder?: string
  className?: string
  size?: 'sm' | 'lg'
}

export function SearchBar({ value = '', onSearch, placeholder = 'City, address, neighborhood, or ZIP', className, size = 'sm' }: Props) {
  const [input, setInput] = useState(value)
  const [open, setOpen]   = useState(false)
  const ref = useRef<HTMLDivElement>(null)
  const lastSubmitted = useRef(value)

  useEffect(() => {
    setInput(value)
    lastSubmitted.current = value
  }, [value])

  const { data: suggestions = [] } = useQuery({
    queryKey: ['autocomplete', input],
    queryFn: () => searchApi.autocomplete(input),
    enabled: input.length >= 2,
    staleTime: 10_000,
  })

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false)
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    lastSubmitted.current = input
    setOpen(false)
    onSearch(input)
  }

  const handleBlur = () => {
    if (input !== lastSubmitted.current) {
      lastSubmitted.current = input
      onSearch(input)
    }
  }

  const handleSelect = (item: string) => {
    setInput(item)
    lastSubmitted.current = item
    setOpen(false)
    onSearch(item)
  }

  const isLg = size === 'lg'

  return (
    <div ref={ref} className={cn('relative', className)}>
      <form onSubmit={handleSubmit}>
        <div className={cn(
          'flex items-center bg-card border border-line rounded-full overflow-hidden',
          'focus-within:border-line-warm focus-within:shadow-[0_0_0_3px_rgba(200,160,80,0.10)] transition-all',
          isLg && 'shadow-card rounded-full',
        )}>
          <Search className={cn(
            'shrink-0 text-muted ml-4',
            isLg ? 'w-5 h-5' : 'w-4 h-4',
          )} strokeWidth={1.6} />
          <input
            type="text"
            value={input}
            onChange={(e) => { setInput(e.target.value); setOpen(true) }}
            onFocus={() => input.length >= 2 && setOpen(true)}
            onBlur={handleBlur}
            placeholder={placeholder}
            className={cn(
              'flex-1 px-3 bg-transparent outline-none text-text placeholder:text-dim',
              isLg ? 'py-4 text-base' : 'py-2.5 text-sm',
            )}
          />
          {input && (
            <button
              type="button"
              onClick={() => { setInput(''); onSearch('') }}
              aria-label="Clear search"
              className="mr-2 p-1 rounded-full text-muted hover:text-gold hover:bg-gold-glow transition-colors"
            >
              <X className="w-3.5 h-3.5" strokeWidth={1.6} />
            </button>
          )}
          {isLg && (
            <button
              type="submit"
              className="shrink-0 bg-gold hover:bg-gold-light text-bg font-mono uppercase tracking-[0.10em] text-[12px] transition-colors flex items-center gap-2 px-6 py-3.5 m-1 rounded-full"
            >
              <Search className="w-4 h-4 shrink-0" strokeWidth={1.8} />
              Search
            </button>
          )}
        </div>
      </form>

      {/* Dropdown */}
      {open && suggestions.length > 0 && (
        <ul className="absolute top-full left-0 right-0 z-50 mt-2 bg-elevated border border-line-warm rounded-lg shadow-float overflow-hidden">
          <li className="px-4 py-2 text-[10px] font-mono uppercase tracking-[0.14em] text-dim bg-bg-2">
            Suggestions
          </li>
          {suggestions.map((item, i) => (
            <li
              key={i}
              onClick={() => handleSelect(item)}
              className="flex items-center gap-3 px-4 py-3 text-sm text-text hover:bg-gold-glow cursor-pointer border-b border-line last:border-0 transition-colors"
            >
              <div className="w-7 h-7 bg-gold-glow border border-line-warm rounded-md flex items-center justify-center shrink-0">
                <MapPin className="w-3.5 h-3.5 text-gold" strokeWidth={1.6} />
              </div>
              <span>{item}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
