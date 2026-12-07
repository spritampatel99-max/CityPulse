import Link from "next/link";

export default function NotFound() {
  return (
    <main id="main-content" className="mx-auto flex min-h-screen max-w-md flex-col justify-center gap-4 px-4">
      <h1 className="text-2xl font-bold">Page not found</h1>
      <p className="text-sm text-muted-foreground">The page you asked for does not exist.</p>
      <Link href="/" className="text-sm underline">Back to CityPulse</Link>
    </main>
  );
}
