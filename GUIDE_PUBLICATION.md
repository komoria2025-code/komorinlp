# Guide de publication de `komorinlp`, de A à Z (Windows)

Ce guide s'adresse à la personne qui **publie** la bibliothèque. Le mode d'emploi pour ceux qui
l'**utilisent** est dans `README.md`.

À la fin, n'importe qui pourra taper `pip install komorinlp`, puis `import komorinlp as kn`.

Toutes les commandes se tapent dans **PowerShell** (touche Windows, « PowerShell », Entrée),
depuis le dossier `komorinlp`.

**Principe de sécurité : aucun jeton, aucun mot de passe.** La publication se fait par
*Trusted Publishing* : c'est GitHub qui publie sur PyPI, avec une autorisation que tu
déclares une fois sur pypi.org. Il n'y a donc aucun jeton à créer, copier ou cacher.

---

## Ce que contient ce dossier

```
komorinlp/
├── src/komorinlp/
│   ├── __init__.py        # API : tokenize, words, remove_stopwords, strip_augment, preprocess…
│   ├── tokenizer.py       # tokeniseur zdj-1.6 (identique à la plateforme d'annotation)
│   ├── stopwords.py       # mots vides shingazidja et français
│   ├── augment.py         # retrait de l'article
│   ├── _data.py           # lecture des données, normalisation
│   └── data/              # ⇦ données (CC BY-NC 4.0), GÉNÉRÉES depuis l'atelier
│       ├── zdj/stopwords.txt   (718)   zdj/augments.tsv (398)   zdj/tokenizer.json
│       └── fr/stopwords.txt    (194)
├── tests/                 # tests (pytest)
├── .github/workflows/
│   ├── tests.yml          # tests automatiques à chaque envoi
│   ├── publier-test.yml   # répétition sur TestPyPI (lancée à la main)
│   └── publier.yml        # publication sur PyPI à chaque « release »
├── pyproject.toml         # carte d'identité du paquet
├── README.md  CHANGELOG.md  CITATION.cff
└── LICENSE (code, MIT)  LICENSE-DATA.md (données, CC BY-NC 4.0)
```

**Règle d'or : on ne modifie jamais les fichiers de `data/` à la main.** On travaille dans
l'atelier `motsvides`, puis on régénère les données (étape 8). Le script d'export vérifie
qu'aucune donnée ORELC ne sort, et s'arrête sinon. Le dossier `motsvides` (atelier) ne va
**jamais** sur GitHub ni sur PyPI.

---

## Étape 0 — Vérifier les décisions (déjà prises le 2026-12-09)

- Nom : `komorinlp` (libre sur PyPI le 2026-12-09 ; revérifier sur https://pypi.org/project/komorinlp/ :
  la page doit répondre « Not Found »).
- Compte : l'organisation GitHub de Komor-IA. **À compléter** : remplacer `Komor-IA` par le nom
  exact du compte dans `pyproject.toml` (section `[project.urls]`) et `CITATION.cff`.
- Licences : code MIT, données CC BY-NC 4.0.
- Auteurs : `Komor-IA` et `Soilahoudine Mohamed` dans `pyproject.toml` et `CITATION.cff` (à ajuster).

## Étape 1 — Préparer son ordinateur (une seule fois)

