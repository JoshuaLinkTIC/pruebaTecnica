// utilidades basicas de auth
export function isTokenExpired(expires_at: string | undefined) {
  if (!expires_at) return true
  const t = Date.parse(expires_at)
  if (isNaN(t)) return true
  return Date.now() > t
}
