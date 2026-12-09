"""
komorinlp.stopwords
===================
Mots vides (stop words) du shingazidja (zdj) et du français.

>>> from komorinlp import stopwords
>>> stopwords.remove_stopwords("Ngapvo emezi miraru", lang="zdj")
['emezi', 'miraru']

La liste shingazidja est PROVISOIRE : elle est en cours de validation par une linguiste
du projet. Les comparaisons se font sur des formes normalisées (ɓila = bila = Ɓila).
"""
from __future__ import annotations

import re
from functools import lru_cache
from typing import Iterable

from ._data import lines, normalize

LANGUAGES = {
    "zdj": "zdj", "shingazidja": "zdj", "comorian": "zdj", "comorien": "zdj", "shikomori": "zdj",
    "fr": "fr", "fra": "fr", "french": "fr", "francais": "fr", "français": "fr",
}


def _code(lang: str) -> str:
    try:
        return LANGUAGES[lang.lower()]
    except KeyError:
        raise ValueError(f"Unsupported language: {lang!r}. Accepted: {sorted(LANGUAGES)}") from None


@lru_cache(maxsize=None)
def _list(code: str) -> tuple[frozenset, frozenset]:
    forms = frozenset(lines(code, "stopwords.txt"))
    return forms, frozenset(normalize(f) for f in forms)


def stopwords(lang: str = "zdj") -> frozenset:
    """Set of stop words of a language, as written in the list."""
    return _list(_code(lang))[0]


def is_stopword(word: str, lang: str = "zdj") -> bool:
    """True if `word` is a stop word, whatever its spelling (ɓila = bila = Ɓila)."""
    return normalize(word) in _list(_code(lang))[1]


# Un mot = lettres avec tirets internes, suivi éventuellement d'une apostrophe d'élision :
# « yah'esirikali » -> « yah' » + « esirikali » (l'augment reste collé, voir augment.py).
_RE_WORD = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*['’]?")


def simple_words(text: str) -> list[str]:
    """Light split used for stop-word removal: punctuation and digits dropped, the elision
    apostrophe stays on the left word, the augment is NOT split (use komorinlp.tokenize()
    for the full zdj-1.6 tokenizer)."""
    return _RE_WORD.findall(text)


def remove_stopwords(text_or_words: str | Iterable[str], lang: str = "zdj",
                     keep: Iterable[str] = (), add: Iterable[str] = ()) -> list[str]:
    """Remove stop words from a text (str) or a list of words. Kept words are lowercased.
    keep: words never removed; add: extra words to remove."""
    words = simple_words(text_or_words) if isinstance(text_or_words, str) else list(text_or_words)
    sw = (_list(_code(lang))[1] | {normalize(a) for a in add}) - {normalize(k) for k in keep}
    return [w.lower() for w in words if normalize(w) not in sw]


# Noms français
mots_vides = stopwords
est_mot_vide = is_stopword
retirer_mots_vides = remove_stopwords
