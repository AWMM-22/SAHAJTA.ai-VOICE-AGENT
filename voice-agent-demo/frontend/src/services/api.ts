import axios, { AxiosError } from 'axios'
import type { LeadCreateRequest, LeadApiResponse, ApiError } from '../types'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiError | { detail: string }>) => {
    if (error.response?.data) {
      return Promise.reject(error.response.data)
    }
    return Promise.reject({
      success: false,
      message: 'Network Error',
      errors: ['Unable to reach the server. Please try again later.'],
    } as ApiError)
  }
)

export async function createLead(data: LeadCreateRequest): Promise<LeadApiResponse> {
  const response = await api.post<LeadApiResponse>('/api/leads', data)
  return response.data
}

export interface CallApiResponse {
  success: boolean
  call_sid: string
  status: string
}

export async function initiateCall(leadId: string): Promise<CallApiResponse> {
  const response = await api.post<CallApiResponse>('/api/calls', { lead_id: leadId })
  return response.data
}

export default api