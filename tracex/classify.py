
"""Message classification for TRACE-X.

Supports keyword, baseline ML, and optional HingBERT backends.
Processes large message collections in batches.
"""

import os

from .labels import keyword_label
from .db import ROOT


_CACHE = {}
_PIPELINE_CACHE = {}


def load_baseline(model_path=None):
    """Load and cache the trained baseline model."""
    import joblib

    path = os.path.abspath(
        model_path or os.path.join(ROOT, "models", "baseline.joblib")
    )

    if path not in _CACHE:
        if not os.path.isfile(path):
            raise FileNotFoundError(
                f"Baseline model not found: {path}. "
                "Train it using ml/train_models.py first."
            )

        model = joblib.load(path)

        if not hasattr(model, "predict_proba") or not hasattr(model, "classes_"):
            raise TypeError("Loaded baseline model does not support predict_proba.")

        _CACHE[path] = model

    return _CACHE[path]


def _chunks(items, size):
    """Yield lists containing at most size items."""
    for start in range(0, len(items), size):
        yield items[start:start + size]


def predict(texts, backend="keyword", model_path=None, batch_size=512):
    """Return (label, confidence) predictions.

    Keyword predictions have confidence=None because keyword matches
    are rules, not calibrated statistical probabilities.
    """
    texts = list(texts)

    if not isinstance(batch_size, int) or batch_size < 1:
        raise ValueError("batch_size must be a positive integer.")

    if any(not isinstance(text, str) for text in texts):
        raise TypeError("Every message must be a string.")

    if not texts:
        return []

    if backend == "keyword":
        return [(keyword_label(text)[0], None) for text in texts]

    results = []

    if backend == "baseline":
        model = load_baseline(model_path)

        for batch in _chunks(texts, batch_size):
            probabilities = model.predict_proba(batch)

            for probability in probabilities:
                index = probability.argmax()
                results.append((
                    str(model.classes_[index]),
                    float(probability[index])
                ))

        return results

    if backend == "hingbert":
        try:
            from transformers import pipeline
        except ImportError as exc:
            raise ImportError(
                "HingBERT requires transformers. Install it with: "
                "pip install transformers torch"
            ) from exc

        path = os.path.abspath(
            model_path or os.path.join(ROOT, "models", "hingbert")
        )

        if path not in _PIPELINE_CACHE:
            if not os.path.exists(path):
                raise FileNotFoundError(
                    f"HingBERT model not found: {path}"
                )

            _PIPELINE_CACHE[path] = pipeline(
                "text-classification",
                model=path
            )

        clf = _PIPELINE_CACHE[path]

        for batch in _chunks(texts, batch_size):
            predictions = clf(
                batch,
                truncation=True,
                max_length=128,
                batch_size=batch_size
            )

            results.extend(
                (item["label"], float(item["score"]))
                for item in predictions
            )

        return results

    raise ValueError(
        f"Unknown classification backend: {backend!r}. "
        "Choose keyword, baseline, or hingbert."
    )


def label_case_messages(
    conn,
    case_id,
    backend="keyword",
    model_path=None,
    batch_size=512,
    commit=True
):
    """Classify messages belonging to one case.

    Reads and updates messages in batches.

    If this function starts the transaction, it may commit it.
    If the caller already has a transaction, that transaction remains
    under the caller's control.
    """
    if not isinstance(batch_size, int) or batch_size < 1:
        raise ValueError("batch_size must be a positive integer.")

    started_transaction = not conn.in_transaction
    savepoint = "tracex_label_case_messages"

    if started_transaction:
        conn.execute("BEGIN")
    else:
        conn.execute(f"SAVEPOINT {savepoint}")

    total = 0

    try:
        cursor = conn.execute(
            """
            SELECT msg_id, text
            FROM messages
            WHERE case_id = ?
            ORDER BY msg_id
            """,
            (case_id,)
        )

        while True:
            rows = cursor.fetchmany(batch_size)

            if not rows:
                break

            predictions = predict(
                [row["text"] for row in rows],
                backend=backend,
                model_path=model_path,
                batch_size=batch_size
            )

            updates = [
                (label, confidence, row["msg_id"])
                for row, (label, confidence) in zip(rows, predictions)
            ]

            conn.executemany(
                """
                UPDATE messages
                SET label = ?, label_conf = ?
                WHERE msg_id = ?
                """,
                updates
            )

            total += len(updates)

        if started_transaction:
            if commit:
                conn.commit()
        else:
            conn.execute(f"RELEASE SAVEPOINT {savepoint}")

        return total

    except Exception:
        if started_transaction:
            conn.rollback()
        else:
            conn.execute(f"ROLLBACK TO SAVEPOINT {savepoint}")
            conn.execute(f"RELEASE SAVEPOINT {savepoint}")

        raise
