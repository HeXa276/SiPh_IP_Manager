// TypeScript类型定义
export interface User {
  id: number
  username: string
  email: string
  full_name?: string
  role: 'team_leader' | 'device_owner' | 'layout_engineer'
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface LoginRequest {
  username: string
  password: string
}

export interface RegisterRequest {
  username: string
  email: string
  password: string
  full_name?: string
  role: 'team_leader' | 'device_owner' | 'layout_engineer'
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface Device {
  id: number
  name: string
  description?: string
  owner_id: number
  current_version: string
  status: 'draft' | 'pending_review' | 'approved' | 'rejected' | 'archived'
  fab_name?: string
  tapeout_run?: string
  created_at: string
  updated_at: string
  reviewed_by?: number
  reviewed_at?: string
}

export interface Ticket {
  id: number
  device_id: number
  device_version_id?: number
  requester_id: number
  ticket_type: 'whitebox_access' | 'version_review' | 'other'
  title: string
  description?: string
  status: 'pending' | 'approved' | 'rejected' | 'cancelled'
  priority: 'low' | 'medium' | 'high' | 'urgent'
  created_at: string
  updated_at: string
  reviewed_by?: number
  reviewed_at?: string
  review_comment?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