1. Python 3.9 ou plus : `python --version`.
2. Git : `git --version` (sinon : https://git-scm.com/download/win).
3. Créer un environnement de travail dans le dossier `komorinlp` :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[test]" build twine
```

Si PowerShell refuse d'activer l'environnement :
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, puis recommencer.

## Étape 2 — Tester

```powershell
pytest -q
python -c "import komorinlp as kn; print(kn.words(\"Azali nd'erais wah'eKomori.\"))"
```

Tous les tests doivent passer.

## Étape 3 — Construire le paquet et le contrôler

```powershell
Remove-Item -Recurse -Force dist -ErrorAction SilentlyContinue
python -m build
twine check dist/*
```

Deux fichiers apparaissent dans `dist/` : `komorinlp-0.1.0.tar.gz` et
`komorinlp-0.1.0-py3-none-any.whl`. `twine check` doit afficher `PASSED` deux fois.

Contrôle de contenu (rien d'ORELC, pas l'atelier) :

```powershell
python -m zipfile -l dist\komorinlp-0.1.0-py3-none-any.whl
```

Tu dois voir seulement `komorinlp/…` (code et `data/`), et la licence. Ni `orelc`, ni `motsvides`.

## Étape 4 — Mettre le code sur GitHub

1. Sur GitHub, dans l'organisation Komor-IA : **New repository** → nom `komorinlp`,
   **Public**, sans README (on a déjà le nôtre).
2. Dans PowerShell :

```powershell
git init
git add .
git status          # vérifier : pas de .venv, pas de dist, pas de motsvides
git commit -m "komorinlp 0.1.0"
git branch -M main
git remote add origin https://github.com/Komor-IA/komorinlp.git
git push -u origin main
```

3. Onglet **Actions** du dépôt : le workflow `tests` doit passer au vert.

## Étape 5 — Répétition générale sur TestPyPI

TestPyPI est une copie d'entraînement de PyPI : on peut s'y tromper sans conséquence.

1. Créer un compte sur https://test.pypi.org (avec la double authentification).
2. Sur GitHub, dépôt `komorinlp` → **Settings → Environments → New environment** : `testpypi`.
3. Sur test.pypi.org → **Your account → Publishing → Add a new pending publisher** :
   - PyPI Project Name : `komorinlp`
   - Owner : `Komor-IA` (le compte GitHub)
   - Repository name : `komorinlp`
   - Workflow name : `publier-test.yml`
   - Environment name : `testpypi`
4. Sur GitHub → **Actions → publier-test → Run workflow**.
5. Vérifier dans un dossier vide :

```powershell
python -m venv essai; .\essai\Scripts\Activate.ps1
pip install -i https://test.pypi.org/simple/ komorinlp
python -c "import komorinlp as kn; print(kn.__version__, kn.preprocess('Ngapvo emezi miraru'))"
```

Résultat attendu : `0.1.0 ['mezi', 'miraru']`.

## Étape 6 — Publier sur le vrai PyPI

1. Créer un compte sur https://pypi.org (double authentification obligatoire). Idéalement, un
   compte au nom de Komor-IA, ou ton compte personnel ajouté ensuite comme propriétaire.
2. Sur GitHub → **Settings → Environments → New environment** : `pypi`.
   Option conseillée : dans cet environnement, cocher **Required reviewers** et t'ajouter :
   chaque publication attendra ton clic.
3. Sur pypi.org → **Your account → Publishing → Add a new pending publisher**, comme à l'étape 5
   mais avec : Workflow name `publier.yml`, Environment name `pypi`.
4. Sur GitHub → **Releases → Draft a new release** → tag `v0.1.0`, titre `komorinlp 0.1.0`,
   description : copier la section 0.1.0 de `CHANGELOG.md` → **Publish release**.
5. Le workflow `publier` se lance (onglet Actions) : il refait les tests, construit et publie.

## Étape 7 — Vérifier

- La page https://pypi.org/project/komorinlp/ existe, avec le README.
- Dans un dossier vide : `pip install komorinlp`, puis le même test qu'à l'étape 5.
- Mettre à jour la date dans `CITATION.cff`.

**DOI (pour citer la bibliothèque dans un article)** : avant la release, se connecter sur
https://zenodo.org avec le compte GitHub, onglet **GitHub**, activer le dépôt `komorinlp`.
Chaque release reçoit alors un DOI. À ajouter ensuite dans `CITATION.cff` et le README.

## Étape 8 — Publier une mise à jour

1. Dans l'atelier `motsvides` (par exemple après une validation de la linguiste) :

```powershell
cd ..\motsvides
python -m pytest -q
python tools\exporter_komorinlp.py --sortie ..\komorinlp\src\komorinlp\data
```

   Le script affiche le nombre de mots vides exportés et s'arrête si une forme propre à ORELC
   apparaît.
2. Dans `komorinlp` : changer la version à **deux** endroits (`pyproject.toml` et
   `src/komorinlp/__init__.py`), compléter `CHANGELOG.md`, ajuster les nombres attendus dans les
   tests si les listes ont changé, puis `pytest -q`.
   - `0.1.0 → 0.1.1` : correction de données ;
   - `0.1.0 → 0.2.0` : nouvelle fonction ou nouveau tokeniseur (zdj-1.7) ;
   - `1.0.0` : quand la liste sera validée par la linguiste.
3. `git add . ; git commit -m "komorinlp 0.2.0" ; git push`, puis une nouvelle release `v0.2.0`.

**Une version publiée sur PyPI ne peut jamais être remplacée** (on peut la retirer, pas
réutiliser son numéro). En cas d'erreur, on publie la version suivante.

## En cas de problème

- `twine check` échoue : le README contient une erreur de mise en forme ; relancer après correction.
- Le workflow `publier` échoue avec « invalid-publisher » : les champs du *pending publisher*
  (compte, dépôt, nom du workflow, environnement) ne correspondent pas exactement.
- « File already exists » : ce numéro de version est déjà publié ; passer au suivant.
- Un fichier d'ORELC apparaît dans `git status` : ne pas valider, le retirer du dossier.
