import "@fontsource-variable/bricolage-grotesque";
import type { Metadata } from "next";

import { MotionProvider } from "@/components/app/motion-provider";

import "./globals.css";

export const metadata: Metadata = {
  title: { default: "CityPulse", template: "%s · CityPulse" },
  description: "Smart city information and management platform: weather, air quality, maps, transport, complaints and analytics."
};

const themeScript = `try{const raw=localStorage.getItem('citypulse-ui');const theme=raw?JSON.parse(raw)?.state?.theme:null;if(theme==='dark'||(!theme&&window.matchMedia('(prefers-color-scheme: dark)').matches)){document.documentElement.classList.add('dark')}}catch(e){}`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head><script dangerouslySetInnerHTML={{ __html: themeScript }} /></head>
      <body className="min-h-screen antialiased">
        <a href="#main-content" className="sr-only focus:not-sr-only focus:absolute focus:left-3 focus:top-3 focus:z-50 focus:rounded focus:bg-primary focus:px-3 focus:py-2 focus:text-primary-foreground">Skip to content</a>
        <MotionProvider>{children}</MotionProvider>
      </body>
    </html>
  );
}
