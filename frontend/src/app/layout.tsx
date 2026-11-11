import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata={title:"Freelance Hunter — Oportunidades",description:"Encontre anúncios públicos de contratação freelancer"};
export default function RootLayout({children}:Readonly<{children:React.ReactNode}>){return <html lang="pt-BR"><body suppressHydrationWarning>{children}</body></html>}
