"""Statement verification: extract claims, find supporting or contradicting
records, and return evidence IDs.

Important: This is a rule-based investigative aid. It does not establish
the truth of a statement or prove that an event did not happen.
"""

import re
from datetime import datetime, timedelta

from .geo import haversine_km, locations_between
from .labels import keyword_label


MONTHS = {
    month: index
    for index, month in enumerate(
        [
            "january", "february", "march", "april", "may", "june",
            "july", "august", "september", "october", "november",
            "december"
        ],
        1
    )
}

MON = "|".join(MONTHS)

PARTS = {
    "morning": (5, 12),
    "afternoon": (12, 17),
    "evening": (17, 24),
    "night": (21, 24)
}

NEG = re.compile(
    r"\b(never|not|no|nothing|didn't|haven't|wasn't|weren't)\b|n't",
    re.I
)

COMM = re.compile(
    r"\b(spoke|spoken|talk\w*|call\w*|messag\w*|text\w*|"
    r"contact\w*|chat\w*|communicat\w*|met)\b",
    re.I
)

MONEY = re.compile(
    r"\b(money|hawala|transfer\w*|payment\w*|cash|"
    r"settlement|financial)\b",
    re.I
)

DRUGS = re.compile(
    r"\b(drugs?|maal|narcotics?|packet\w*|supply)\b",
    re.I
)

WAS = re.compile(
    r"\b(was|were|stayed|remained|been)\b",
    re.I
)


def parse_window(sentence, year=None):
    """Extract a date/time window from a statement.

    Supported examples:
      - between 12 and 15 March
      - between March 12 and 15
      - on 12 March
      - March 12
      - 12 March evening
    """

    if year is None:
        year = datetime.now().year

    text = sentence.lower()

    # Between 12 and 15 March
    match = re.search(
        rf"between\s+(\d{{1,2}})(?:st|nd|rd|th)?"
        rf"\s+and\s+(\d{{1,2}})(?:st|nd|rd|th)?"
        rf"\s+({MON})",
        text
    )

    if match:
        month = MONTHS[match.group(3)]
        first_day = int(match.group(1))
        last_day = int(match.group(2))

        start = datetime(year, month, first_day)
        end = datetime(year, month, last_day, 23, 59, 59)

        if end < start:
            raise ValueError("The end date is before the start date.")

        return start, end

    # Between March 12 and 15
    match = re.search(
        rf"between\s+({MON})\s+(\d{{1,2}})(?:st|nd|rd|th)?"
        rf"\s+and\s+(\d{{1,2}})(?:st|nd|rd|th)?",
        text
    )

    if match:
        month = MONTHS[match.group(1)]
        first_day = int(match.group(2))
        last_day = int(match.group(3))

        start = datetime(year, month, first_day)
        end = datetime(year, month, last_day, 23, 59, 59)

        if end < start:
            raise ValueError("The end date is before the start date.")

        return start, end

    # A single date
    match = re.search(
        rf"(\d{{1,2}})(?:st|nd|rd|th)?\s+({MON})",
        text
    )

    if match:
        day = int(match.group(1))
        month = MONTHS[match.group(2)]
    else:
        match = re.search(
            rf"({MON})\s+(\d{{1,2}})(?:st|nd|rd|th)?",
            text
        )

        if not match:
            return None, None

        month = MONTHS[match.group(1)]
        day = int(match.group(2))

    start_hour = 0
    end_hour = 24

    for period, hours in PARTS.items():
        if re.search(rf"\b{period}\b", text):
            start_hour, end_hour = hours
            break

    base = datetime(year, month, day)

    start = base + timedelta(hours=start_hour)
    end = base + timedelta(hours=end_hour) - timedelta(seconds=1)

    return start, end


def _parse_timestamp(value):
    """Parse common SQLite timestamp formats safely."""

    if not value:
        return None

    value = str(value).strip()

    try:
        # Handles ISO timestamps, including timezone offsets.
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        pass

    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d"
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue

    return None


