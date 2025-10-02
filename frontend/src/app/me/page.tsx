'use client'
import { useEffect, useState } from 'react'
import Cookies from 'js-cookie'

export default function MePage() {
  const [user, setUser] = useState<{ id: string; name: string; email: string; created_at: string } | null>(null)
  const [name, setName] = useState('')
  const [message, setMessage] = useState('')

  useEffect(() => {
    const token = Cookies.get('auth_token')
    if (!token) {
      // redireccionar simple desde cliente
      window.location.href = '/login'
      return
    }
    fetch('/users/me', {
      headers: { authorization: `Bearer ${token}` }
    })
      .then(r => r.json().then(j => ({ ok: r.ok, body: j })))
      .then(resp => {
        if (!resp.ok) {
          window.location.href = '/login'
          return
        }
        setUser(resp.body)
        setName(resp.body.name)
      })
      .catch(() => {
        window.location.href = '/login'
      })
  }, [])

  const save = async () => {
    setMessage('')
    const token = Cookies.get('auth_token')
    if (!token) return
    const res = await fetch('/users/me', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', authorization: `Bearer ${token}` },
      body: JSON.stringify({ name })
    })
    const data = await res.json()
    if (!res.ok) {
      setMessage('Error al actualizar')
      return
    }
    setMessage('Actualizado')
    setUser(data.user)
  }

  if (!user) return <div>Loading...</div>
  return (
    <div style={{ padding: 20 }}>
      <h2>Mi perfil</h2>
      <div>
        <b>Correo:</b> {user.email}
      </div>
      <div>
        <b>Creado:</b> {new Date(user.created_at).toLocaleString()}
      </div>
      <div>
        <b>Nombre:</b><br />
        <input value={name} onChange={e => setName(e.target.value)} />
      </div>
      <div style={{ marginTop: 10 }}>
        <button onClick={save}>Guardar</button>
      </div>
      {message && <div style={{ marginTop: 10 }}>{message}</div>}
    </div>
  )
}
