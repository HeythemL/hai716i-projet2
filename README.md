# Projet 2 - Dilemme du Prisonnier Itéré (HAI716I)

Ce dépôt contient les deux parties du projet :

## Structure du dépôt

```
project2/
├── project2.1/              # Partie 1 : Tournoi de base + bruit + évolution
│   ├── src/
│   │   ├── tournament/      # Moteur principal
│   │   │   ├── __init__.py
│   │   │   ├── gains.py
│   │   │   ├── strategies.py
│   │   │   └── engine.py
│   │   └── experiments/     # Scripts d'expériences (étapes 1-3)
│   │       ├── step1_base.py
│   │       ├── step2_new.py
│   │       ├── step3_noise.py
│   │       ├── step3_mods.py
│   │       ├── generate_charts.py
│   │       └── md_to_pdf.py
│   ├── tests/
│   ├── journal/
│   ├── outputs/
│   ├── HAI716I_Projet_2_partie_1.md
│   ├── pyproject.toml
│   ├── requirements.txt
│   └── pytest.ini
│
├── project2.2/              # Partie 2 : [À définir]
│   └── (vide pour l'instant)
│
├── .gitignore
└── README.md                # Ce fichier
```

---

## Partie 1 : `project2.1/`

### Installation
```bash
cd project2.1
pip install -e .
```

### Commandes principales
```bash
# Étape 1 — Tournoi base (5 stratégies)
python src/experiments/step1_base.py

# Étape 2 — Tournoi élargi (7 stratégies)
python src/experiments/step2_new.py

# Étape 3A — Bruit 5%
python src/experiments/step3_noise.py

# Étape 3B — Évolution (20 générations)
python src/experiments/step3_mods.py

# Tests
pytest tests/

# Rapports PDF
python src/experiments/md_to_pdf_A.py journal/journal_A.md journal/journal_A.pdf
python src/experiments/md_to_pdf.py journal/journal_B.md journal/journal_B.pdf
```

### Stratégies (9)
| Nom | Description |
|-----|-------------|
| `ALL-D` | Défectionne toujours |
| `RANDOM` | 50/50 C ou D |
| `TIT-FOR-TAT` | Coopère tour 0, puis copie adversaire |
| `TESTER` | D tour 0 pour tester, puis TFT ou exploitation |
| `JOSS` | TFT avec 10% trahison sur C adverse |
| `GRIM` | Coopère jusqu'au 1er D, puis ALL-D définitif |
| `PAVLOV` | Win-Stay Lose-Shift : répète si gain≥3 |
| `TFT-2T` | Pardonne 1 D, riposte après 2 D consécutifs |
| `PROBER` | Test D tour 0, puis C,C ; TFT si riposte, sinon exploitation |

### Utilisation programmatique
```python
from tournament.engine import jouer_partie, jouer_tournoi, afficher_classement
from tournament.strategies import STRATEGIES

# Une partie
resultat = jouer_partie(STRATEGIES['TIT-FOR-TAT'], STRATEGIES['ALL-D'], nb_tours=10, seed=42)

# Tournoi
scores = jouer_tournoi(STRATEGIES, nb_parties=5, nb_tours=200, seed=42)
afficher_classement(scores)

# Avec bruit
scores = jouer_tournoi(STRATEGIES, nb_parties=5, nb_tours=200, seed=42, bruit=0.05)
```

---

## Partie 2 : `project2.2/`

> Structure à définir selon les consignes de la partie 2.

---

## Git

Les deux parties sont dans le même dépôt git. Commits recommandés :
```bash
git add project2.1/ project2.2/
git commit -m "Partie 1: tournoi complet + Partie 2: structure initiale"
```