def _in_window(timestamp, claim):
    """Check a record timestamp against a claim's time window."""

    record_time = _parse_timestamp(timestamp)

    if record_time is None:
        return False

    start = claim.get("start")
    end = claim.get("end")

    # Compare naive timestamps consistently when the database contains
    # a mixture of timezone-aware and timezone-naive timestamps.
    if record_time.tzinfo is not None:
        record_time = record_time.replace(tzinfo=None)

    if start is not None and record_time < start:
        return False

    if end is not None and record_time > end:
        return False

    return True


def _date_filter(claim):
    """Build a broad date filter usable with common SQLite timestamp strings.

    The exact time boundaries are checked again by _in_window().
    """

    start = claim.get("start")
    end = claim.get("end")

    if start is None or end is None:
        return "", []

    first_day = start.strftime("%Y-%m-%d")
    day_after_end = (end + timedelta(days=1)).strftime("%Y-%m-%d")

    return " AND ts >= ? AND ts < ?", [first_day, day_after_end]


def find_contact(sentence, contacts):
    """Find an unambiguous contact mentioned in a statement."""

    text = sentence.lower()

    # Prefer full-name matches.
    full_matches = []

    for contact in contacts:
        if contact.get("is_owner"):
            continue

        name = (contact.get("name") or "").strip()

        if not name or name.lower() == "unknown":
            continue

        if re.search(rf"\b{re.escape(name.lower())}\b", text):
            full_matches.append(contact)

    if len(full_matches) == 1:
        return full_matches[0]

    if len(full_matches) > 1:
        return None

    # Fall back to a first-name match only when it is unique.
    first_matches = []

    for contact in contacts:
        if contact.get("is_owner"):
            continue

        name = (contact.get("name") or "").strip()

        if not name:
            continue

        first_name = re.split(r"[\s(]", name)[0].lower()

        if len(first_name) >= 3 and first_name != "unknown":
            if re.search(rf"\b{re.escape(first_name)}\b", text):
                first_matches.append(contact)

    if len(first_matches) == 1:
        return first_matches[0]

    return None


def extract_claims(statement, contacts, places, year=None):
    """Split a statement into claims that this verifier understands."""

    claims = []

    if not statement or not statement.strip():
        return claims

    parts = []

    sentences = re.split(r"(?<=[.!?;])\s+", statement.strip())

    for sentence in sentences:
        split_parts = re.split(
            r",?\s+and\s+(?=I\b)",
            sentence,
            flags=re.I
        )

        parts.extend(
            part.strip()
            for part in split_parts
            if part.strip()
        )

    for part in parts:
        negated = bool(NEG.search(part))

        base = {
            "text": part,
            "negated": negated,
            "start": None,
            "end": None
        }

        try:
            start, end = parse_window(part, year)
        except ValueError as error:
            claims.append({
                **base,
                "type": "invalid_date",
                "date_error": str(error)
            })
            continue

        base["start"] = start
        base["end"] = end

        contact = find_contact(part, contacts)

        if contact and COMM.search(part):
            claims.append({
                **base,
                "type": "contact",
                "contact_id": contact["contact_id"],
                "contact_name": contact["name"]
            })

        elif MONEY.search(part) or DRUGS.search(part):
            topic = "financial" if MONEY.search(part) else "narcotics"

            claims.append({
                **base,
                "type": "topic",
                "topic": topic
            })

        else:
            place = None

            if re.search(r"\bhome\b", part, re.I):
                place = "home"
            else:
                matches = [
                    known_place
                    for known_place in places
                    if known_place
                    and re.search(
                        rf"\b{re.escape(known_place)}\b",
                        part,
                        re.I
                    )
                ]

                if len(matches) == 1:
                    place = matches[0]

            if place and WAS.search(part):
                claims.append({
                    **base,
                    "type": "location",
                    "place": place
                })

    return claims


def _ev(kind, record_id, timestamp, summary):
    return {
        "id": record_id,
        "kind": kind,
        "ts": timestamp,
        "summary": summary
    }


