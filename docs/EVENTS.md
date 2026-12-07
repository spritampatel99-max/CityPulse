# Events: importing from public calendars

CityPulse never fabricates events. Events come from one of two places:

1. Administrators creating them in the admin Events page.
2. The `import_events` command, which syncs a public calendar feed.

## Supported feeds

| Feed type | Example free sources |
|---|---|
| iCal (`.ics`) | Google Calendar public calendars, Luma calendar subscribe links, venue/organizer calendars, Meetup group exports |
| RSS / Atom | Organizer blogs and event listings that publish a feed |

Any source that publishes one of these works without a paid API. (Commudle's
API is a paid/partner product, so it is not integrated.)

## Usage

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py import_events --city delhi --ics "<feed URL>"
```

Options:

- `--source "Label"` - stored on every event (defaults to the feed host name).
- `--dry-run` - parse and count without writing.
- `--past-days N` - also import events that started up to N days ago.
- `--rss "<URL or file>"` - use an RSS/Atom feed instead of `--ics`.

Re-running the same import updates existing events instead of duplicating
them: events are matched by source + the feed's own entry id.

## Where to get a free `.ics` link

- **Google Calendar**: open a public calendar's settings and copy the
  "Secret address in iCal format" (or the public iCal address). Any organizer
  can publish a calendar for free.
- **Luma**: on a calendar page, use "Subscribe to calendar" to get its iCal
  URL.
- **Venues / organizers**: look for an "iCal", "ICS" or "Subscribe" link on
  their events page.

Imported events keep their `source` label, so every listing on the events page
shows where it came from. Entries with no date or no title are skipped and
reported in the command output - nothing is guessed.
