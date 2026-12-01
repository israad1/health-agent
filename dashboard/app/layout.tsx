import type { Metadata } from "next";
import { Geist } from "next/font/google";
import "./globals.css";
import Link from "next/link";

const geist = Geist({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "HealthAgent — Operations Dashboard",
  description: "Real-time AI healthcare voice agent monitoring",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={`${geist.className} bg-slate-950 text-slate-100 min-h-screen`}>
        <nav className="border-b border-slate-800 bg-slate-900/80 backdrop-blur sticky top-0 z-50">
          <div className="max-w-7xl mx-auto px-6 py-3 flex items-center gap-8">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span className="font-semibold text-white tracking-tight">HealthAgent</span>
              <span className="text-slate-500 text-xs ml-1">by Metro Health Partners</span>
            </div>
            <div className="flex items-center gap-6 ml-6">
              <Link href="/" className="text-sm text-slate-400 hover:text-white transition-colors">Live Calls</Link>
              <Link href="/try-it" className="text-sm text-emerald-400 hover:text-emerald-300 transition-colors">Try It</Link>
              <Link href="/patients" className="text-sm text-slate-400 hover:text-white transition-colors">Patients</Link>
              <Link href="/analytics" className="text-sm text-slate-400 hover:text-white transition-colors">Analytics</Link>
              <Link href="/config" className="text-sm text-slate-400 hover:text-white transition-colors">Config</Link>
            </div>
            <div className="ml-auto flex items-center gap-2 text-xs text-slate-500">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 inline-block" />
              System online
            </div>
          </div>
        </nav>
        <main className="max-w-7xl mx-auto px-6 py-8">{children}</main>
      </body>
    </html>
  );
}
