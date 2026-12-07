"""Analytics bridge. Uses the compiled C++ engine when available, else a Python fallback.

The C++ component is a supporting engine only; Python stays the main backend.
Benchmarks against Python are required before claiming any speed improvement.
"""
import math

try:
    import citypulse_analytics as _native
except Exception:
    _native = None

NATIVE_AVAILABLE = _native is not None


def summarize(values):
    clean = sorted(float(v) for v in values if v is not None)
    if not clean:
        return {"count": 0, "insufficient": True, "mean": None, "median": None, "stdev": None, "min": None, "max": None, "p90": None}
    count = len(clean)
    mean = sum(clean) / count
    median = clean[count // 2] if count % 2 else (clean[count // 2 - 1] + clean[count // 2]) / 2
    variance = sum((v - mean) ** 2 for v in clean) / count if count else 0
    p90 = clean[min(count - 1, math.ceil(0.9 * count) - 1)]
    return {"count": count, "insufficient": count < 2, "mean": round(mean, 3), "median": round(median, 3), "stdev": round(math.sqrt(variance), 3), "min": clean[0], "max": clean[-1], "p90": p90}


def trend(values):
    clean = [(index, float(v)) for index, v in enumerate(values) if v is not None]
    if len(clean) < 2:
        return {"slope": None, "direction": "insufficient", "insufficient": True}
    n = len(clean)
    mean_x = sum(x for x, _ in clean) / n
    mean_y = sum(y for _, y in clean) / n
    denominator = sum((x - mean_x) ** 2 for x, _ in clean)
    slope = sum((x - mean_x) * (y - mean_y) for x, y in clean) / denominator if denominator else 0
    return {"slope": round(slope, 4), "direction": "rising" if slope > 0 else ("falling" if slope < 0 else "flat"), "insufficient": False}
