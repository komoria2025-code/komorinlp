"""
komorinlp.tokenizer
===================

Tokeniseur de référence du shingazidja (version zdj-1.6), identique au
tokeniseur JavaScript de la plateforme d'annotation Komor-IA. Les deux lisent
le même fichier de données (komorinlp/data/zdj/tokenizer.json) et sont vérifiés
identiques sur les 1 423 phrases du corpus de développement.

API anglaise : tokenize(text, lang="zdj", mode="A") -> liste de tokens (dict),
words(text) -> liste de chaînes. Les noms français (tokeniser) restent disponibles.

Principe : le texte n'est jamais modifié. Chaque token porte ses positions
(start, end) dans le texte original : texte[start:end] == token["text"].

Règles communes (toutes langues)
  1. mot = lettres (ɓ, ɗ, ȃ, â… compris), tirets internes conservés ;
  2. élision : l'apostrophe reste collée au mot de gauche si une LETTRE suit
     (wah'ekomori -> wah' | ekomori) ; sinon c'est un guillemet (token à part) ;
  3. majuscule interne : hoMoroni -> ho | Moroni ;
  4. nombres et ponctuation : tokens à part.

Règles propres au shingazidja (lang="zdj")
  5. augment après élision : après tout mot élidé, un e/o initial est un
     augment et devient un token à part : wah'ekomori -> wah' | e | komori ;
     nɗ'omdji -> nɗ' | o | mdji. (Les fautes du type ya'usaidia ne commencent
     jamais par e/o et ne sont pas touchées.)
  6. augment sans élision : pour les formes connues (formes_augment) :
     Esirikali -> E | sirikali ; pour tout mot qui commence par « ou »
     (zdj-1.3) : oupepo -> o | upepo ; et (zdj-1.4, avec les données) pour
     TOUT mot qui commence par « o » (3 lettres et plus) : omwano -> o | mwano,
     sauf s'il est en majuscules (ONG) ;
  6b. exceptions (sans_augment) : jamais d'augment détaché, même après élision :
     mots vides (ohangu…), formes verbales d'ORELC en o-/e- (ona, onesa…),
     EXCEPTIONS_MANUELLES (onese, oh…) et NOMS_PROPRES (Ouani, Ouallah…) ;
  6c. (zdj-1.5) un mot à MAJUSCULE initiale qui n'est pas en début de phrase
     (milieu de phrase, ou après une élision) n'est coupé que s'il figure dans
     formes_augment : « na Oman » et « wah'Ouani » restent entiers. En début de
     phrase, la majuscule ne prouve rien : les règles s'appliquent, d'où la
     liste NOMS_PROPRES ;
  6d. (zdj-1.6) même règle générale pour « e » (3 lettres et plus) : emwanama ->
     e | mwanama ; eshitsanganyao (« ce qui unit ») -> e | shitsanganyao ;
     SAUF « eu- », jamais coupé : devant un nom en u- l'augment est o (ou-),
     et les « eu- » du corpus sont des fautes pour « ye u- » (eusonyo = ye usonyo) ;
     seules les formes connues (emprunts : euniversite) restent coupées ;
     e, o, eze, ele, eshe écrits SEULS sont marqués comme augments ;
     un retour à la ligne compte comme un début de phrase ;
  7. augment long : e + ze/le/she, si le reste est attesté seul (attestees) :
       mode "A" (annotation) : yah'ezehazi -> yah' | eze | hazi
       mode "B" (morphologie) : yah'ezehazi -> yah' | e | ze | hazi
     sinon l'augment reste e seul : lah'eshehitswa -> lah' | e | shehitswa ;
  8. « o' » (augment écrit détaché, o'ulanga) et un « e »/« o » détaché par une
     majuscule (eDiaspora) sont marqués comme augments.

Chaque token a : i, text, start, end, type ("word"|"number"|"punct"),
spaceAfter, et, pour les morceaux d'augment, morph ("augment" ou, en mode B,
"classe" pour ze/le/she).
"""

from __future__ import annotations

