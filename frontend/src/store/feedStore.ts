import { create } from 'zustand'
import { persist } from 'zustand/middleware'

export interface FeedListing {
  id: number
  address: string
  city: string
  state: string
  price: number
  beds: number
  baths: number
  sqft: number
  status: string
  property_type: string
  image_url?: string | null
}

interface FeedStore {
  saved: (FeedListing & { savedAt: number })[]
  recentlyViewed: (FeedListing & { viewedAt: number })[]
  saveListing: (l: FeedListing) => void
  unsaveListing: (id: number) => void
  isSaved: (id: number) => boolean
  recordView: (l: FeedListing) => void
}

export const useFeedStore = create<FeedStore>()(
  persist(
    (set, get) => ({
      saved: [],
      recentlyViewed: [],

      saveListing: (l) =>
        set((s) => ({
          saved: [{ ...l, savedAt: Date.now() }, ...s.saved.filter((x) => x.id !== l.id)],
        })),

      unsaveListing: (id) =>
        set((s) => ({ saved: s.saved.filter((x) => x.id !== id) })),

      isSaved: (id) => get().saved.some((x) => x.id === id),

      recordView: (l) =>
        set((s) => ({
          recentlyViewed: [
            { ...l, viewedAt: Date.now() },
            ...s.recentlyViewed.filter((x) => x.id !== l.id),
          ].slice(0, 20),
        })),
    }),
    { name: 'acufy-feed' }
  )
)
