import { create } from 'zustand'
import type { SearchFilters } from '../types'

interface SearchStore {
  buyFilters: SearchFilters
  setBuyFilters: (filters: Partial<SearchFilters>) => void
  resetBuyFilters: () => void
  rentFilters: SearchFilters
  setRentFilters: (filters: Partial<SearchFilters>) => void
  resetRentFilters: () => void
  view: 'grid' | 'list' | 'table' | 'map'
  setView: (view: 'grid' | 'list' | 'table' | 'map') => void
}

const defaultBuyFilters: SearchFilters = {
  sort: 'recommended',
  page: 1,
  page_size: 20,
}

const defaultRentFilters: SearchFilters = {
  sort: 'recommended',
  page: 1,
  page_size: 20,
}

export const useSearchStore = create<SearchStore>((set) => ({
  buyFilters: defaultBuyFilters,
  setBuyFilters: (partial) =>
    set((s) => ({
      buyFilters: {
        ...s.buyFilters,
        ...partial,
        ...(partial.page === undefined ? { page: 1 } : {}),
      },
    })),
  resetBuyFilters: () => set({ buyFilters: defaultBuyFilters }),

  rentFilters: defaultRentFilters,
  setRentFilters: (partial) =>
    set((s) => ({
      rentFilters: {
        ...s.rentFilters,
        ...partial,
        ...(partial.page === undefined ? { page: 1 } : {}),
      },
    })),
  resetRentFilters: () => set({ rentFilters: defaultRentFilters }),

  view: 'grid',
  setView: (view) => set({ view }),
}))
