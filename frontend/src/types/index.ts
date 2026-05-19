export interface ListingCard {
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
  image_url?: string
  source?: string   // "mls" | "seller"
}

export interface ListingDetail extends ListingCard {
  zip_code: string
  lot_sqft: number
  year_built: number
  description: string
  latitude: number
  longitude: number
  image_url?: string
}

export interface MapListingPin {
  id: number
  latitude: number
  longitude: number
  price: number
  beds?: number
  baths?: number
  city?: string
  address?: string
}

export interface APIMeta {
  total_count?: number
  page?: number
  page_size?: number
  has_more?: boolean
}

export interface APIResponse<T> {
  data: T
  meta?: APIMeta | null
  errors?: Array<{ code: string; message: string }> | null
}

export interface SearchFilters {
  city?: string
  state?: string
  min_price?: number
  max_price?: number
  beds_min?: number
  beds_max?: number
  baths_min?: number
  property_type?: string
  status?: string
  sort?: 'recommended' | 'price_asc' | 'price_desc' | 'newest'
  page?: number
  page_size?: number
}

export interface Suggestion {
  city: string
  state: string
  property_count: number
}

export interface TourRequest {
  id: number
  listing_id: number
  status: string
  preferred_date?: string
  message?: string
}

export interface User {
  id: number
  email: string
  username: string
  full_name?: string
}

export interface AuthTokens {
  access_token: string
  refresh_token: string
  token_type: string
}
