# komorinlp

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24992073.svg)](https://doi.org/10.5281/zenodo.24992073)

**NLP tools for Comorian (shiKomori)**, by [Komor-IA](https://komor-ia.com).
First variety covered: **shiNgazidja** (Grande Comore, ISO 639-3 `zdj`).
*Outils de TAL pour le comorien. Version française plus bas.*

```bash
pip install komorinlp
```

No dependencies. Python 3.10+.

## Quick start

```python
import komorinlp as kn

# 1. Tokenizer zdj-1.6: splits elisions, the augment (article) and proclitics on proper nouns
kn.words("Azali nd'erais wah'eKomori.")
# ['Azali', "nd'", 'e', 'rais', "wah'", 'e', 'Komori', '.']

kn.tokenize("Omwezi")[0]
# {'i': 0, 'text': 'O', 'start': 0, 'end': 1, 'type': 'word', 'spaceAfter': False, 'morph': 'augment'}

# 2. Stop words (shiNgazidja and French)
kn.remove_stopwords("Ngapvo emezi miraru")          # ['emezi', 'miraru']
kn.is_stopword("ɓila")                               # True (ɓila = bila = Ɓila)
kn.remove_stopwords("L'enfant a plusieurs mois", lang="fr")   # ['enfant', 'mois']

# 3. Augment (article) stripping
kn.strip_augment("Omwezi")                           # 'mwezi'

# 4. Full preprocessing, e.g. for scikit-learn
kn.preprocess("Ngapvo emezi miraru")                 # ['mezi', 'miraru']
```

```python
from sklearn.feature_extraction.text import TfidfVectorizer
TfidfVectorizer(tokenizer=kn.preprocess, lowercase=False, token_pattern=None)
```

## What is inside

| Module | Content |
|---|---|
| `komorinlp.tokenizer` | Rule-based tokenizer **zdj-1.6**. Every token keeps its offsets: `text[start:end] == token["text"]`. Mode `"A"` (annotation): long augments *eze/ele/eshe* stay one token; mode `"B"` (morphology): *e · ze*. |
| `komorinlp.stopwords` | 718 shiNgazidja stop words (**provisional list**, being validated by a linguist) and 194 French stop words. |
| `komorinlp.augment` | Augment stripping for 398 forms (20 validated nouns + forms recognised on a 1,423-sentence corpus). |

The tokenizer version is available as `kn.TOKENIZER_VERSION`: record it with your annotations.

## Licence

- Code: **MIT** (`LICENSE`).
- Data in `src/komorinlp/data/`: **CC BY-NC 4.0** (`LICENSE-DATA.md`), derived from the
  [Komor-IA French–shiKomori corpus](https://huggingface.co/datasets/Komor-IA/French-ShiKomori-Parallel-Dataset).
  Non-commercial use, with credit to Komor-IA. For commercial use, contact Komor-IA.

## Citation

If you use komorinlp in your work, please cite it:

```bibtex
@software{soilahoudine_komorinlp_2026,
  author    = {Soilahoudine, Mohamed and {Komor-IA}},
  title     = {komorinlp: NLP tools for Comorian (shiKomori)},
  year      = {2026},
  version   = {0.1.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24992074},
  url       = {https://doi.org/10.5281/zenodo.24992074}
}
```

To cite all versions, use the concept DOI: [10.5281/zenodo.24992073](https://doi.org/10.5281/zenodo.24992073).

---

## En français

`komorinlp` regroupe les outils de TAL du comorien développés par Komor-IA, en commençant par le
shingazidja : un tokeniseur (zdj-1.6), des listes de mots vides (shingazidja et français) et le
retrait de l'article (augment). Les noms français des fonctions sont disponibles :
`kn.tokeniser`, `kn.mots_vides`, `kn.est_mot_vide`, `kn.retirer_mots_vides`, `kn.retirer_article`,
`kn.pretraiter`.

La liste shingazidja est **provisoire** : elle est en cours de validation par une linguiste du
projet. Pour signaler une erreur ou proposer un mot, ouvrez une *issue* sur GitHub.

Licence : code sous MIT, données sous CC BY-NC 4.0 (usage non commercial, en citant Komor-IA).

Pour citer komorinlp, voir la section *Citation* ci-dessus.
