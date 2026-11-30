
"""Synthetic forensic cases.

These records are demonstration data, not evidence from real devices.
This module stands in for a real UFDR parser until real data is available.
"""

from datetime import datetime
from .db import init_db


NUMBER_BURNER = "+91-70039-00009"
FMT = "%Y-%m-%d %H:%M:%S"


CASE_A = {
    "case_id": "C0417",
    "title": "CASE/2026/0417 - Narcotics and Financial Network",
    "device": "Samsung Galaxy A54 (Device Alpha)",
    "extracted_on": "2026-08-17",
    "contacts": [
        ("C1", "Rohan Mehta", "+91-98200-00001", 1),
        ("C2", "Kabir Sheikh", "+91-99209-00002", 0),
        ("C3", "Ayesha Qureshi", "+91-88509-00003", 0),
        ("C4", "Unknown Number", NUMBER_BURNER, 0),
        ("C5", "Maa", "+91-98229-00005", 0),
        ("C6", "Vikram", "+91-97659-00006", 0),
        ("C7", "Divya", "+91-96529-00007", 0),
    ],
    "messages": [
        ("M001", "C5", "C1", "SMS", "2026-08-10 09:12:00", "Beta khana kha liya? call kar jab time mile.", 0),
        ("M002", "C1", "C6", "WhatsApp", "2026-08-10 14:20:00", "Bhai match dekhne aa raha hai kal?", 0),
        ("M003", "C2", "C1", "WhatsApp", "2026-08-11 19:44:00", "Packet ready hai kal tak, delivery point wahi purana rakhna.", 0),
        ("M004", "C1", "C2", "WhatsApp", "2026-08-11 19:51:00", "Thik hai, maal pura hai na check kar lena bhejne se pehle.", 0),
        ("M005", "C3", "C1", "WhatsApp", "2026-08-12 10:03:00", "Advance bhej diya kya us party ko? settlement 40 baaki hai.", 0),
        ("M006", "C1", "C3", "WhatsApp", "2026-08-12 10:15:00", "Hawala se transfer kal ho jayega, cash ready rakhna apni taraf se.", 0),
        ("M007", "C7", "C1", "WhatsApp", "2026-08-12 18:30:00", "Kal birthday party hai, aaega na?", 0),
        ("M008", "C4", "C1", "Telegram", "2026-08-13 22:04:00", "Location bhej jaldi.", 0),
        ("M009", "C1", "C4", "Telegram", "2026-08-13 22:10:00", "Bhej diya, wahi jagah jaise pehle.", 0),
        ("M010", "C2", "C1", "WhatsApp", "2026-08-14 08:15:00", "Risk hai bhai, pulis active hai area mein aaj kal.", 0),
        ("M011", "C1", "C2", "WhatsApp", "2026-08-14 08:22:00", "Thoda time nikaal lete hai fir, careful rehna.", 0),
        ("M012", "C4", "C1", "Telegram", "2026-08-14 23:40:00", "Kaam ho gaya, sab set.", 0),
        ("M013", "C1", "C4", "Telegram", "2026-08-14 23:44:00", "Good, number band kar dena ab, contact nahi karna wapas.", 0),
        ("M014", "C1", "C2", "WhatsApp", "2026-08-15 07:10:00", "usko bata dena maal safe pahunch gaya", 1),
        ("M015", "C6", "C1", "WhatsApp", "2026-08-15 12:00:00", "Assignment submit kiya?", 0),
        ("M016", "C3", "C1", "WhatsApp", "2026-08-15 16:22:00", "Hisaab clear ho gaya apni taraf se, confirm karna.", 0),
        ("M017", "C1", "C3", "WhatsApp", "2026-08-15 16:30:00", "Haan settlement clear, transfer confirm ho gaya.", 0),
        ("M018", "C4", "C1", "Telegram", "2026-08-16 01:12:00", "Delete kar sab kuch apni taraf se.", 0),
        ("M019", "C5", "C1", "SMS", "2026-08-16 09:00:00", "Ghar kab aa raha hai?", 0),
        ("M020", "C7", "C1", "WhatsApp", "2026-08-16 11:15:00", "Party achi thi kal, thanks for coming!", 0),
    ],
    "calls": [
        ("K001", "C5", "C1", "2026-08-10 20:00:00", 252),
        ("K002", "C1", "C6", "2026-08-10 21:15:00", 123),
        ("K003", "C2", "C1", "2026-08-11 20:05:00", 100),
        ("K004", "C3", "C1", "2026-08-12 09:50:00", 202),
        ("K005", "C4", "C1", "2026-08-13 21:58:00", 48),
        ("K006", "C1", "C4", "2026-08-13 22:30:00", 65),
        ("K007", "C4", "C1", "2026-08-14 07:40:00", 32),
        ("K008", "C4", "C1", "2026-08-14 13:12:00", 55),
        ("K009", "C1", "C4", "2026-08-14 21:03:00", 252),
        ("K010", "C4", "C1", "2026-08-14 23:36:00", 41),
        ("K011", "C6", "C1", "2026-08-15 11:20:00", 310),
        ("K012", "C4", "C1", "2026-08-15 19:02:00", 38),
        ("K013", "C4", "C1", "2026-08-16 01:05:00", 22),
        ("K014", "C1", "C3", "2026-08-16 08:00:00", 170),
        ("K015", "C5", "C1", "2026-08-16 20:00:00", 360),
    ],
    "locations": [
        ("L010", "2026-08-12 20:00:00", 26.8467, 80.9462, "Home"),
        ("L011", "2026-08-13 20:00:00", 26.8467, 80.9462, "Home"),
        ("L019", "2026-08-14 17:00:00", 26.8467, 80.9462, "Home"),
        ("L020", "2026-08-14 20:00:00", 26.8467, 80.9462, "Home"),
        ("L021", "2026-08-14 21:03:00", 26.8830, 81.0200, "Sector 12"),
        ("L022", "2026-08-14 22:40:00", 26.8831, 81.0201, "Sector 12"),
        ("L023", "2026-08-14 23:50:00", 26.8830, 81.0199, "Sector 12"),
        ("L030", "2026-08-15 20:00:00", 26.8467, 80.9462, "Home"),
    ],
}


