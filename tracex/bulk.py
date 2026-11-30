
"""Large synthetic forensic dataset generator for TRACE-X.

Creates multiple synthetic cases with planted communication patterns,
shared numbers, decoys, and spoofed locations.

All generated records are synthetic. Detection results are investigative
leads, not proof of wrongdoing.
"""

import json
import os
import random

from datetime import datetime, timedelta

from .db import ROOT, init_db
from .labels import LABELS
from .datagen import render, frame_pool


FIRST = [
    "Aman", "Bhavna", "Chirag", "Deepak", "Esha", "Farhan",
    "Gauri", "Harsh", "Isha", "Jatin", "Kavya", "Lokesh",
    "Meera", "Nikhil", "Omkar", "Pooja", "Qasim", "Riya",
    "Sameer", "Tanvi", "Utkarsh", "Vandana", "Waseem", "Yash"
]

LAST = [
    "Sharma", "Verma", "Khan", "Singh", "Gupta",
    "Yadav", "Mishra", "Ansari", "Pandey", "Rao"
]

PLACES = {
    "Home": (26.8467, 80.9462),
    "Work": (26.8607, 80.9120),
    "Market": (26.8700, 80.9300),
    "Sector 12": (26.8830, 81.0200),
    "Station": (26.8320, 80.9230)
}

APPS = ["WhatsApp", "WhatsApp", "WhatsApp", "SMS", "Telegram"]

FMT = "%Y-%m-%d %H:%M:%S"

BURNER_POOL = [
    f"+91-7000{i}-0000{i}"
    for i in range(1, 7)
]


def _stamp(rng, start, day, h0=8, h1=23):
    """Generate a reproducible synthetic timestamp."""
    return start + timedelta(
        days=day,
        hours=rng.randint(h0, h1),
        minutes=rng.randint(0, 59),
        seconds=rng.randint(0, 59)
    )


def _label_for(rng, kind):
    """Generate a synthetic message label for a contact type."""
    if kind == "associate":
        return rng.choices(
            LABELS,
            weights=[3, 3, 2, 2, 3]
        )[0]

    if kind == "burner":
        return rng.choices(
            LABELS,
            weights=[2, 2, 2, 4, 1]
        )[0]

    return "normal"


