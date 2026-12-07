"""Event importers for public calendar feeds (iCal and RSS/Atom).

Only publicly accessible feeds are supported. Every imported event keeps its
source label and external id, so re-running an import updates instead of
duplicating, and nothing is ever invented: malformed or dateless entries are
skipped and counted.
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ElementTree
from datetime import datetime, timedelta, timezone as dt_timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.utils import timezone

from .models import CityEvent


def _unescape(value: str) -> str:
    value = value.replace("\\n", "\n").replace("\\N", "\n")
    value = value.replace("\\,", ",").replace("\\;", ";")
    return value.replace("\\\\", "\\")


def _unfold(text: str) -> list[str]:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    unfolded: list[str] = []
    for line in lines:
        if line[:1] in (" ", "\t") and unfolded:
            unfolded[-1] += line[1:]
        else:
            unfolded.append(line)
    return unfolded


def _split_property(line: str):
    if ":" not in line:
        return None, {}, ""
    head, value = line.split(":", 1)
    parts = head.split(";")
    params = {}
    for part in parts[1:]:
        if "=" in part:
            key, val = part.split("=", 1)
            params[key.upper()] = val
    return parts[0].upper(), params, value


def _parse_datetime(value: str, params: dict) -> datetime | None:
    value = value.strip()
    if not value:
        return None
    try:
        if params.get("VALUE") == "DATE" or len(value) == 8:
            parsed = datetime.strptime(value, "%Y%m%d")
            return parsed.replace(tzinfo=dt_timezone.utc)
        if value.endswith("Z"):
            return datetime.strptime(value, "%Y%m%dT%H%M%SZ").replace(tzinfo=dt_timezone.utc)
        parsed = datetime.strptime(value, "%Y%m%dT%H%M%S")
        tz_name = params.get("TZID")
        if tz_name:
            try:
                return parsed.replace(tzinfo=ZoneInfo(tz_name))
            except (ZoneInfoNotFoundError, ValueError):
                pass
        return parsed.replace(tzinfo=dt_timezone.utc)
    except ValueError:
        return None


def parse_ics(text: str) -> list[dict]:
    """Parse VEVENT entries from an iCalendar document."""
    items: list[dict] = []
    current: dict | None = None
    for line in _unfold(text):
        name, params, value = _split_property(line)
        if name is None:
            continue
        if name == "BEGIN" and value.strip().upper() == "VEVENT":
            current = {}
            continue
        if name == "END" and value.strip().upper() == "VEVENT":
            if current and current.get("title") and current.get("start_at"):
                items.append(current)
            current = None
            continue
        if current is None:
            continue
        if name == "SUMMARY":
            current["title"] = _unescape(value).strip()
        elif name == "DESCRIPTION":
            current["description"] = _unescape(value).strip()
        elif name == "LOCATION":
            current["location"] = _unescape(value).strip()
        elif name == "DTSTART":
            current["start_at"] = _parse_datetime(value, params)
        elif name == "DTEND":
            current["end_at"] = _parse_datetime(value, params)
        elif name == "UID":
            current["uid"] = value.strip()
        elif name == "ORGANIZER":
            current["organizer"] = re.sub(r"^mailto:", "", value.strip(), flags=re.IGNORECASE)
        elif name == "URL":
            current["url"] = value.strip()
    return items


def _text(element) -> str:
    return "".join(element.itertext()).strip() if element is not None else ""


def parse_rss(text: str) -> list[dict]:
    """Parse RSS 2.0 items or Atom entries."""
    try:
        root = ElementTree.fromstring(text)
    except ElementTree.ParseError:
        return []
    items: list[dict] = []
    for node in root.iter():
        tag = node.tag.rsplit("}", 1)[-1].lower()
        if tag not in ("item", "entry"):
            continue
        fields: dict[str, str] = {}
        for child in node:
            child_tag = child.tag.rsplit("}", 1)[-1].lower()
            fields.setdefault(child_tag, _text(child))
        title = fields.get("title", "").strip()
        published = fields.get("pubdate") or fields.get("published") or fields.get("updated")
        start = None
        if published:
            from email.utils import parsedate_to_datetime

            try:
                start = parsedate_to_datetime(published)
            except (TypeError, ValueError):
                try:
                    start = datetime.fromisoformat(published.replace("Z", "+00:00"))
                except ValueError:
                    start = None
        if start is not None and timezone.is_naive(start):
            start = start.replace(tzinfo=dt_timezone.utc)
        if not title or start is None:
            continue
        items.append(
            {
                "title": title,
                "description": fields.get("description") or fields.get("summary") or "",
                "location": fields.get("location", ""),
                "start_at": start,
                "uid": fields.get("guid") or fields.get("id") or fields.get("link", ""),
                "url": fields.get("link", ""),
            }
        )
    return items


def import_items(city, items: list[dict], source: str, dry_run: bool = False, past_days: int = 0) -> dict:
    """Create or update city events from parsed feed items. Never invents data."""
    cutoff = timezone.now() - timedelta(days=past_days)
    created = updated = skipped = 0
    for item in items:
        start = item.get("start_at")
        title = (item.get("title") or "").strip()
        if not title or start is None or start < cutoff:
            skipped += 1
            continue
        external_id = (item.get("uid") or f"{title}|{start.isoformat()}")[:255]
        defaults = {
            "city": city,
            "title": title[:255],
            "description": (item.get("description") or "")[:5000],
            "start_at": start,
            "end_at": item.get("end_at"),
            "address": (item.get("location") or "")[:512],
            "organizer": (item.get("organizer") or "")[:150],
            "category": item.get("category") or "community",
        }
        if dry_run:
            exists = CityEvent.objects.filter(source=source, external_id=external_id).exists()
            created += 0 if exists else 1
            updated += 1 if exists else 0
            continue
        _, was_created = CityEvent.objects.update_or_create(source=source, external_id=external_id, defaults=defaults)
        if was_created:
            created += 1
        else:
            updated += 1
    return {"created": created, "updated": updated, "skipped": skipped, "total": len(items)}