CASE_B = {
    "case_id": "C0298",
    "title": "CASE/2026/0298 - Extortion, Sector 12",
    "device": "Redmi Note 12 (Device Bravo)",
    "extracted_on": "2026-08-12",
    "contacts": [
        ("C1", "Imran Qadri", "+91-90000-11111", 1),
        ("C2", "Unknown Caller", NUMBER_BURNER, 0),
        ("C3", "Shop Staff", "+91-90000-22222", 0),
    ],
    "messages": [
        ("M001", "C2", "C1", "SMS", "2026-08-09 21:10:00", "Paisa kal tak nahi aaya to dekh lena.", 0),
        ("M002", "C2", "C1", "SMS", "2026-08-10 09:30:00", "Police ko kuch bola to achha nahi hoga.", 0),
        ("M003", "C3", "C1", "WhatsApp", "2026-08-10 11:00:00", "Boss shop kab khulegi aaj?", 0),
    ],
    "calls": [
        ("K001", "C2", "C1", "2026-08-09 21:00:00", 40),
    ],
    "locations": [],
}


def _validate_timestamp(value, field_name):
    """Reject timestamps that cannot be parsed using the project's format."""
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a timestamp string.")

    try:
        datetime.strptime(value, FMT)
    except ValueError as exc:
        raise ValueError(
            f"Invalid {field_name}: {value!r}. Expected YYYY-MM-DD HH:MM:SS."
        ) from exc


