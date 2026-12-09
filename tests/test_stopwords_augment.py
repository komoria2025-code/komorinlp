"""Tests des mots vides et du retrait de l'article. Lancer : pytest"""

import pytest

import komorinlp as kn


def test_listes_chargees():
    assert len(kn.get_stopwords("zdj")) == 718
    assert len(kn.get_stopwords("fr")) == 194


def test_filtrage_zdj():
    assert kn.remove_stopwords("Ngapvo emezi miraru") == ["emezi", "miraru"]
    assert kn.remove_stopwords("Mdzadze wahangu ngupiho eshahula sha mtsana.") == \
        ["mdzadze", "ngupiho", "eshahula", "mtsana"]


def test_filtrage_francais():
    assert kn.remove_stopwords("L'enfant a plusieurs mois maintenant", lang="fr") == ["enfant", "mois"]


def test_graphies_tolerees():
    assert kn.is_stopword("ɓila") and kn.is_stopword("bila") and kn.is_stopword("Ɓila")
    assert kn.is_stopword("wah’")                      # apostrophe typographique


def test_adverbes_de_temps():
    assert kn.is_stopword("leo") and kn.is_stopword("djana")


def test_elision():
    assert kn.remove_stopwords("yah'esirikali") == ["esirikali"]


def test_keep_et_add():
    assert kn.remove_stopwords("na mwana", keep=["na"]) == ["na", "mwana"]
    assert kn.remove_stopwords("na mwana", add=["mwana"]) == []


def test_article():
    assert kn.strip_augment("Omwezi") == "mwezi"
    assert kn.strip_augment("Enyumba") == "nyumɓa"           # graphie de référence
    assert kn.strip_augment("Emadarasa") == "madarasa"       # graphie respectée
    assert kn.strip_augment("esirikali") == "sirikali"
    assert kn.strip_augment("esirikali", source="lexique") == "esirikali"
    assert kn.strip_augment("ledji") == "ledji"              # faux positif évité
    assert kn.has_augment("Omwezi") and not kn.has_augment("ledji")


def test_preprocess():
    assert kn.preprocess("Ngapvo emezi miraru") == ["mezi", "miraru"]
    assert kn.preprocess("Ngapvo emezi miraru", strip_augments=False) == ["emezi", "miraru"]
    assert kn.pretraiter is kn.preprocess


def test_langue_inconnue():
    with pytest.raises(ValueError):
        kn.get_stopwords("km")                         # khmer : pas le comorien


def test_aucune_donnee_orelc():
    # garde-fou : ces formes ne viennent que des données ORELC (non redistribuables)
    for f in ("kahudjadjoka", "eɓa", "nga", "sisi", "wanyi"):
        assert not kn.is_stopword(f), f