import json
import unicodedata
from functools import lru_cache
from pathlib import Path

VERSION = "zdj-1.6"
FICHIER_DONNEES = Path(__file__).resolve().parent / "data" / "zdj" / "tokenizer.json"
_APOSTROPHES = ("'", "’")
_PREFIXES_LONGS = ("she", "ze", "le")

#: Mots qui ne portent jamais d'augment détachable, en plus des mots vides et
#: des formes verbales d'ORELC (ajoutés par tools/exporter_tokeniseur.py).
#: À compléter au fil des relectures (verbes, interjections…).
EXCEPTIONS_MANUELLES = {
    "onese": "verbe « présenter » (impératif) : « Ni onese emakaratsi yahaho »",
    "onesa": "verbe « montrer » ; yah'onesa est une faute pour « ya uonesa »",
    "oh": "interjection",
    # zdj-1.6 : mots en e- qui ne portent pas d'augment (validés par S. Mohamed)
    "eɓa": "particule interrogative « est-ce que »",
    "ewa": "« oui »",
    "eya": "« celui qui »",
    "ezi": "mot outil : « wa ezi wa Komori »",
    "enɗa": "verbe « aller » (impératif : « Enɗa hula »)",
    "enɗe": "faute probable pour le verbe enɗa",
    "ehantsi": "verbe (impératif : « Ehantsi » = pose-le)",
    "eleze": "verbe « expliquer »",
    "endjeza": "verbe « augmenter »",
    "enɗesa": "verbe",
    "etso": "verbe : « etso ɗuɓa yeye » (y tombe)",
    "ehwêshi": "faute pour « ye uêshi » / « ye hwêshi » (habite)",
    "enshio": "faute pour « ngaiêshio » (« nge enshio »)",
    "eutria": "faute pour « ye utria » (« Tati wangu eutria ɗarizi »)",
}

#: Augments écrits seuls (« yah'e nvua », « Eze ndzia ») : marqués comme augments.
AUGMENTS_SEULS = ("e", "o", "eze", "ele", "eshe")

#: Noms propres en O-/E- (lieux, personnes) : jamais coupés. Sources : listes des
#: localités des Comores et de Mayotte (Wikipédia, citypopulation.de, INSEE), et
#: tests du site d'annotation. À enrichir, idéalement à partir des entités NER.
NOMS_PROPRES = [
    # Anjouan (Ndzuwani)
    "Ouani", "Ongodjou", "Ongoni", "Ongoujou", "Ouzini", "Ouzinii",
    # Grande Comore (Ngazidja)
    "Ouéllah-Tayfa", "Ouellah", "Ouhozi", "Ounkazi", "Ourovéni", "Ousivo", "Ouzioini",
    "Oichili", "Oichili-Dimani",
    # Mohéli (Mwali)
    "Ouallah", "Ouala",
    # Mayotte (Maore)
    "Ouangani", "Ongojou",
    # hors Comores
    "Oman", "Ottawa", "Océanie", "Ouganda", "Ouagadougou",
]


# --- classes de caractères (équivalents exacts des classes Unicode du JS) ---
def _lettre(c: str) -> bool:
    return unicodedata.category(c)[0] in ("L", "M")


def _chiffre(c: str) -> bool:
    return unicodedata.category(c)[0] == "N"


def normaliser_tok(s: str) -> str:
    """Identique à normalize() du JS : pour COMPARER, jamais pour afficher."""
    s = unicodedata.normalize("NFC", s).lower()
    for a in ("’", "‘", "ʼ", "`"):
        s = s.replace(a, "'")
    return s.replace("ɓ", "b").replace("ɗ", "d").replace("ȃ", "a").replace("â", "a")


@lru_cache(maxsize=None)
def donnees_zdj() -> dict:
    d = json.loads(FICHIER_DONNEES.read_text(encoding="utf-8"))
    return {"attestees": frozenset(d["attestees"]), "formes_augment": frozenset(d["formes_augment"]),
            "sans_augment": frozenset(d.get("sans_augment", ()))}


