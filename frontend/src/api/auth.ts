import api from './client'

export interface AuthUser {
  id: string
  email: string
  full_name: string | null
  is_active: boolean
  created_at: string
}

interface TokenResponse {
  access_token: string
  token_type: string
}

export async function loginUser(email: string, password: string) {
  const body = new URLSearchParams()
  body.set('username', email.trim().toLowerCase())
  body.set('password', password)

  const response = await api.post<TokenResponse>(
    '/api/v1/auth/login',
    body,
    { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } },
  )

  localStorage.setItem('careerpilot_access_token', response.data.access_token)
}

export async function registerUser(
  fullName: string,
  email: string,
  password: string,
) {
  await api.post('/api/v1/auth/register', {
    full_name: fullName.trim(),
    email: email.trim().toLowerCase(),
    password,
  })
}

export async function getCurrentUser() {
  const response = await api.get<AuthUser>('/api/v1/auth/me')
  return response.data
}

export function logoutUser() {
  localStorage.removeItem('careerpilot_access_token')
}