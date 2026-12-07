"""Freshness taxonomy: live | recent | historical | simulated | unavailable.

CityPulse never presents simulated or stale data as live. Stored provider data is
'recent' while within its TTL, otherwise 'historical' (and flagged stale). Missing
data is 'unavailable', never zero.
"""
from datetime import timedelta

from django.utils import timezone

TTL_SECONDS = {"weather": 7200, "air_quality": 21600, "traffic": 900, "transport": 300}


def classify(kind, data_source, retrieved_at):
    if retrieved_at is None:
        return {"freshness": "unavailable", "stale": False}
    if data_source == "simulated":
        return {"freshness": "simulated", "stale": False}
    ttl = TTL_SECONDS.get(kind, 3600)
    age = timezone.now() - retrieved_at
    if age <= timedelta(seconds=ttl):
        return {"freshness": "recent", "stale": False}
    return {"freshness": "historical", "stale": True}