def generate_case(
    rng,
    idx,
    days=30,
    n_regular=22,
    held_out=True,
    frames=None
):
    """Generate one synthetic case and its planted ground truth.

    held_out is retained for backwards compatibility.
    Pass frames explicitly to control which template pool is used.
    """
    if not isinstance(idx, int) or isinstance(idx, bool) or idx < 1:
        raise ValueError("idx must be a positive integer.")

    if not isinstance(days, int) or isinstance(days, bool) or days < 5:
        raise ValueError("days must be an integer of at least 5.")

    if (
        not isinstance(n_regular, int)
        or isinstance(n_regular, bool)
        or n_regular < 0
    ):
        raise ValueError("n_regular must be a non-negative integer.")

    cid = f"B{idx:03d}"
    start = datetime(2026, 7, 1)

    criminal = rng.random() < 0.6

    contacts = []
    messages = []
    calls = []
    locs = []
    truth_labels = []

    owner = f"{cid}-C1"

    contacts.append((
        owner,
        cid,
        "Device Owner",
        f"+91-9{idx:03d}0-00001",
        1
    ))

    contact_counter = 1
    kinds = []

    def add_contact(name, number, kind):
        nonlocal contact_counter

        contact_counter += 1
        contact_id = f"{cid}-C{contact_counter}"

        contacts.append((
            contact_id,
            cid,
            name,
            number,
            0
        ))

        kinds.append((contact_id, kind))

        return contact_id

    # Regular contacts and associates.
    for i in range(n_regular):
        kind = (
            "associate"
            if criminal and i < 5
            else "regular"
        )

        name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"

        number = (
            f"+91-8{idx:03d}{i:02d}-"
            f"{rng.randint(10000, 99999)}"
        )

        add_contact(name, number, kind)

    burners = []
    decoys = []
    burner_numbers = []

    # Shared burner pool intentionally creates cross-case matches.
    if criminal:
        number_count = rng.randint(1, 2)

        selected_numbers = rng.sample(
            BURNER_POOL,
            k=number_count
        )

        for number in selected_numbers:
            contact_id = add_contact(
                "Unknown Number",
                number,
                "burner"
            )

            burners.append(contact_id)
            burner_numbers.append(number)

    # Decoy contacts create negative examples.
    for i in range(rng.randint(1, 3)):
        name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"

        number = (
            f"+91-6{idx:03d}{i}-"
            f"{rng.randint(10000, 99999)}"
        )

        decoy_id = add_contact(name, number, "decoy")
        decoys.append(decoy_id)

    message_counter = 0
    call_counter = 0

    def add_events(contact, kind, count, day0, span):
        nonlocal message_counter, call_counter

        for _ in range(count):
            day = day0 + (
                rng.randrange(span)
                if span > 1
                else 0
            )

            night = (
                kind == "burner"
                and rng.random() < 0.35
            )

            hours = (22, 23) if night else (8, 23)

            timestamp = _stamp(
                rng,
                start,
                day,
                *hours
            )

            if rng.random() < 0.5:
                sender, receiver = owner, contact
            else:
                sender, receiver = contact, owner

            if rng.random() < 0.7:
                message_counter += 1

                label = _label_for(rng, kind)

                text = render(
                    label,
                    rng,
                    frames=frames
                )

                message_id = (
                    f"{cid}-M{message_counter:05d}"
                )

                messages.append((
                    message_id,
                    cid,
                    sender,
                    receiver,
                    rng.choice(APPS),
                    timestamp.strftime(FMT),
                    text,
                    0
                ))

                truth_labels.append((
                    message_id,
                    label
                ))

            else:
                call_counter += 1

                call_id = f"{cid}-K{call_counter:05d}"

                calls.append((
                    call_id,
                    cid,
                    sender,
                    receiver,
                    timestamp.strftime(FMT),
                    rng.randint(8, 600)
                ))

    # Generate communication activity.
    for contact_id, kind in kinds:
        if kind == "regular":
            add_events(
                contact_id,
                kind,
                rng.randint(30, 260),
                0,
                days
            )

        elif kind == "associate":
            add_events(
                contact_id,
                kind,
                rng.randint(60, 180),
                0,
                days
            )

        elif kind == "burner":
            add_events(
                contact_id,
                kind,
                rng.randint(14, 40),
                rng.randrange(days - 4),
                rng.randint(2, 3)
            )

        elif kind == "decoy":
            add_events(
                contact_id,
                kind,
                rng.randint(14, 30),
                rng.randrange(days - 4),
                rng.randint(2, 3)
            )

    # Generate location records.
    location_counter = 0

    for day in range(days):
        daily_schedule = (
            (7, "Home"),
            (9, "Work"),
            (13, "Work"),
            (17, rng.choice(["Market", "Station", "Work"])),
            (20, "Home"),
            (22, "Home")
        )

        for hour, place in daily_schedule:
            if (
                criminal
                and hour == 20
                and rng.random() < 0.1
            ):
                place = "Sector 12"

            lat, lon = PLACES[place]

            location_counter += 1

            timestamp = start + timedelta(
                days=day,
                hours=hour,
                minutes=rng.randint(0, 20)
            )

            locs.append((
                f"{cid}-L{location_counter:04d}",
                cid,
                timestamp.strftime(FMT),
                lat + rng.uniform(-0.0004, 0.0004),
                lon + rng.uniform(-0.0004, 0.0004),
                place
            ))

    # Plant occasional impossible location jumps.
    spoof = 0

    if rng.random() < 0.1:
        spoof = 1

        day = rng.randrange(1, days - 1)

        timestamp = start + timedelta(
            days=day,
            hours=22,
            minutes=30
        )

        location_counter += 1

        locs.append((
            f"{cid}-L{location_counter:04d}",
            cid,
            timestamp.strftime(FMT),
            28.6139,
            77.2090,
            "Delhi"
        ))

    case_row = (
        cid,
        f"Synthetic bulk case {cid}",
        "Synthetic device",
        "2026-07-31"
    )

    truth = {
        "case_id": cid,
        "criminal": criminal,
        "burners": burners,
        "decoys": decoys,
        "burner_numbers": burner_numbers,
        "spoof_jumps": spoof
    }

    return (
        case_row,
        contacts,
        messages,
        calls,
        locs,
        truth_labels,
        truth
    )


