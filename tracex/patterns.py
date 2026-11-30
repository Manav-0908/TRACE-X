
"""Communication-pattern analysis for TRACE-X.

All detections are investigative leads, not proof of wrongdoing.
"""

from collections import defaultdict
from datetime import datetime
import re

import networkx as nx

from .labels import keyword_label


FMT = "%Y-%m-%d %H:%M:%S"


def _parse_timestamp(value):
    """Parse supported timestamps; return None if invalid."""
    if not value:
        return None

    try:
        return datetime.strptime(value, FMT)
    except (TypeError, ValueError):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(
                tzinfo=None
            )
        except (TypeError, ValueError, AttributeError):
            return None


def _owner(conn, case_id):
    """Return the case owner ID, or None if ownership is ambiguous."""
    rows = conn.execute(
        """
        SELECT contact_id
        FROM contacts
        WHERE case_id = ? AND is_owner = 1
        """,
        (case_id,)
    ).fetchall()

    if len(rows) != 1:
        return None

    return rows[0]["contact_id"]


def contact_features(conn, case_id):
    """Extract communication behaviour features for each non-owner contact."""
    owner = _owner(conn, case_id)

    if owner is None:
        return {}

    events = defaultdict(list)
    msg_total = defaultdict(int)
    msg_illicit = defaultdict(int)
    call_total = defaultdict(int)

    cursor = conn.execute(
        """
        SELECT sender_id, receiver_id, ts, text, label
        FROM messages
        WHERE case_id = ?
        """,
        (case_id,)
    )

    for row in cursor:
        if row["sender_id"] == owner:
            other = row["receiver_id"]
        elif row["receiver_id"] == owner:
            other = row["sender_id"]
        else:
            continue

        timestamp = _parse_timestamp(row["ts"])

        if timestamp is None:
            continue

        events[other].append(timestamp)
        msg_total[other] += 1

        label = row["label"]

        if label is None:
            label = keyword_label(row["text"])[0]

        if label != "normal":
            msg_illicit[other] += 1

    cursor = conn.execute(
        """
        SELECT caller_id, callee_id, ts
        FROM calls
        WHERE case_id = ?
        """,
        (case_id,)
    )

    for row in cursor:
        if row["caller_id"] == owner:
            other = row["callee_id"]
        elif row["callee_id"] == owner:
            other = row["caller_id"]
        else:
            continue

        timestamp = _parse_timestamp(row["ts"])

        if timestamp is None:
            continue

        events[other].append(timestamp)
        call_total[other] += 1

    features = {}

    for contact_id, times in events.items():
        times.sort()

        if not times:
            continue

        active_days = len({timestamp.date() for timestamp in times})

        if active_days == 0:
            continue

        night_events = sum(
            timestamp.hour >= 22 or timestamp.hour < 5
            for timestamp in times
        )

        message_count = msg_total[contact_id]

        features[contact_id] = {
            "contact_id": contact_id,
            "events": len(times),
            "message_events": message_count,
            "call_events": call_total[contact_id],
            "active_days": active_days,
            "first": times[0].strftime(FMT),
            "last": times[-1].strftime(FMT),
            "span_days": round(
                (times[-1] - times[0]).total_seconds() / 86400, 2
            ),
            "per_active_day": round(len(times) / active_days, 2),
            "night_ratio": round(night_events / len(times), 2),
            "illicit_ratio": round(
                msg_illicit[contact_id] / message_count, 2
            ) if message_count else 0.0
        }

    return features


def detect_burners(
    feats,
    min_events=6,
    max_span_days=4.0,
    min_per_day=3.0,
    min_illicit=0.3
):
    """Identify contacts with short-lived, high-frequency communication.

    A result is a potential burner lead, not a confirmed burner.
    """
    if min_events < 1:
        raise ValueError("min_events must be at least 1.")

    if max_span_days < 0 or min_per_day < 0:
        raise ValueError("Time and frequency thresholds cannot be negative.")

    if not 0 <= min_illicit <= 1:
        raise ValueError("min_illicit must be between 0 and 1.")

    results = []

    for feature in feats.values():
        if (
            feature["events"] >= min_events
            and feature["span_days"] <= max_span_days
            and feature["per_active_day"] >= min_per_day
            and feature["illicit_ratio"] >= min_illicit
        ):
            results.append({
                **feature,
                "classification": "potential_burner",
                "reason": (
                    f"{feature['events']} communication events over "
                    f"{feature['span_days']} days; "
                    f"{feature['illicit_ratio']:.0%} of messages flagged"
                )
            })

    return results


def build_graph(conn, case_id):
    """Build a weighted communication graph."""
    graph = nx.Graph()

    for row in conn.execute(
        """
        SELECT contact_id, name
        FROM contacts
        WHERE case_id = ?
        """,
        (case_id,)
    ):
        graph.add_node(row["contact_id"], name=row["name"])

    weights = defaultdict(int)

    cursor = conn.execute(
        """
        SELECT sender_id AS a, receiver_id AS b
        FROM messages
        WHERE case_id = ?

        UNION ALL

        SELECT caller_id AS a, callee_id AS b
        FROM calls
        WHERE case_id = ?
        """,
        (case_id, case_id)
    )

    for row in cursor:
        a, b = row["a"], row["b"]

        if not a or not b or a == b:
            continue

        edge = tuple(sorted((a, b)))
        weights[edge] += 1

    for (a, b), count in weights.items():
        graph.add_edge(
            a,
            b,
            weight=count,
            distance=1.0 / count
        )

    return graph


def graph_summary(graph):
    """Calculate graph metrics using communication strength correctly."""
    if graph.number_of_nodes() == 0:
        return {
            "degree": {},
            "betweenness": {},
            "communities": []
        }

    degree = nx.degree_centrality(graph)

    betweenness = nx.betweenness_centrality(
        graph,
        weight="distance"
    )

    if graph.number_of_edges() == 0:
        communities = [{node} for node in graph.nodes()]
    else:
        communities = [
            sorted(group)
            for group in nx.community.louvain_communities(
                graph,
                weight="weight",
                seed=42
            )
        ]

    return {
        "degree": degree,
        "betweenness": betweenness,
        "communities": communities
    }


def _normalize_number(number):
    """Normalize phone numbers for cross-case comparison."""
    if not number:
        return None

    digits = re.sub(r"\D", "", str(number))

    if not digits:
        return None

    # Treat a leading Indian country code as optional for comparison.
    if digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]

    return digits



def cross_case_matches(conn):
    """Find phone numbers shared across cases while preserving original formatting."""
    matches = {}

    for row in conn.execute(
        """
        SELECT number, case_id
        FROM contacts
        WHERE number IS NOT NULL AND TRIM(number) != ''
        ORDER BY number, case_id
        """
    ):
        original_number = str(row["number"]).strip()
        normalized = _normalize_number(original_number)

        if not normalized:
            continue

        if normalized not in matches:
            matches[normalized] = {
                "number": original_number,
                "cases": set()
            }

        matches[normalized]["cases"].add(row["case_id"])

    return [
        {
            "number": item["number"],
            "cases": sorted(item["cases"])
        }
        for item in matches.values()
        if len(item["cases"]) > 1
    ]
