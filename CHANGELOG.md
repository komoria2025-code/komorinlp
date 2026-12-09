# Changelog

## 0.1.0 (non publiée)

Première version, générée depuis l'atelier interne `motsvides` 0.5.1 (`tools/exporter_komorinlp.py`).

- `komorinlp.tokenize()` / `words()` : tokeniseur du shingazidja **zdj-1.6** (élision, augment,
  proclitiques devant les noms propres), identique à celui de la plateforme d'annotation Komor-IA
  (vérifié sur 1 645 phrases, modes A et B).
- `komorinlp.stopwords` : 718 mots vides shingazidja (liste provisoire, en cours de validation par
  une linguiste) et 194 mots vides français.
- `komorinlp.augment` : retrait de l'article (augment) pour 398 formes : 52 formes des 20 noms
  validés (source « lexique ») et 346 formes reconnues sur le corpus (source « corpus », à valider).
- `komorinlp.preprocess()` : chaîne complète, utilisable comme tokenizer de scikit-learn.
- Données sous CC BY-NC 4.0, code sous MIT.
