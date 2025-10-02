import '../globals.css'
export const metadata = {
  title: 'Prueba Frontend'
}
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es">
      <body>
        <main>{children}</main>
      </body>
    </html>
  )
}
