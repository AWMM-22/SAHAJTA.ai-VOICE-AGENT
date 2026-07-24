export interface LeadCreateRequest {
  phone: string
}

export interface LeadData {
  id: string
  phone_number: string
  status: string
  source: string
  notes: string
  created_at: string
  updated_at: string
  last_requested_at: string
}

export interface LeadApiResponse {
  success: boolean
  message: string
  data?: LeadData
}

export interface LeadListResponse {
  success: boolean
  message: string
  data: LeadData[]
  total: number
  page: number
  page_size: number
}

export interface ApiError {
  success: boolean
  message: string
  errors: string[]
}