def bulk_generate(
    n_cases=20,
    seed=7,
    path=None,
    truth_path=None,
    held_out=True,
    days=30,
    n_regular=22,
    overwrite=False
):
    """Generate a multi-case synthetic database.

    By default, uses TEST-split templates for held-out evaluation.

    Existing database and truth files are protected unless
    overwrite=True is explicitly supplied.

    Returns:
        (sqlite_connection, list_of_case_truth_records)
    """
    if (
        not isinstance(n_cases, int)
        or isinstance(n_cases, bool)
        or n_cases < 1
    ):
        raise ValueError("n_cases must be a positive integer.")

    if (
        not isinstance(seed, int)
        or isinstance(seed, bool)
    ):
        raise ValueError("seed must be an integer.")

    if not isinstance(overwrite, bool):
        raise TypeError("overwrite must be True or False.")

    if not isinstance(held_out, bool):
        raise TypeError("held_out must be True or False.")

    if not isinstance(days, int) or isinstance(days, bool) or days < 5:
        raise ValueError("days must be an integer of at least 5.")

    if (
        not isinstance(n_regular, int)
        or isinstance(n_regular, bool)
        or n_regular < 0
    ):
        raise ValueError("n_regular must be a non-negative integer.")

    data_dir = os.path.join(ROOT, "data")

    db_path = (
        os.path.abspath(path)
        if path is not None
        else os.path.join(data_dir, "bulk.db")
    )

    output_truth_path = (
        os.path.abspath(truth_path)
        if truth_path is not None
        else os.path.join(data_dir, "bulk_truth.json")
    )

    # An in-memory SQLite database does not create a filesystem path.
    memory_db = db_path == ":memory:"

    if not memory_db:
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        if os.path.exists(db_path) and not overwrite:
            raise FileExistsError(
                f"Database already exists: {db_path}. "
                "Choose another path or explicitly use overwrite=True."
            )

    os.makedirs(
        os.path.dirname(output_truth_path) or ".",
        exist_ok=True
    )

    if os.path.exists(output_truth_path) and not overwrite:
        raise FileExistsError(
            f"Truth file already exists: {output_truth_path}. "
            "Choose another path or explicitly use overwrite=True."
        )

    # Select the template pool once; avoid mutable global state.
    selected_frames = (
        frame_pool("test")
        if held_out
        else None
    )

    rng = random.Random(seed)

    # Reset is now performed only after explicit overwrite approval.
    conn = init_db(
        db_path,
        reset=overwrite
    )

    all_truth = []

    try:
        conn.execute("BEGIN")

        for idx in range(1, n_cases + 1):
            (
                case_row,
                contacts,
                messages,
                calls,
                locs,
                truth_labels,
                truth
            ) = generate_case(
                rng,
                idx,
                days=days,
                n_regular=n_regular,
                held_out=held_out,
                frames=selected_frames
            )

            conn.execute(
                "INSERT INTO cases VALUES(?,?,?,?)",
                case_row
            )

            conn.executemany(
                "INSERT INTO contacts VALUES(?,?,?,?,?)",
                contacts
            )

            conn.executemany(
                """
                INSERT INTO messages(
                    msg_id, case_id, sender_id, receiver_id,
                    app, ts, text, deleted
                )
                VALUES(?,?,?,?,?,?,?,?)
                """,
                messages
            )

            conn.executemany(
                "INSERT INTO calls VALUES(?,?,?,?,?,?)",
                calls
            )

            conn.executemany(
                "INSERT INTO locations VALUES(?,?,?,?,?,?)",
                locs
            )

            conn.executemany(
                "INSERT INTO message_truth VALUES(?,?)",
                truth_labels
            )

            all_truth.append(truth)

        conn.commit()

        # Write truth to a temporary file before replacing the target.
        temporary_truth_path = output_truth_path + ".tmp"

        with open(
            temporary_truth_path,
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                all_truth,
                file,
                indent=1,
                ensure_ascii=False
            )

        os.replace(
            temporary_truth_path,
            output_truth_path
        )

        return conn, all_truth

    except Exception:
        conn.rollback()
        conn.close()
        raise