# --- briques ---------------------------------------------------------------
def _lire_mot(texte: str, pos: int) -> int:
    """Fin d'un mot : lettres, avec tirets internes suivis d'une lettre."""
    n = len(texte)
    i = pos
    while i < n and _lettre(texte[i]):
        i += 1
    while i + 1 < n and texte[i] == "-" and _lettre(texte[i + 1]):
        i += 1
        while i < n and _lettre(texte[i]):
            i += 1
    return i


def _lire_nombre(texte: str, pos: int) -> int:
    n = len(texte)
    i = pos
    while i < n and _chiffre(texte[i]):
        i += 1
    while i + 1 < n and texte[i] in ".," and _chiffre(texte[i + 1]):
        i += 1
        while i < n and _chiffre(texte[i]):
            i += 1
    return i


def _decouper_majuscules(t: str, start: int) -> list[dict]:
    out, debut = [], 0
    for i in range(1, len(t)):
        prec, cour = t[i - 1], t[i]
        if prec != prec.upper() and cour != cour.lower() and prec != "-":
            out.append({"text": t[debut:i], "start": start + debut, "end": start + i})
            debut = i
    out.append({"text": t[debut:], "start": start + debut, "end": start + len(t)})
    return out


def _morceau(p: dict, a: int, b: int, morph: str | None = None) -> dict:
    m = {"text": p["text"][a:b], "start": p["start"] + a, "end": p["start"] + b}
    if morph:
        m["morph"] = morph
    return m


def _segmenter_augment(p: dict, apres_elision: bool, donnees: dict | None, mode: str,
                       debut_phrase: bool = True) -> list[dict]:
    bas = normaliser_tok(p["text"])
    if bas.endswith("'"):                      # mot élidé (o', yah'…) : jamais coupé
        return [p]
    if donnees and bas in donnees["sans_augment"]:   # mots vides, verbes, noms propres…
        return [p]
    if bas in AUGMENTS_SEULS:                  # zdj-1.6 : augment écrit seul
        return [{**p, "morph": "augment"}]
    if bas.startswith("eu") and not (donnees and bas in donnees["formes_augment"]):
        return [p]                             # zdj-1.6 : pas d'augment e devant u- (sauf
                                               # emprunts connus : euniversite)
    majuscules = p["text"] == p["text"].upper() and p["text"] != p["text"].lower()
    initiale = p["text"][:1]
    capitale = initiale != initiale.lower()
    libre = not capitale or debut_phrase       # zdj-1.5 : majuscule hors début de phrase
    augment = (libre and apres_elision and bas[:1] in ("e", "o")) or \
        (libre and bas.startswith("ou") and len(bas) >= 4) or \
        bool(libre and donnees and bas[:1] in ("o", "e") and len(bas) >= 3 and not majuscules) or \
        bool(donnees and len(bas) > 1 and bas in donnees["formes_augment"])
    if not augment:
        return [p]
    if len(bas) == 1:
        return [{**p, "morph": "augment"}]
    pre = 1
    if bas[0] == "e" and donnees:
        for pref in _PREFIXES_LONGS:
            if bas.startswith(pref, 1):
                reste = bas[1 + len(pref):]
                if len(reste) >= 3 and reste in donnees["attestees"]:
                    pre = 1 + len(pref)
                break
    if pre == 1:
        return [_morceau(p, 0, 1, "augment"), _morceau(p, 1, len(p["text"]))]
    if mode == "B":
        return [_morceau(p, 0, 1, "augment"), _morceau(p, 1, pre, "classe"),
                _morceau(p, pre, len(p["text"]))]
    return [_morceau(p, 0, pre, "augment"), _morceau(p, pre, len(p["text"]))]


_FIN_PHRASE = set(".!?…")
_OUVRANTS = set("«\"'“‘([{—–-")


