"""
komorinlp — outils de TAL pour le comorien (shikomori), par Komor-IA.

Première variété couverte : le shingazidja (Grande Comore, ISO 639-3 : zdj).

>>> import komorinlp as kn
>>> kn.words("Azali nd'erais wah'eKomori.")            # tokeniseur zdj-1.6
['Azali', "nd'", 'e', 'rais', "wah'", 'e', 'Komori', '.']
>>> kn.remove_stopwords("Ngapvo emezi miraru")        # mots vides
['emezi', 'miraru']
>>> kn.preprocess("Ngapvo emezi miraru")               # + retrait de l'article
['mezi', 'miraru']

Modules : komorinlp.tokenizer, komorinlp.stopwords, komorinlp.augment.
kn.tokenize(texte) renvoie les tokens complets (positions, type, augment).
Les données sont des fichiers texte dans komorinlp/data/ (licence CC BY-NC 4.0).
"""
from __future__ import annotations

from typing import Iterable

from . import augment, stopwords, tokenizer
from ._data import normalize
from .augment import has_augment, strip_augment
from .stopwords import is_stopword, remove_stopwords
from .tokenizer import TOKENIZER_VERSION, tokenize, words

__version__ = "0.1.0"
__all__ = [
    "tokenizer", "stopwords", "augment",
    "tokenize", "words", "TOKENIZER_VERSION",
    "get_stopwords", "is_stopword", "remove_stopwords",
    "strip_augment", "has_augment", "preprocess", "normalize",
    # noms français
    "pretraiter", "tokeniser", "mots_vides", "est_mot_vide", "retirer_mots_vides", "retirer_article",
]

get_stopwords = stopwords.stopwords


def preprocess(text: str, lang: str = "zdj", strip_augments: bool = True, source: str = "all",
               keep: Iterable[str] = (), add: Iterable[str] = ()) -> list[str]:
    """Split -> remove stop words -> (zdj) strip the augment. Usable directly as a
    scikit-learn tokenizer:
        TfidfVectorizer(tokenizer=komorinlp.preprocess, lowercase=False, token_pattern=None)
    """
    kept = remove_stopwords(text, lang, keep, add)
    if strip_augments and stopwords._code(lang) == "zdj":
        return [strip_augment(w, source) for w in kept]
    return kept


# Noms français
pretraiter = preprocess
tokeniser = tokenize
mots_vides = stopwords.mots_vides
est_mot_vide = is_stopword
retirer_mots_vides = remove_stopwords
retirer_article = strip_augment
