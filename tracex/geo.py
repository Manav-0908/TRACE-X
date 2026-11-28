
from datetime import datetime, timezone
from math import radians, sin, cos, asin, sqrt, isfinite

FMT = "%Y-%m-%d %H:%M:%S"
EARTH_RADIUS_KM = 6371.0


def parse_timestamp(value):
    """Convert supported timestamp strings into datetime objects."""
    if not value:
        return None

    if isinstance(value, datetime):
        return value

    value = str(value).strip()

    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        pass

    formats = [
        FMT,
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
        "%d-%m-%Y %H:%M:%S"
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue

    return None


def normalize_datetime(value):
    """Normalize aware timestamps to UTC and accept ISO strings."""
    result = parse_timestamp(value)

    if result is None:
        return None

    if result.tzinfo is not None:
        result = result.astimezone(timezone.utc).replace(tzinfo=None)

    return result


def valid_coordinates(lat, lon):
    """Check whether latitude and longitude are valid."""
    try:
        lat = float(lat)
        lon = float(lon)
    except (TypeError, ValueError):
        return False

    return (
        isfinite(lat)
        and isfinite(lon)
        and -90 <= lat <= 90
        and -180 <= lon <= 180
    )


def haversine_km(lat1, lon1, lat2, lon2):
    """Calculate the great-circle distance between two GPS points."""
    if not all(valid_coordinates(lat, lon) for lat, lon in [
        (lat1, lon1),
        (lat2, lon2)
    ]):
        raise ValueError("Invalid latitude or longitude")

    lat1 = float(lat1)
    lon1 = float(lon1)
    lat2 = float(lat2)
    lon2 = float(lon2)

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1))
        * cos(radians(lat2))
        * sin(dlon / 2) ** 2
    )

    a = max(0.0, min(1.0, a))

    return 2 * EARTH_RADIUS_KM * asin(sqrt(a))


def locations_between(conn, case_id, start=None, end=None):
    """Return valid location records within an optional time range."""
    start_time = normalize_datetime(start) if start is not None else None
    end_time = normalize_datetime(end) if end is not None else None

    if start is not None and start_time is None:
        raise ValueError("Invalid start timestamp")

    if end is not None and end_time is None:
        raise ValueError("Invalid end timestamp")

    if start_time and end_time and start_time > end_time:
        raise ValueError("Start timestamp cannot be after end timestamp")

    cursor = conn.execute(
        """
        SELECT *
        FROM locations
        WHERE case_id = ?
        ORDER BY ts
        """,
        (case_id,)
    )

    result = []

    for row in cursor:
        location = dict(row)
        timestamp = normalize_datetime(location.get("ts"))

        if timestamp is None:
            continue

        if start_time is not None and timestamp < start_time:
            continue

        if end_time is not None and timestamp > end_time:
            continue

        result.append(location)

    return result


def impossible_jumps(conn, case_id, max_kmh=200.0):
    """
    Detect consecutive valid GPS observations exceeding max_kmh.

    Processes database rows one at a time to avoid loading the
    entire location history into memory.
    """
    if not isinstance(max_kmh, (int, float)) or not isfinite(max_kmh) or max_kmh <= 0:
        raise ValueError("max_kmh must be a positive number")

    cursor = conn.execute(
        """
        SELECT loc_id, ts, lat, lon
        FROM locations
        WHERE case_id = ?
        ORDER BY ts
        """,
        (case_id,)
    )

    flagged = []
    previous = None

    for row in cursor:
        timestamp = normalize_datetime(row["ts"])

        if timestamp is None:
            continue

        if not valid_coordinates(row["lat"], row["lon"]):
            continue

        current = {
            "loc_id": row["loc_id"],
            "ts": timestamp,
            "lat": float(row["lat"]),
            "lon": float(row["lon"])
        }

        if previous is not None:
            hours = (
                current["ts"] - previous["ts"]
            ).total_seconds() / 3600

            if hours > 0:
                distance = haversine_km(
                    previous["lat"],
                    previous["lon"],
                    current["lat"],
                    current["lon"]
                )

                speed = distance / hours

                if speed > max_kmh:
                    flagged.append({
                        "from": previous["loc_id"],
                        "to": current["loc_id"],
                        "km": round(distance, 1),
                        "kmh": round(speed)
                    })

        previous = current

    return flagged