def _debut_de_phrase(brut: list[dict], texte: str = "", pos: int = 0) -> bool:
    """Vrai si rien ne précède, ou seulement une fin de phrase (. ! ? …) ou un
    retour à la ligne, éventuellement suivis de guillemets / parenthèses /
    tirets ouvrants."""
    cur = pos
    for t in reversed(brut):
        if "\n" in texte[t["end"]:cur]:
            return True
        if t["type"] == "punct" and t["text"] in _OUVRANTS:
            cur = t["start"]
            continue
        return t["type"] == "punct" and t["text"] in _FIN_PHRASE
    return True


# --- tokeniseur --------------------------------------------------------------
def tokeniser(texte: str, lang: str | None = None, mode: str = "A",
              donnees: dict | None = None) -> list[dict]:
    """Découpe `texte` en tokens (voir la documentation du module).

    lang=None : règles communes seulement (comportement zdj-1.1).
    lang="zdj" : + règles du shingazidja ; `donnees` par défaut = celles du paquet.
    """
    if not texte:
        return []
    zdj = lang == "zdj"
    if zdj and donnees is None:
        donnees = donnees_zdj()
    brut: list[dict] = []
    pos, n = 0, len(texte)
    while pos < n:
        c = texte[pos]
        if c.isspace():
            pos += 1
            continue
        if _lettre(c):
            fin = _lire_mot(texte, pos)
            if fin + 1 < n and texte[fin] in _APOSTROPHES and _lettre(texte[fin + 1]):
                fin += 1
            morceaux = _decouper_majuscules(texte[pos:fin], pos)
            if zdj:
                prec = brut[-1] if brut else None
                apres_elision = bool(prec and prec["type"] == "word" and prec["end"] == pos
                                     and prec["text"][-1] in _APOSTROPHES)
                tete = _segmenter_augment(morceaux[0], apres_elision, donnees, mode,
                                          _debut_de_phrase(brut, texte, pos))
                if len(morceaux) > 1 and len(tete) == 1 and normaliser_tok(tete[0]["text"]) in ("e", "o"):
                    tete = [{**tete[0], "morph": "augment"}]          # eDiaspora
                morceaux = tete + morceaux[1:]
                for m in morceaux:
                    if normaliser_tok(m["text"]) == "o'":
                        m["morph"] = "augment"                         # o'ulanga
            brut += [{**m, "type": "word"} for m in morceaux]
            pos = fin
            continue
        if _chiffre(c):
            fin = _lire_nombre(texte, pos)
            brut.append({"text": texte[pos:fin], "start": pos, "end": fin, "type": "number"})
            pos = fin
            continue
        brut.append({"text": c, "start": pos, "end": pos + 1, "type": "punct"})
        pos += 1

    res = []
    for i, t in enumerate(brut):
        espace = brut[i + 1]["start"] > t["end"] if i < len(brut) - 1 else t["end"] < n
        tok = {"i": i, "text": t["text"], "start": t["start"], "end": t["end"],
               "type": t["type"], "spaceAfter": espace}
        if "morph" in t:
            tok["morph"] = t["morph"]
        res.append(tok)
    return res


# --- API anglaise ------------------------------------------------------------
TOKENIZER_VERSION = VERSION


def tokenize(text: str, lang: str | None = "zdj", mode: str = "A") -> list[dict]:
    """Tokenize `text`. Each token is a dict with i, text, start, end, type
    ("word" | "number" | "punct"), spaceAfter and, for augment pieces, morph.
    text[start:end] == token["text"] always holds.

    lang="zdj" (default): shiNgazidja rules (elision, augment, proclitics on proper nouns);
    lang=None: language-independent rules only.
    mode="A" (annotation): long augments (eze, ele, eshe) stay one token;
    mode="B" (morphology): e | ze | ...

    >>> [t["text"] for t in tokenize("Azali nd'erais wah'eKomori.")]
    ['Azali', "nd'", 'e', 'rais', "wah'", 'e', 'Komori', '.']
    """
    return tokeniser(text, lang=lang, mode=mode)


def words(text: str, lang: str | None = "zdj", mode: str = "A") -> list[str]:
    """Same as tokenize(), but returns only the token strings."""
    return [t["text"] for t in tokeniser(text, lang=lang, mode=mode)]