def _decide(claim, evidence, description):
    """Decide whether records support or contradict a claim."""

    if claim["negated"]:
        if evidence:
            return {
                "verdict": "CONTRADICTED",
                "evidence": evidence,
                "explanation": (
                    f"Found {len(evidence)} record(s) of "
                    f"{description}, which conflicts with the denial."
                )
            }

        return {
            "verdict": "NOT_CONTRADICTED",
            "evidence": [],
            "explanation": (
                f"No record of {description} was found. "
                "This does not prove that it never happened."
            )
        }

    if evidence:
        return {
            "verdict": "SUPPORTED",
            "evidence": evidence,
            "explanation": (
                f"Found {len(evidence)} record(s) of {description}."
            )
        }

    return {
        "verdict": "NO_EVIDENCE",
        "evidence": [],
        "explanation": f"No record of {description} was found."
    }


def verify_contact(conn, case_id, claim):
    """Search messages and calls between the owner and a contact."""

    owner_row = conn.execute(
        """
        SELECT contact_id
        FROM contacts
        WHERE case_id = ? AND is_owner = 1
        LIMIT 1
        """,
        (case_id,)
    ).fetchone()

    if owner_row is None:
        return {
            "verdict": "NO_EVIDENCE",
            "evidence": [],
            "explanation": (
                "The case has no owner contact configured. "
                "Communication records cannot be matched reliably."
            )
        }

    owner_id = owner_row["contact_id"]
    other_id = claim["contact_id"]

    date_sql, date_params = _date_filter(claim)

    evidence = []

    message_query = f"""
        SELECT msg_id, ts, text
        FROM messages
        WHERE case_id = ?
          AND (
              (sender_id = ? AND receiver_id = ?)
              OR
              (sender_id = ? AND receiver_id = ?)
          )
          {date_sql}
        ORDER BY ts
    """

    message_params = [
        case_id,
        owner_id,
        other_id,
        other_id,
        owner_id,
        *date_params
    ]

    for record in conn.execute(message_query, message_params):
        if _in_window(record["ts"], claim):
            evidence.append(
                _ev(
                    "message",
                    record["msg_id"],
                    record["ts"],
                    record["text"] or ""
                )
            )

    call_query = f"""
        SELECT call_id, ts, duration_s
        FROM calls
        WHERE case_id = ?
          AND (
              (caller_id = ? AND callee_id = ?)
              OR
              (caller_id = ? AND callee_id = ?)
          )
          {date_sql}
        ORDER BY ts
    """

    call_params = [
        case_id,
        owner_id,
        other_id,
        other_id,
        owner_id,
        *date_params
    ]

    for record in conn.execute(call_query, call_params):
        if _in_window(record["ts"], claim):
            evidence.append(
                _ev(
                    "call",
                    record["call_id"],
                    record["ts"],
                    f"Call duration: {record['duration_s']} seconds"
                )
            )

    evidence.sort(key=lambda item: item["ts"] or "")

    return _decide(
        claim,
        evidence,
        f"communication with {claim['contact_name']}"
    )


def verify_topic(conn, case_id, claim):
    """Search messages for financial or narcotics-related evidence."""

    date_sql, date_params = _date_filter(claim)

    query = f"""
        SELECT msg_id, ts, text, label
        FROM messages
        WHERE case_id = ?
          {date_sql}
        ORDER BY ts
    """

    params = [case_id, *date_params]

    evidence = []

    # Iterate over the cursor rather than loading the entire result set
    # into a Python list. This reduces memory use for large cases.
    for record in conn.execute(query, params):
        if not _in_window(record["ts"], claim):
            continue

        label = record["label"]

        if not label:
            label = keyword_label(record["text"] or "")[0]

        if label == claim["topic"]:
            evidence.append(
                _ev(
                    "message",
                    record["msg_id"],
                    record["ts"],
                    record["text"] or ""
                )
            )

    return _decide(
        claim,
        evidence,
        f"{claim['topic']}-related messages"
    )


