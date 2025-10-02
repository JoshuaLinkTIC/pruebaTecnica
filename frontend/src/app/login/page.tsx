'use client'
import { useState, useEffect } from 'react'
import Cookies from 'js-cookie'
import { useRouter } from 'next/navigation'

export default function LoginPage() {
  const [email, setEmail] = useState('test@test.com')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const router = useRouter()

  useEffect(() => {
    // iniciar msw en el client
    if (typeof window !== 'undefined' && (window as any).__mswWorkerStarted !== true) {
      import('../../mocks/browser').then(({ worker }) => {
        worker.start()
        ;(window as any).__mswWorkerStarted = true
      })
    }
  }, [])

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    if (!email || !password) {
      setError('Rellena correo y contraseña')
      return
    }
    try {
      const res = await fetch('/users/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      })
      const data = await res.json()
      if (!res.ok) {
        setError(data.message || 'Error')
        return
      }
      // guardamos token y expiracion en cookies para que middleware la pueda leer
      Cookies.set('auth_token', data.token, { sameSite: 'lax' })
      Cookies.set('auth_expires', data.expires_at, { sameSite: 'lax' })
      // tambien guardamos user en localStorage para UI rapida
      localStorage.setItem('user', JSON.stringify(data.user))
      router.push('/dashboard')
    } catch (err) {
      setError('Error de red')
    }
  }

  return (
    <div style={{ padding: 20 }}>
      <h2>Login</h2>
      <form onSubmit={submit}>
        <div>
          <label>Correo</label><br />
          <input value={email} onChange={e => setEmail(e.target.value)} />
        </div>
        <div>
          <label>Contrasena</label><br />
          <input type="password" value={password} onChange={e => setPassword(e.target.value)} />
        </div>
        {error && <div style={{ color: 'red' }}>{error}</div>}
        <button type="submit">Entrar</button>
      </form>
      <div style={{ marginTop: 20 }}>
        <p>Credenciales de prueba: test@test.com / password</p>
      </div>
    </div>
  )
}
