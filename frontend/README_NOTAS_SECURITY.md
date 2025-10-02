Buenas practicas incluidas:
- Middleware server-side verifica cookies para proteger rutas.
- Cookies marcadas SameSite=lax (set desde cliente con js-cookie).
- Token y expiracion en cookies. En produccion usar HttpOnly + Secure y renovar con refresh endpoint server-side.
- MSW solo para desarrollo/test; no usar en produccion.
