"""
komorinlp.augment
=================
Retrait de l'article du shingazidja (augment E-/O-, et eze-/ele-/eshe-) soudé au nom.

>>> from komorinlp.augment import strip_augment
>>> strip_augment("Omwezi")
'mwezi'

Seules les formes de la table `data/zdj/augments.tsv` sont traitées :
- source « lexique » : 20 noms validés (aucun faux positif) ;
- source « corpus » : formes reconnues sur un corpus de 1 423 phrases (à valider).
Un mot absent de la table est renvoyé tel quel (en minuscules).
"""
from __future__ import annotations

from functools import lru_cache

from ._data import lines, normalize


@lru_cache(maxsize=None)
def _table() -> dict[str, tuple[str, int, str]]:
    """normalized form -> (bare reference form, prefix length, source)"""
    table = {}
    for line in lines("zdj", "augments.tsv")[1:]:          # skip the column header
        form, bare, source = line.split("\t")
        table.setdefault(normalize(form), (bare, len(form) - len(bare), source))
    return table


def strip_augment(word: str, source: str = "all") -> str:
    """Return the bare noun. source="lexique": only the 20 validated nouns;
    source="all" (default): also the forms recognised on the corpus."""
    word = word.strip().lower()
    entry = _table().get(normalize(word))
    if not entry or (source not in ("all", "tout") and entry[2] != source):
        return word
    bare, prefix, origin = entry
    return bare if origin == "lexique" else word[prefix:]


def has_augment(word: str, source: str = "all") -> bool:
    return strip_augment(word, source) != word.strip().lower()


# Nom français
retirer_article = strip_augment
