// Next.js middleware para proteger /dashboard y /me
import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

export function middleware(req: NextRequest) {
  const { pathname } = req.nextUrl
  // proteger rutas que empiecen por /dashboard o /me
  const protectedRoutes = ['/dashboard', '/me']
  if (protectedRoutes.some(r => pathname.startsWith(r))) {
    const token = req.cookies.get('auth_token')?.value
    const expires = req.cookies.get('auth_expires')?.value
    if (!token || !expires) {
      // redirigir a login
      const url = req.nextUrl.clone()
      url.pathname = '/login'
      return NextResponse.redirect(url)
    }
    // comprobar expiracion
    const expTime = Date.parse(expires)
    if (isNaN(expTime) || Date.now() > expTime) {
      // intentar refrescar token via endpoint mock
      // en middleware no podemos hacer fetch externo confiable, simplemente redirigimos a login
      const url = req.nextUrl.clone()
      url.pathname = '/login'
      return NextResponse.redirect(url)
    }
  }
  return NextResponse.next()
}

export const config = {
  matcher: ['/dashboard/:path*', '/me/:path*', '/me', '/dashboard']
}
