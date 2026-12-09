"""Tests du tokeniseur zdj-1.6 (mêmes cas que l'atelier et que la plateforme d'annotation).
Lancer : pytest"""

import komorinlp as kn
from komorinlp.tokenizer import tokeniser

CAS_COMMUNS = [
    ("Azali nd'erais wah'ekomori.", "Azali · nd' · erais · wah' · ekomori · ."),
    ("Owana-zioni ngwasomao hoMoroni.", "Owana-zioni · ngwasomao · ho · Moroni · ."),
    ("Le 20 août, Azali ira à Moroni.", "Le · 20 · août · , · Azali · ira · à · Moroni · ."),
    ("L’enfant d’Azali", "L’ · enfant · d’ · Azali"),
    ("'Azali' ni rais.", "' · Azali · ' · ni · rais · ."),
]

CAS_ZDJ = [
    ("Azali nd'erais wah'ekomori.", "A", "Azali · nd' · e[a] · rais · wah' · e[a] · komori · ."),
    ("lah'emwana", "A", "lah' · e[a] · mwana"),
    ("Nɗ'omdji", "A", "Nɗ' · o[a] · mdji"),
    ("mw'emaɗarasa", "A", "mw' · e[a] · maɗarasa"),
    ("yah'ezehazi", "A", "yah' · eze[a] · hazi"),
    ("yah'ezehazi", "B", "yah' · e[a] · ze[c] · hazi"),
    ("wah'eledjua", "A", "wah' · ele[a] · djua"),
    ("Lah'eshehitswa", "A", "Lah' · e[a] · shehitswa"),
    ("Lah'eshefu", "A", "Lah' · e[a] · shefu"),
    ("Esirikali itriya ndziani", "A", "E[a] · sirikali · itriya · ndziani"),
    ("Ezehazi", "A", "Eze[a] · hazi"),
    ("Ezehazi", "B", "E[a] · ze[c] · hazi"),
    ("Omwezi nguo mfuu", "A", "O[a] · mwezi · nguo · mfuu"),
    ("ya'usaidia wah'ulozi", "A", "ya' · usaidia · wah' · ulozi"),
    ("Emadhwamana ngwawanao o'ulanga.", "A", "E[a] · madhwamana · ngwawanao · o'[a] · ulanga · ."),
    ("na eDiaspora hoMoroni", "A", "na · e[a] · Diaspora · ho · Moroni"),
    ("ɓariza lewo ?", "A", "ɓariza · lewo · ?"),
    ("Oupepo nguo mhali emasihu yanu.", "A", "O[a] · upepo · nguo · mhali · e[a] · masihu · yanu · ."),
    ("harimwa outsahalifu", "A", "harimwa · o[a] · utsahalifu"),
    ("Ngarisherehio ousiku wah'ouhuru.", "A", "Ngarisherehio · o[a] · usiku · wah' · o[a] · uhuru · ."),
    ("ou", "A", "ou"),
    ("Owatawalifu ngwatriao mapesa", "A", "O[a] · watawalifu · ngwatriao · mapesa"),
    ("Omwano na ompuo", "A", "O[a] · mwano · na · o[a] · mpuo"),
    ("shahula ohangu", "A", "shahula · ohangu"),
    ("Ni onese emakaratsi yahaho.", "A", "Ni · onese · e[a] · makaratsi · yahaho · ."),
    ("yah'onesa", "A", "yah' · onesa"),
    ("Oh, ɓaɗi !", "A", "Oh · , · ɓaɗi · !"),
    ("na ze ONG", "A", "na · ze · ONG"),
    ("Ouani na Oman", "A", "Ouani · na · Oman"),
    ("Ottawa", "A", "Ottawa"),
    ("Ngarenɗao wah'Ouani.", "A", "Ngarenɗao · wah' · Ouani · ."),
    ("Mi hwenɗa Ouallah na Oichili.", "A", "Mi · hwenɗa · Ouallah · na · Oichili · ."),
    ("Omwezi nguo mfuu. Owatawalifu ngwatriao.", "A", "O[a] · mwezi · nguo · mfuu · . · O[a] · watawalifu · ngwatriao · ."),
    ("« Omwezi » nguo mfuu", "A", "« · O[a] · mwezi · » · nguo · mfuu"),
    ("Emwanama haradjei omwezi unu.", "A", "E[a] · mwanama · haradjei · o[a] · mwezi · unu · ."),
    ("Eɓa mli mbahindru ?", "A", "Eɓa · mli · mbahindru · ?"),
    ("Kokoahangu eusuka haina trasi.", "A", "Kokoahangu · eusuka · haina · trasi · ."),
    ("Enɗa hula.", "A", "Enɗa · hula · ."),
    ("kaɓula yah'e nvua nkali", "A", "kaɓula · yah' · e[a] · nvua · nkali"),
    ("Eze ndzia zo mahuwu", "A", "Eze[a] · ndzia · zo · mahuwu"),
    ("Eshitsanganyao ze roho zahatru", "A", "E[a] · shitsanganyao · ze · roho · zahatru"),
    ("mnamɓie elera yah'eswala", "A", "mnamɓie · e[a] · lera · yah' · e[a] · swala"),
    ("Titre\nOwatawalifu ngwatriao", "A", "Titre · O[a] · watawalifu · ngwatriao"),
    ("ewa.", "A", "ewa · ."),
    ("Tati wangu eutria ɗarizi.", "A", "Tati · wangu · eutria · ɗarizi · ."),
    ("Euniversite ya komori", "A", "Euniversite · ya · komori"),
]


def _montrer(tokens):
    return " · ".join(t["text"] + {"augment": "[a]", "classe": "[c]"}.get(t.get("morph"), "")
                      for t in tokens)


def _positions_ok(texte, tokens):
    return all(texte[t["start"]:t["end"]] == t["text"] for t in tokens)


def test_version():
    assert kn.TOKENIZER_VERSION == "zdj-1.6"


def test_regles_communes():
    for texte, attendu in CAS_COMMUNS:
        toks = kn.tokenize(texte, lang=None)
        assert _montrer(toks) == attendu and _positions_ok(texte, toks), texte


def test_augments_zdj():
    for texte, mode, attendu in CAS_ZDJ:
        toks = kn.tokenize(texte, mode=mode)
        assert _montrer(toks) == attendu and _positions_ok(texte, toks), (texte, mode)


def test_words_et_nom_francais():
    assert kn.words("Omwezi nguo mfuu") == ["O", "mwezi", "nguo", "mfuu"]
    assert kn.tokeniser is kn.tokenize and tokeniser("Omwezi", lang="zdj") == kn.tokenize("Omwezi")


def test_espaces_entre_morceaux():
    toks = kn.tokenize("wah'eKomori ni")
    assert [t["spaceAfter"] for t in toks] == [False, False, True, False]