def _validate_case(case):
    """Validate synthetic records before writing anything to the database."""
    required = {"case_id", "title", "device", "extracted_on",
                "contacts", "messages", "calls", "locations"}

    if not isinstance(case, dict) or not required.issubset(case):
        raise ValueError("Case is missing one or more required fields.")

    for key in ("case_id", "title", "device", "extracted_on"):
        if not isinstance(case[key], str) or not case[key].strip():
            raise ValueError(f"Case field {key!r} must be a non-empty string.")

    try:
        datetime.strptime(case["extracted_on"], "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError("extracted_on must use YYYY-MM-DD format.") from exc

    contacts = case["contacts"]
    if not isinstance(contacts, (list, tuple)) or not contacts:
        raise ValueError("A case must contain at least one contact.")

    contact_ids = set()
    owner_count = 0

    for item in contacts:
        if len(item) != 4:
            raise ValueError("Each contact must contain four values.")

        cid, name, number, owner = item
        if not all(isinstance(v, str) and v.strip() for v in (cid, name, number)):
            raise ValueError("Contact ID, name and number must be non-empty strings.")
        if cid in contact_ids:
            raise ValueError(f"Duplicate contact ID: {cid}")
        if owner not in (0, 1):
            raise ValueError("Contact owner flag must be 0 or 1.")

        contact_ids.add(cid)
        owner_count += owner

    if owner_count != 1:
        raise ValueError("Each synthetic case must have exactly one device owner.")

    for item in case["messages"]:
        if len(item) != 7:
            raise ValueError("Each message must contain seven values.")

        mid, sender, receiver, app, ts, body, deleted = item
        if sender not in contact_ids or receiver not in contact_ids:
            raise ValueError(f"Message {mid!r} references an unknown contact.")
        if not isinstance(body, str) or not body.strip():
            raise ValueError(f"Message {mid!r} has empty message text.")
        if not isinstance(app, str) or not app.strip():
            raise ValueError(f"Message {mid!r} has an empty app name.")
        if deleted not in (0, 1):
            raise ValueError(f"Message {mid!r} has an invalid deleted flag.")
        _validate_timestamp(ts, f"message {mid} timestamp")

    for item in case["calls"]:
        if len(item) != 5:
            raise ValueError("Each call must contain five values.")

        kid, caller, receiver, ts, duration = item
        if caller not in contact_ids or receiver not in contact_ids:
            raise ValueError(f"Call {kid!r} references an unknown contact.")
        if isinstance(duration, bool) or not isinstance(duration, int) or duration < 0:
            raise ValueError(f"Call {kid!r} has an invalid duration.")
        _validate_timestamp(ts, f"call {kid} timestamp")

    for item in case["locations"]:
        if len(item) != 5:
            raise ValueError("Each location must contain five values.")

        lid, ts, lat, lon, place = item
        if isinstance(lat, bool) or isinstance(lon, bool):
            raise ValueError(f"Location {lid!r} has invalid coordinates.")
        if not isinstance(lat, (int, float)) or not -90 <= lat <= 90:
            raise ValueError(f"Location {lid!r} has invalid latitude.")
        if not isinstance(lon, (int, float)) or not -180 <= lon <= 180:
            raise ValueError(f"Location {lid!r} has invalid longitude.")
        if not isinstance(place, str) or not place.strip():
            raise ValueError(f"Location {lid!r} has an empty place name.")
        _validate_timestamp(ts, f"location {lid} timestamp")



def load_case(conn, case):
    """Insert one validated case atomically into an existing connection."""
    _validate_case(case)
    case_id = case["case_id"]

    conn.execute("SAVEPOINT tracex_load_case")

    try:
        conn.execute(
            """
            INSERT INTO cases (case_id, title, device, extracted_on)
            VALUES (?, ?, ?, ?)
            """,
            (case_id, case["title"], case["device"], case["extracted_on"]),
        )

        for cid, name, number, owner in case["contacts"]:
            conn.execute(
                """
                INSERT INTO contacts
                (contact_id, case_id, name, number, is_owner)
                VALUES (?, ?, ?, ?, ?)
                """,
                (f"{case_id}-{cid}", case_id, name, number, owner),
            )

        for mid, sender, receiver, app, ts, body, deleted in case["messages"]:
            conn.execute(
                """
                INSERT INTO messages
                (msg_id, case_id, sender_id, receiver_id, app, ts, text, deleted)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"{case_id}-{mid}",
                    case_id,
                    f"{case_id}-{sender}",
                    f"{case_id}-{receiver}",
                    app,
                    ts,
                    body,
                    deleted,
                ),
            )

        for kid, caller, receiver, ts, duration in case["calls"]:
            conn.execute(
                """
                INSERT INTO calls
                (call_id, case_id, caller_id, callee_id, ts, duration_s)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    f"{case_id}-{kid}",
                    case_id,
                    f"{case_id}-{caller}",
                    f"{case_id}-{receiver}",
                    ts,
                    duration,
                ),
            )

        for lid, ts, lat, lon, place in case["locations"]:
            conn.execute(
                """
                INSERT INTO locations
                (loc_id, case_id, ts, lat, lon, place)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (f"{case_id}-{lid}", case_id, ts, lat, lon, place),
            )

        conn.execute("RELEASE SAVEPOINT tracex_load_case")

    except Exception:
        conn.execute("ROLLBACK TO SAVEPOINT tracex_load_case")
        conn.execute("RELEASE SAVEPOINT tracex_load_case")
        raise


def seed_database(path=None, reset=False):
    """Seed the two demo cases without deleting an existing database by default.

    Set reset=True only when intentionally recreating the selected database.
    """
    if not isinstance(reset, bool):
        raise ValueError("reset must be True or False.")

    conn = init_db(path, reset=reset)

    try:
        expected_ids = {CASE_A["case_id"], CASE_B["case_id"]}
        existing_ids = {
            row[0]
            for row in conn.execute(
                "SELECT case_id FROM cases WHERE case_id IN (?,?)",
                tuple(expected_ids),
            ).fetchall()
        }

        if existing_ids == expected_ids:
            # Already seeded: do not duplicate records or overwrite changes.
            return conn

        if existing_ids:
            raise RuntimeError(
                "Only part of the demo data exists in this database. "
                "Inspect it before seeding again, or explicitly use reset=True "
                "on a disposable demo database."
            )

        conn.execute("SAVEPOINT tracex_seed_demo")

        try:
            load_case(conn, CASE_A)
            load_case(conn, CASE_B)
            conn.execute("RELEASE SAVEPOINT tracex_seed_demo")
            conn.commit()
        except Exception:
            conn.execute("ROLLBACK TO SAVEPOINT tracex_seed_demo")
            conn.execute("RELEASE SAVEPOINT tracex_seed_demo")
            raise

        return conn

    except Exception:
        conn.rollback()
        conn.close()
        raise
