"""Lecture des fichiers de données du paquet (comme NLTK : des fichiers texte)."""
from __future__ import annotations

import unicodedata
from importlib import resources

_APOSTROPHES = str.maketrans({"’": "'", "‘": "'", "ʼ": "'", "`": "'"})
_PLIAGE = str.maketrans({"ɓ": "b", "ɗ": "d", "ȃ": "a", "â": "a",
                         "Ɓ": "b", "Ɗ": "d", "Ȃ": "a", "Â": "a"})


def normalize(word: str) -> str:
    """Comparison form: NFC, lowercase, straight apostrophes, ɓ→b, ɗ→d, ȃ/â→a.
    « Ɓila », « bila » and « ɓila » all give « bila ». Never used for display."""
    return unicodedata.normalize("NFC", word.strip()).translate(_APOSTROPHES) \
        .translate(_PLIAGE).lower()


def lines(*path: str) -> list[str]:
    """Non-empty, non-comment lines of a data file."""
    text = resources.files("komorinlp").joinpath("data", *path).read_text(encoding="utf-8")
    return [l.strip() for l in text.splitlines() if l.strip() and not l.startswith("#")]
