from datetime import timedelta

import pytest
from django.utils import timezone

from apps.cities.models import City
from apps.events.importers import import_items, parse_ics, parse_rss
from apps.events.models import CityEvent

SAMPLE_ICS = """BEGIN:VCALENDAR
VERSION:2.0
BEGIN:VEVENT
UID:event-1@example
SUMMARY:Tech meetup\\, Delhi
DESCRIPTION:Line one\\nLine two
LOCATION:Bharat Mandapam\\, New Delhi
DTSTART;TZID=Asia/Kolkata:20261215T180000
DTEND;TZID=Asia/Kolkata:20261215T200000
ORGANIZER:mailto:hello@example.com
END:VEVENT
BEGIN:VEVENT
UID:event-2@example
SUMMARY:Folded
 title
DTSTART:20261220T100000Z
END:VEVENT
BEGIN:VEVENT
UID:event-3@example
SUMMARY:No date event
END:VEVENT
END:VCALENDAR
"""

SAMPLE_RSS = """<?xml version="1.0"?>
<rss version="2.0"><channel>
<item>
  <title>Community cleanup</title>
  <description>Bring gloves.</description>
  <link>https://example.com/e/1</link>
  <guid>https://example.com/e/1</guid>
  <pubDate>Mon, 15 Dec 2026 10:00:00 +0530</pubDate>
</item>
<item>
  <title>No date item</title>
</item>
</channel></rss>
"""


def test_parse_ics_extracts_events():
    items = parse_ics(SAMPLE_ICS)
    assert len(items) == 2
    first = items[0]
    assert first["title"] == "Tech meetup, Delhi"
    assert first["location"] == "Bharat Mandapam, New Delhi"
    assert first["organizer"] == "hello@example.com"
    assert first["start_at"].tzinfo is not None
    assert first["end_at"] > first["start_at"]
    assert items[1]["title"] == "Foldedtitle"


def test_parse_ics_skips_entries_without_dates():
    items = parse_ics(SAMPLE_ICS)
    assert all(item.get("start_at") for item in items)


def test_parse_rss_extracts_dated_items():
    items = parse_rss(SAMPLE_RSS)
    assert len(items) == 1
    assert items[0]["title"] == "Community cleanup"
    assert items[0]["start_at"].tzinfo is not None


@pytest.mark.django_db
def test_import_items_dedupes_by_source_and_external_id():
    city = City.objects.create(slug="test-city", name="Test City")
    items = [{"title": "Event", "start_at": timezone.now() + timedelta(days=1), "uid": "u1"}]
    first = import_items(city, items, source="feed")
    second = import_items(city, items, source="feed")
    assert first["created"] == 1
    assert second["updated"] == 1
    assert CityEvent.objects.filter(city=city).count() == 1


@pytest.mark.django_db
def test_import_items_skips_past_and_incomplete():
    city = City.objects.create(slug="test-city-2", name="Test City 2")
    items = [
        {"title": "Old event", "start_at": timezone.now() - timedelta(days=5), "uid": "old"},
        {"title": "No start", "start_at": None, "uid": "nodate"},
        {"title": "", "start_at": timezone.now() + timedelta(days=1), "uid": "notitle"},
    ]
    result = import_items(city, items, source="feed")
    assert result["created"] == 0
    assert result["skipped"] == 3
    assert CityEvent.objects.count() == 0
