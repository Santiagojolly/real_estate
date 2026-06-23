/**
 * Auth API — Calls backend Supabase Auth endpoints.
 * Real password verification via Supabase.
 */

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

async function authRequest<T>(endpoint: string, body: object): Promise<T> {
  const res = await fetch(`${API_BASE}${endpoint}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  const data = await res.json()
  if (!res.ok) throw new Error(data.detail || data.message || 'Authentication failed')
  return data
}

export async function apiSignIn(email: string, password: string) {
  const data = await authRequest<{ token: string; user: { id: string; email: string; fullName: string } }>(
    '/auth/login',
    { email, password }
  )
  localStorage.setItem('token', data.token)
  localStorage.setItem('user', JSON.stringify(data.user))
  return data
}

export async function apiSignUp(email: string, password: string, fullName: string) {
  const data = await authRequest<{ token: string; user: { id: string; email: string; fullName: string } }>(
    '/auth/signup',
    { email, password, fullName }
  )
  localStorage.setItem('token', data.token)
  localStorage.setItem('user', JSON.stringify(data.user))
  return data
}

export function apiSignOut() {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
}

export function getStoredUser() {
  const raw = localStorage.getItem('user')
  if (!raw) return null
  try { return JSON.parse(raw) } catch { return null }
}

export function isAuthenticated() {
  return !!localStorage.getItem('token')
}
