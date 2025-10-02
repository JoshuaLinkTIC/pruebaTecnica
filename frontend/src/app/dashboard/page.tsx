import Link from 'next/link'
import { cookies } from 'next/headers'
import { redirect } from 'next/navigation'

export default async function DashboardPage() {
  // server-side check: not strictly necessary si ya hay middleware, pero muestra la verificacion
  const c = cookies()
  const token = c.get('auth_token')?.value
  if (!token) {
    redirect('/login')
  }
  return (
    <div style={{ padding: 20 }}>
      <h1>Dashboard (protegido)</h1>
      <p>Acceso correcto.</p>
      <p><Link href="/me">Ir a Mi Perfil</Link></p>
      <p><Link href="/login">Salir</Link></p>
    </div>
  )
}
