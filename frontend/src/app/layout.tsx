import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata={title:"Freelance Hunter — Oportunidades",description:"Encontre anúncios públicos de contratação freelancer"};
// Roda antes da pintura para evitar o flash do tema errado.
const themeScript=`try{var t=localStorage.getItem("theme");if(t==="dark"||(t!=="light"&&matchMedia("(prefers-color-scheme: dark)").matches))document.documentElement.classList.add("dark")}catch(e){}`;
export default function RootLayout({children}:Readonly<{children:React.ReactNode}>){return <html lang="pt-BR" suppressHydrationWarning><head><script dangerouslySetInnerHTML={{__html:themeScript}}/></head><body suppressHydrationWarning>{children}</body></html>}
