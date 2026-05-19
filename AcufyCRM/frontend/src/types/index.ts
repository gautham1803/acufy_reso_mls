// Core CRM types
export interface Contact {
  id: string
  // Backend returns first_name/last_name; name is a derived helper
  name?: string
  first_name?: string
  last_name?: string
  email: string
  phone?: string
  company?: string
  title?: string
  stage: 'lead' | 'prospect' | 'qualified' | 'customer'
  leadScore?: number
  lead_score?: number
  owner_id?: string
  last_activity?: string
  created_at: string
  updated_at: string
  consent_email?: boolean
  consent_sms?: boolean
  consent_gdpr?: boolean
}

export interface Account {
  id: string
  name: string
  domain?: string
  industry?: string
  size?: string
  revenue?: number
  website?: string
  employee_count?: number
  phone?: string
  owner_id?: string
  created_at: string
  updated_at: string
}

export interface Deal {
  id: string
  name: string
  contact_id: string
  account_id?: string
  stage_id?: string
  amount: number
  probability: number
  stage: 'lead' | 'qualified' | 'demo' | 'proposal' | 'negotiation' | 'won' | 'lost'
  expected_close: string
  owner_id?: string
  property_id?: string
  property_label?: string
  sale_price?: number
  closing_date?: string
  created_at: string
  updated_at: string
}

export interface Property {
  id: string
  listing_key?: string
  street_address: string
  city: string
  state: string
  zip_code?: string
  list_price?: number
  property_status: 'active' | 'in_pipeline' | 'sold' | 'foreclosure'
  assigned_agent_id?: string
  mls_data?: Record<string, unknown>
  created_at: string
  updated_at: string
}

export interface Activity {
  id: string
  type: 'email' | 'call' | 'meeting' | 'task' | 'note'
  entity_type: 'contact' | 'account' | 'deal'
  entity_id: string
  subject?: string
  description?: string
  created_by?: string
  created_at: string
  is_ai_generated?: boolean
}

export interface AIRun {
  run_id: string
  status: 'pending' | 'running' | 'awaiting_approval' | 'complete' | 'failed'
  goal: string
  trigger_event: string
  current_agent?: string
  scratchpad: Array<{agent: string; [key: string]: any}>
  proposed_actions: Array<{type: string; [key: string]: any}>
  cost?: number
  created_at: string
  updated_at: string
}

export interface Approval {
  id: string
  run_id: string
  action_type: 'email' | 'sms' | 'meeting' | 'proposal' | 'send_email' | 'send_sms' | 'send_nurture' | 'calendar_event' | 'proposal_draft' | 'advance_deal' | 'research_insight' | 'flag_opportunity'
  contact_id: string
  deal_id?: string
  agent_name: string
  content: string
  draft_content?: any
  compliance_results: Array<{rule: string; passed: boolean; reason?: string}>
  status: 'pending' | 'approved' | 'rejected'
  decided_at?: string
  created_at: string
  updated_at: string
}

export interface Product {
  id: string
  sku: string
  name: string
  description?: string
  price: number
  currency: string
  is_active: boolean
  created_at: string
}

export interface User {
  id: string
  name: string
  email: string
  role: 'admin' | 'manager' | 'rep'
  team_id?: string
  avatar_url?: string
  last_active?: string
}

export interface Team {
  id: string
  name: string
  plan: 'free' | 'pro' | 'enterprise'
  timezone?: string
  currency?: string
  daily_budget?: number
}

// UI State types
export interface Filter {
  key: string
  value: any
}

export interface SortConfig {
  key: string
  direction: 'asc' | 'desc'
}

export interface PaginationState {
  page: number
  pageSize: number
  total: number
}
