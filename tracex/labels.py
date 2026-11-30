
"""Keyword-based message classification for TRACE-X.

These rules generate preliminary investigative leads.
They do not establish criminal intent.
"""

import re

from .lexicon import LABELS


KEYWORDS = {
    "narcotics": [
        "maal", "packet", "supply", "consignment", "stuff",
        "delivery point", "gram", "kilo", "quality"
    ],
    "financial": [
        "hawala", "advance", "settlement", "hisaab", "transfer",
        "cash", "paisa", "payment", "account"
    ],
    "threat": [
        "risk hai", "pulis", "police", "raid",
        "dekh lena", "dhamki", "hoshiyari"
    ],
    "evasion": [
        "number band", "delete kar", "contact nahi",
        "naya number", "sim change", "chat clear", "signal pe"
    ],
}


# Compile patterns once instead of compiling them for every message.
_PATTERNS = {
    label: [
        (term, re.compile(r"\b" + re.escape(term) + r"\b", re.IGNORECASE))
        for term in terms
    ]
    for label, terms in KEYWORDS.items()
}


def keyword_label(text):
    """Return (predicted_label, matched_keywords).

    Ties are resolved deterministically using KEYWORDS insertion order.
    """
    if not isinstance(text, str):
        raise TypeError("Message text must be a string.")

    hits = {}

    for label, patterns in _PATTERNS.items():
        found = [
            term for term, pattern in patterns
            if pattern.search(text)
        ]

        if found:
            hits[label] = found

    if not hits:
        return "normal", []

    # max() preserves the first encountered label in case of a tie.
    best_label = max(hits, key=lambda label: len(hits[label]))

    return best_label, hits[best_label]


# Backwards-compatible exports used by existing project files.
from .datagen import render, build_dataset, assign_splits
