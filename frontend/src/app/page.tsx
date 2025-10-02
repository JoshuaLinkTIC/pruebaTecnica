import Link from 'next/link'
export default function Home() {
  return (
    <div style={{ padding: 20 }}>
      <h1>Prueba Tecnica - Frontend</h1>
      <p><Link href="/login">Login</Link></p>
      <p><Link href="/dashboard">Dashboard (protegido)</Link></p>
      <p><Link href="/me">Mi perfil (protegido)</Link></p>
    </div>
  )
}
