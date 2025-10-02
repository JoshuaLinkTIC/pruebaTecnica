// mocks/handlers.ts
import { http, HttpResponse } from 'msw'

interface UserRecord {
  id: string
  name: string
  email: string
  created_at: string
}

let fakeUser: UserRecord = {
  id: 'user-123',
  name: 'Test User',
  email: 'test@test.com',
  created_at: '2025-01-15T12:00:00Z'
}

// Simple in-memory "db" for tokens
let currentToken = 'fake-jwt-token'
let tokenExpiry = Date.now() + 1000 * 60 * 15 // 15 minutes

export const handlers = [
  // POST /users/login
  http.post('/users/login', async ({ request }) => {
    const { email, password } = await request.json()
    if (!email || !password) {
      return HttpResponse.json({ message: 'Missing credentials' }, { status: 400 })
    }
    if (email !== fakeUser.email || password !== 'password') {
      return HttpResponse.json({ message: 'Invalid credentials' }, { status: 401 })
    }
    currentToken = 'fake-jwt-token-' + Math.random().toString(36).slice(2)
    tokenExpiry = Date.now() + 1000 * 60 * 15
    return HttpResponse.json({
      token: currentToken,
      expires_at: new Date(tokenExpiry).toISOString(),
      user: { id: fakeUser.id, name: fakeUser.name, email: fakeUser.email, created_at: fakeUser.created_at }
    }, { status: 200 })
  }),

  // POST /users/refresh
  http.post('/users/refresh', async ({ request }) => {
    const { token } = await request.json()
    if (!token || token !== currentToken) {
      return HttpResponse.json({ message: 'Invalid token' }, { status: 401 })
    }
    currentToken = 'fake-jwt-token-' + Math.random().toString(36).slice(2)
    tokenExpiry = Date.now() + 1000 * 60 * 15
    return HttpResponse.json(
      { token: currentToken, expires_at: new Date(tokenExpiry).toISOString() },
      { status: 200 }
    )
  }),

  // GET /users/me
  http.get('/users/me', ({ request }) => {
    const auth = request.headers.get('authorization')
    if (!auth || !auth.startsWith('Bearer ') || auth.split(' ')[1] !== currentToken) {
      return HttpResponse.json({ message: 'Unauthorized' }, { status: 401 })
    }
    return HttpResponse.json(
      { id: fakeUser.id, name: fakeUser.name, email: fakeUser.email, created_at: fakeUser.created_at },
      { status: 200 }
    )
  }),

  // PUT /users/me
  http.put('/users/me', async ({ request }) => {
    const auth = request.headers.get('authorization')
    if (!auth || !auth.startsWith('Bearer ') || auth.split(' ')[1] !== currentToken) {
      return HttpResponse.json({ message: 'Unauthorized' }, { status: 401 })
    }
    const payload = await request.json()
    if (!payload.name || typeof payload.name !== 'string') {
      return HttpResponse.json({ message: 'Invalid payload' }, { status: 400 })
    }
    fakeUser.name = payload.name
    return HttpResponse.json({ message: 'Updated', user: fakeUser }, { status: 200 })
  })
]
