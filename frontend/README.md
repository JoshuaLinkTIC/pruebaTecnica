# Frontend - Next.js 13+ (App Router) con autenticacion mockeada

Requisitos:
- Node 18+ (o LTS)
- npm o pnpm/yarn

Instalacion:
1. cd frontend
2. npm install

Ejecutar en modo desarrollo:
- npm run dev
  Abre http://localhost:3000

Que hace:
- /login -> formulario de login. Valida frontend y llama POST /users/login (mock via MSW).
- Al ingresar se crean dos cookies: auth_token y auth_expires.
- /dashboard y /me son rutas protegidas; un middleware en Next.js comprueba cookies.
- /me consulta GET /users/me (mock) y permite editar el nombre (PUT /users/me).
- MSW simula endpoints: /users/login, /users/refresh, /users/me, PUT /users/me.

Testing:
- Las pruebas unitarias del frontend no se incluyen en esta entrega, pero MSW esta preparado para pruebas.

Notas:
- El mock API esta en `mocks/` y se activa en `src/mocks/browser.ts`.
- Si quieres desactivar el mock, elimna la inicializacion en `src/pages/_app.tsx` (o en App Router equivalent).
