import './globals.css'

export const metadata = {
  title: 'Speech Translator',
  description: 'End-to-end speech translation application',
}

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}