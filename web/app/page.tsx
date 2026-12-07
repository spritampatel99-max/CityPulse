import { Activity, ArrowRight, Bus, CloudSun, Map, MessageSquareWarning, ShieldCheck, Wind } from "lucide-react";
import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const features = [
  { icon: CloudSun, title: "Weather", text: "Current conditions and forecasts with provider attribution and freshness labels." },
  { icon: Wind, title: "Air quality", text: "Available pollutant readings only. AQI is never invented; missing is not zero." },
  { icon: Map, title: "City map", text: "Facilities, transport stops and reported issues on OpenStreetMap tiles." },
  { icon: Bus, title: "Transport", text: "Verified GTFS schedule data when imported; no live claims without a verified feed." },
  { icon: MessageSquareWarning, title: "Citizen complaints", text: "Report issues, track their status, and see department resolutions." },
  { icon: ShieldCheck, title: "Administration", text: "Role-based moderation, department queues, audit logs and analytics." }
];

export default function LandingPage() {
  return (
    <main className="mx-auto max-w-6xl px-4 py-14">
      <header className="flex items-center justify-between">
        <span className="flex items-center gap-2 text-lg font-semibold"><Activity className="h-5 w-5 text-primary" aria-hidden="true" />CityPulse</span>
        <nav className="flex items-center gap-2" aria-label="Account">
          <Link href="/login"><Button variant="ghost" size="sm">Sign in</Button></Link>
          <Link href="/register"><Button size="sm">Create account</Button></Link>
        </nav>
      </header>

      <section className="py-16 text-center">
        <h1 className="mx-auto max-w-3xl text-4xl font-bold tracking-tight sm:text-5xl">One honest view of your city</h1>
        <p className="mx-auto mt-4 max-w-2xl text-muted-foreground">CityPulse brings weather, air quality, transport, maps, complaints and city analytics together. Every reading shows its source and freshness. Simulated or stale data is never presented as live.</p>
        <div className="mt-8 flex flex-wrap justify-center gap-3">
          <Link href="/dashboard"><Button>Open dashboard <ArrowRight className="h-4 w-4" aria-hidden="true" /></Button></Link>
          <Link href="/complaints"><Button variant="outline">Report an issue</Button></Link>
        </div>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3" aria-label="Features">
        {features.map((feature) => (
          <Card key={feature.title}>
            <CardHeader><CardTitle className="flex items-center gap-2 text-base"><feature.icon className="h-4 w-4 text-primary" aria-hidden="true" />{feature.title}</CardTitle></CardHeader>
            <CardContent><p className="text-sm text-muted-foreground">{feature.text}</p></CardContent>
          </Card>
        ))}
      </section>

      <footer className="mt-16 border-t pt-6 text-center text-xs text-muted-foreground">
        <p>Demo city: Delhi, India. Additional cities can be configured by administrators.</p>
        <p className="mt-1">Not an emergency dispatch service. For emergencies contact official services directly.</p>
      </footer>
    </main>
  );
}
