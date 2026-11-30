
import numpy as np

from sklearn.calibration import CalibratedClassifierCV
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import VotingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC


def _validate_ngram(ngram, name):
    if (
        not isinstance(ngram, tuple)
        or len(ngram) != 2
        or not all(isinstance(value, int) for value in ngram)
        or ngram[0] < 1
        or ngram[1] < ngram[0]
    ):
        raise ValueError(
            f"{name} must be a tuple of two positive integers "
            "with minimum <= maximum."
        )


def _validate_max_features(max_features):
    if max_features is not None:
        if not isinstance(max_features, int) or max_features < 1:
            raise ValueError("max_features must be a positive integer or None.")


def char_tfidf(
    ngram=(2, 5),
    max_features=150_000,
    min_df=2,
):
    """Character-level TF-IDF features."""

    _validate_ngram(ngram, "ngram")
    _validate_max_features(max_features)

    if not isinstance(min_df, (int, float)) or min_df < 1:
        raise ValueError("min_df must be at least 1.")

    return TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=ngram,
        lowercase=True,
        min_df=min_df,
        sublinear_tf=True,
        max_features=max_features,
        dtype=np.float32,
    )


def word_tfidf(
    ngram=(1, 2),
    max_features=50_000,
    min_df=2,
):
    """Word-level TF-IDF features."""

    _validate_ngram(ngram, "ngram")
    _validate_max_features(max_features)

    if not isinstance(min_df, (int, float)) or min_df < 1:
        raise ValueError("min_df must be at least 1.")

    return TfidfVectorizer(
        analyzer="word",
        ngram_range=ngram,
        lowercase=True,
        min_df=min_df,
        sublinear_tf=True,
        max_features=max_features,
        token_pattern=r"(?u)\b\w+\b",
        dtype=np.float32,
    )


def char_word_features():
    """Combine character and word TF-IDF features."""

    return FeatureUnion(
        [
            ("char", char_tfidf()),
            ("word", word_tfidf()),
        ],
        n_jobs=1,
    )


def make_candidates(seed=42):
    """
    Return the candidate classification models used by TRACE-X.

    Candidate names are preserved for compatibility with the
    existing training and evaluation scripts.
    """

    if not isinstance(seed, int):
        raise TypeError("seed must be an integer.")

    logistic_char = LogisticRegression(
        C=10,
        max_iter=300,
        class_weight="balanced",
        random_state=seed,
    )

    logistic_combined = LogisticRegression(
        C=10,
        max_iter=300,
        class_weight="balanced",
        random_state=seed,
    )

    calibrated_svc = CalibratedClassifierCV(
        estimator=LinearSVC(
            C=0.5,
            class_weight="balanced",
            random_state=seed,
        ),
        cv=3,
    )

    sgd = SGDClassifier(
        loss="modified_huber",
        alpha=2e-5,
        class_weight="balanced",
        max_iter=50,
        random_state=seed,
    )

    complement_nb = ComplementNB(alpha=0.3)

    ensemble = VotingClassifier(
        estimators=[
            (
                "lr",
                LogisticRegression(
                    C=10,
                    max_iter=300,
                    class_weight="balanced",
                    random_state=seed,
                ),
            ),
            (
                "svm",
                CalibratedClassifierCV(
                    estimator=LinearSVC(
                        C=0.5,
                        class_weight="balanced",
                        random_state=seed,
                    ),
                    cv=3,
                ),
            ),
            (
                "sgd",
                SGDClassifier(
                    loss="modified_huber",
                    alpha=2e-5,
                    class_weight="balanced",
                    max_iter=50,
                    random_state=seed,
                ),
            ),
        ],
        voting="soft",
        n_jobs=1,
    )

    return {
        "majority_class": Pipeline(
            [
                ("f", "passthrough"),
                ("clf", DummyClassifier(strategy="prior")),
            ]
        ),

        "tfidf_char + LogReg": Pipeline(
            [
                ("f", char_tfidf()),
                ("clf", logistic_char),
            ]
        ),

        "tfidf_char+word + LogReg": Pipeline(
            [
                ("f", char_word_features()),
                ("clf", logistic_combined),
            ]
        ),

        "tfidf_char+word + LinearSVC": Pipeline(
            [
                ("f", char_word_features()),
                ("clf", calibrated_svc),
            ]
        ),

        "tfidf_char+word + SGD": Pipeline(
            [
                ("f", char_word_features()),
                ("clf", sgd),
            ]
        ),

        "tfidf_word + ComplementNB": Pipeline(
            [
                ("f", word_tfidf()),
                ("clf", complement_nb),
            ]
        ),

        "ensemble (LogReg+SVC+SGD)": Pipeline(
            [
                ("f", char_word_features()),
                ("clf", ensemble),
            ]
        ),
    }


GRIDS = {
    "tfidf_char+word + LogReg": {
        "clf__C": [1, 10, 50],
    },

    "tfidf_char+word + LinearSVC": {
        "clf__estimator__C": [0.1, 0.5, 2.0],
    },
}
