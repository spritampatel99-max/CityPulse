"use client";

import { Activity, AlertTriangle, BarChart3, Bell, Building2, Bus, CalendarDays, CloudSun, Gauge, LayoutDashboard, Map, Menu, MessageSquare, MessageSquareWarning, Settings, ShieldCheck, Siren, UserCircle, Wind, X } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";

import { useUIStore } from "@/stores/ui";
import { cn } from "@/lib/utils";

const primary = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/city/delhi", label: "City overview", icon: Building2 },
  { href: "/weather", label: "Weather", icon: CloudSun },
  { href: "/air-quality", label: "Air quality", icon: Wind },
  { href: "/traffic", label: "Traffic", icon: Gauge },
  { href: "/map", label: "City map", icon: Map },
  { href: "/transport", label: "Transport", icon: Bus },
  { href: "/complaints", label: "Complaints", icon: MessageSquareWarning },
  { href: "/emergency", label: "Emergency", icon: Siren },
  { href: "/events", label: "Events", icon: CalendarDays },
  { href: "/notifications", label: "Notifications", icon: Bell },
  { href: "/profile", label: "Profile", icon: UserCircle },
  { href: "/ai", label: "AI chat", icon: MessageSquare }
];

const admin = [
  { href: "/admin", label: "Admin dashboard", icon: ShieldCheck },
  { href: "/admin/department", label: "Department queue", icon: Building2 },
  { href: "/admin/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/admin/settings", label: "Settings", icon: Settings }
];

export function Sidebar() {
  const pathname = usePathname();
  const { sidebarOpen, setSidebar } = useUIStore();
  const render = (items: typeof primary) => items.map((item) => {
    const active = pathname === item.href || (item.href !== "/dashboard" && pathname.startsWith(item.href));
    return (
      <Link key={item.href} href={item.href} onClick={() => setSidebar(false)} aria-current={active ? "page" : undefined} className={cn("flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors", active ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:bg-muted hover:text-foreground")}>
        <item.icon className="h-4 w-4" aria-hidden="true" />{item.label}
      </Link>
    );
  });
  return (
    <>
      {sidebarOpen ? <button type="button" aria-label="Close navigation" className="fixed inset-0 z-30 bg-black/40 md:hidden" onClick={() => setSidebar(false)} /> : null}
      <aside className={cn("fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r bg-card transition-transform md:translate-x-0", sidebarOpen ? "translate-x-0" : "-translate-x-full")} aria-label="Main navigation">
        <div className="flex h-16 items-center justify-between border-b px-4">
          <Link href="/" className="flex items-center gap-2 font-semibold"><Activity className="h-5 w-5 text-primary" aria-hidden="true" />CityPulse</Link>
          <button type="button" className="md:hidden" aria-label="Close menu" onClick={() => setSidebar(false)}><X className="h-5 w-5" /></button>
        </div>
        <nav className="flex-1 space-y-1 overflow-y-auto p-3">
          {render(primary)}
          <p className="px-3 pb-1 pt-4 text-xs font-semibold uppercase tracking-wide text-muted-foreground">Administration</p>
          {render(admin)}
        </nav>
        <div className="border-t p-3 text-xs text-muted-foreground">
          <p className="flex items-center gap-2"><AlertTriangle className="h-3 w-3" aria-hidden="true" />Data shown is never simulated as live.</p>
        </div>
      </aside>
    </>
  );
}

export function MobileMenuButton() {
  const setSidebar = useUIStore((state) => state.setSidebar);
  return <button type="button" className="md:hidden" aria-label="Open menu" onClick={() => setSidebar(true)}><Menu className="h-5 w-5" /></button>;
}