def verify_location(conn, case_id, claim):
    """Compare recorded phone locations with a known reference location."""

    locations = locations_between(
        conn,
        case_id,
        claim["start"],
        claim["end"]
    )

    if not locations:
        return {
            "verdict": "NO_EVIDENCE",
            "evidence": [],
            "explanation": (
                "No location records were found in the requested time window."
            )
        }

    reference = conn.execute(
        """
        SELECT lat, lon
        FROM locations
        WHERE case_id = ?
          AND lower(place) = ?
          AND lat IS NOT NULL
          AND lon IS NOT NULL
        ORDER BY ts
        LIMIT 1
        """,
        (case_id, claim["place"].lower())
    ).fetchone()

    if reference is None:
        return {
            "verdict": "NO_EVIDENCE",
            "evidence": [],
            "explanation": (
                f"No usable reference coordinates are available "
                f"for '{claim['place']}'."
            )
        }

    at_location = []
    away_from_location = []

    for location in locations:
        if location["lat"] is None or location["lon"] is None:
            continue

        distance = haversine_km(
            reference["lat"],
            reference["lon"],
            location["lat"],
            location["lon"]
        )

        evidence = _ev(
            "location",
            location["loc_id"],
            location["ts"],
            (
                f"{location['place']} "
                f"({location['lat']:.4f}, {location['lon']:.4f}); "
                f"{distance:.2f} km from reference"
            )
        )

        if distance <= 0.5:
            at_location.append(evidence)
        else:
            away_from_location.append(evidence)

    if not at_location and not away_from_location:
        return {
            "verdict": "NO_EVIDENCE",
            "evidence": [],
            "explanation": (
                "Location records exist, but none contain usable coordinates."
            )
        }

    if claim["negated"]:
        if at_location:
            return {
                "verdict": "CONTRADICTED",
                "evidence": at_location,
                "explanation": (
                    f"The phone has recorded location points within "
                    f"500 metres of {claim['place']}."
                )
            }

        return {
            "verdict": "NOT_CONTRADICTED",
            "evidence": away_from_location,
            "explanation": (
                f"No recorded location point was within 500 metres of "
                f"{claim['place']} during this window. "
                "This does not prove the phone was never there."
            )
        }

    if away_from_location:
        return {
            "verdict": "CONTRADICTED",
            "evidence": away_from_location,
            "explanation": (
                f"At least one recorded phone location was more than "
                f"500 metres from {claim['place']} during this window. "
                f"{len(at_location)} record(s) were near the claimed place "
                f"and {len(away_from_location)} record(s) were away."
            )
        }

    return {
        "verdict": "SUPPORTED",
        "evidence": at_location,
        "explanation": (
            f"All usable location records in this window were within "
            f"500 metres of {claim['place']}."
        )
    }

    return {
        "verdict": "SUPPORTED",
        "evidence": at_location,
        "explanation": (
            f"All usable location records in this window were within "
            f"500 metres of {claim['place']}."
        )
    }


def verify_statement(conn, case_id, statement, year=None):
    """Verify all claims that can be extracted from a statement."""

    contacts = [
        dict(record)
        for record in conn.execute(
            "SELECT * FROM contacts WHERE case_id = ?",
            (case_id,)
        )
    ]

    places = {
        record["place"]
        for record in conn.execute(
            """
            SELECT DISTINCT place
            FROM locations
            WHERE case_id = ?
              AND place IS NOT NULL
            """,
            (case_id,)
        )
        if record["place"].lower() != "home"
    }

    claims = extract_claims(
        statement,
        contacts,
        sorted(places),
        year
    )

    results = []

    for claim in claims:
        if claim["type"] == "invalid_date":
            result = {
                "verdict": "INVALID_DATE",
                "evidence": [],
                "explanation": claim["date_error"]
            }

        elif claim["type"] == "contact":
            result = verify_contact(conn, case_id, claim)

        elif claim["type"] == "topic":
            result = verify_topic(conn, case_id, claim)

        elif claim["type"] == "location":
            result = verify_location(conn, case_id, claim)

        else:
            continue

        results.append({
            "claim": claim["text"],
            "type": claim["type"],
            **result
        })

    return results