import axios from 'axios'
import type { APIResponse, ListingCard, ListingDetail, MapListingPin, SearchFilters, Suggestion, APIMeta } from '../types'

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
  timeout: 25000,  // 25s — matches backend statement_timeout (15s) + network buffer
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export interface ListingsResponse {
  listings: ListingCard[]
  meta: APIMeta
}

export const listingsApi = {
  search: async (filters: SearchFilters = {}): Promise<ListingsResponse> => {
    const { data } = await api.get<APIResponse<ListingCard[]>>('/listings/', { params: filters })
    return { listings: data.data, meta: data.meta || {} }
  },

  getById: async (id: number): Promise<ListingDetail> => {
    const { data } = await api.get<APIResponse<ListingDetail>>(`/listings/${id}`)
    return data.data
  },

  getSimilar: async (id: number, limit = 6): Promise<ListingCard[]> => {
    const { data } = await api.get<APIResponse<ListingCard[]>>(`/listings/${id}/similar`, { params: { limit } })
    return data.data
  },

  getFeatured: async (limit = 10): Promise<ListingCard[]> => {
    const { data } = await api.get<APIResponse<ListingCard[]>>('/listings/featured', { params: { limit } })
    return data.data
  },

  getMapPins: async (filters: Pick<SearchFilters, 'city' | 'state' | 'min_price' | 'max_price'> = {}): Promise<MapListingPin[]> => {
    const { data } = await api.get<APIResponse<MapListingPin[]>>('/listings/map', {
      params: { ...filters, _t: Date.now() },
    })
    return data.data
  },

  getPriceHistory: async (id: number) => {
    const { data } = await api.get(`/listings/${id}/price-history`)
    return data.data
  },
}

export const searchApi = {
  autocomplete: async (query: string, limit = 10): Promise<string[]> => {
    if (query.length < 2) return []
    const { data } = await api.get<APIResponse<string[]>>('/search/autocomplete', { params: { query, limit } })
    return data.data
  },

  suggestions: async (query?: string): Promise<Suggestion[]> => {
    const { data } = await api.get<APIResponse<Suggestion[]>>('/search/suggestions', { params: query ? { query } : {} })
    return data.data
  },

  nlp: async (query: string) => {
    const { data } = await api.post('/search/nlp', null, { params: { query } })
    return data.data
  },
}

export const recommendationsApi = {
  getFeed: async (userId?: number) => {
    const { data } = await api.get('/recommendations/feed', { params: userId ? { user_id: userId } : {} })
    return data.data
  },
}

export const authApi = {
  register: async (email: string, username: string, password: string, fullName?: string, phone?: string) => {
    const { data } = await api.post('/users/register', { email, username, password, full_name: fullName, phone })
    return data.data
  },

  login: async (email: string, password: string) => {
    const { data } = await api.post('/users/login', { email, password })
    return data.data
  },

  googleOAuth: async (idToken: string) => {
    const { data } = await api.post('/users/google-oauth', { id_token: idToken })
    return data.data
  },

  getMe: async () => {
    const { data } = await api.get('/users/me')
    return data.data
  },
}

export const toursApi = {
  create: async (listingId: number, opts: {
    preferred_date?: string
    preferred_time?: string
    tour_type?: 'virtual' | 'in-person'
    notes?: string
    contact_email?: string
    contact_name?: string
    contact_phone?: string
    budget_min?: number
    budget_max?: number
    timeline_months?: number
    property_type_preference?: string
    user_id?: number
  }) => {
    const { data } = await api.post('/tours/', null, { params: { listing_id: listingId, ...opts } })
    return data.data
  },
}

export const valuationApi = {
  estimate: async (listingId: number) => {
    const { data } = await api.get(`/valuation/${listingId}/estimate`)
    return data.data
  },
}

export const usersApi = {
  addFavourite: async (listingId: number) => {
    const { data } = await api.post(`/users/me/favourites/${listingId}`)
    return data.data
  },

  removeFavourite: async (listingId: number) => {
    const { data } = await api.delete(`/users/me/favourites/${listingId}`)
    return data.data
  },

  getFavourites: async () => {
    const { data } = await api.get('/users/me/favourites')
    return data.data
  },

  /** Public — works even without a valid session. Always fires the CRM lead event. */
  saveInterest: async (listingId: number, opts?: { email?: string; name?: string }) => {
    const { data } = await api.post(`/users/listings/${listingId}/save-interest`, opts ?? {})
    return data.data
  },
}

export default api
