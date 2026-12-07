"""Import city events from a public iCal or RSS/Atom feed."""
import ipaddress
import socket
import urllib.parse

import requests
from django.core.management.base import BaseCommand, CommandError

from apps.cities.models import City
from apps.events.importers import import_items, parse_ics, parse_rss

MAX_FEED_BYTES = 2 * 1024 * 1024


def _validate_public_url(url: str) -> None:
    """Only fetch public http(s) hosts - never internal addresses (SSRF guard)."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise CommandError("Only http(s) feed URLs are supported.")
    try:
        infos = socket.getaddrinfo(parsed.hostname, None)
    except socket.gaierror as exc:
        raise CommandError(f"Could not resolve {parsed.hostname}: {exc}") from exc
    for info in infos:
        address = ipaddress.ip_address(info[4][0])
        if address.is_private or address.is_loopback or address.is_link_local or address.is_reserved or address.is_multicast:
            raise CommandError(f"Refusing to fetch {url}: it resolves to a non-public address.")


class Command(BaseCommand):
    help = (
        "Import events from a public calendar feed (iCal .ics or RSS/Atom). "
        "Works with free sources such as Google Calendar public calendars, Luma calendars, "
        "or any venue/organizer feed. Re-running updates instead of duplicating."
    )

    def add_arguments(self, parser):
        parser.add_argument("--city", default="delhi", help="City slug or id (default: delhi).")
        parser.add_argument("--ics", help="URL or local file path of an iCal feed.")
        parser.add_argument("--rss", help="URL or local file path of an RSS/Atom feed.")
        parser.add_argument("--source", help="Source label stored on each event (default: feed host).")
        parser.add_argument("--dry-run", action="store_true", help="Parse and count without writing.")
        parser.add_argument("--past-days", type=int, default=0, help="Also import events that started up to N days ago.")

    def _read(self, location: str) -> str:
        if location.startswith(("http://", "https://")):
            _validate_public_url(location)
            try:
                with requests.get(location, timeout=20, stream=True, headers={"User-Agent": "CityPulse event importer"}) as response:
                    response.raise_for_status()
                    if int(response.headers.get("content-length") or 0) > MAX_FEED_BYTES:
                        raise CommandError(f"Feed is larger than {MAX_FEED_BYTES} bytes.")
                    chunks = []
                    size = 0
                    for chunk in response.iter_content(65536):
                        size += len(chunk)
                        if size > MAX_FEED_BYTES:
                            raise CommandError(f"Feed is larger than {MAX_FEED_BYTES} bytes.")
                        chunks.append(chunk)
                    return b"".join(chunks).decode(response.encoding or "utf-8", errors="replace")
            except requests.RequestException as exc:
                raise CommandError(f"Could not fetch {location}: {exc}") from exc
        try:
            with open(location, encoding="utf-8") as handle:
                return handle.read()
        except OSError as exc:
            raise CommandError(f"Could not read {location}: {exc}") from exc

    def handle(self, *args, **options):
        if bool(options["ics"]) == bool(options["rss"]):
            raise CommandError("Provide exactly one of --ics or --rss.")
        city = City.objects.filter(slug=options["city"]).first()
        if city is None and str(options["city"]).isdigit():
            city = City.objects.filter(pk=int(options["city"])).first()
        if city is None:
            raise CommandError(f"City '{options['city']}' not found.")

        location = options["ics"] or options["rss"]
        source = options["source"] or urllib.parse.urlparse(location).netloc or "local file"
        text = self._read(location)
        items = parse_ics(text) if options["ics"] else parse_rss(text)
        if not items:
            self.stdout.write(self.style.WARNING("No usable entries found in the feed (nothing was written)."))
            return
        result = import_items(city, items, source=source, dry_run=options["dry_run"], past_days=options["past_days"])
        style = self.style.SUCCESS
        prefix = "[dry run] " if options["dry_run"] else ""
        self.stdout.write(
            style(
                f"{prefix}{source}: {result['total']} entries, {result['created']} created, "
                f"{result['updated']} updated, {result['skipped']} skipped (past or incomplete)."
            )
        )
