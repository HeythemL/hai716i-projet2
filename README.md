# HAI716I Projet 2 — Théorie des Jeux et Évolution

**Équipe** : Heythem (Personne A) & Sara (Personne B)  
**Cours** : HAI716I — Théorie des Jeux Appliquée  
**Année** : 2026  

---

## Vue d'ensemble

Ce dépôt contient deux parties du Projet 2, chacune explorant un aspect différent de la théorie des jeux :

| Partie | Nom | Sujet | Dossier |
|--------|-----|-------|---------|
| **Partie 1** | Tournoi Prisonnier | Dilemme du prisonnier itéré — Tournoi round-robin | `project2.1/` |
| **Partie 2** | Jeu du T-shirt | Jeu d'évolution de couleurs — Règles d'imitation | `project2.2/` |

---

## Partie 1 : Tournoi Prisonnier (`project2.1/`)

### Description
Implémentation d'un tournoi round-robin pour le **dilemme du prisonnier itéré**. Chaque stratégie affronte toutes les autres sur plusieurs parties, et les scores sont accumulés pour établir un classement.

### Stratégies implémentées

**Étape 1 — 5 stratégies du cours :**
- `ALL-D` — Défectionne toujours
- `RANDOM` — Joue C ou D au hasard (50/50)
- `TIT-FOR-TAT` — Coopère au premier tour, puis copie l'adversaire
- `TESTER` — Trahit au tour 0 pour tester, puis s'adapte
- `JOSS` — TIT-FOR-TAT sournois (10% de trahison)

**Étape 2 — 5 nouvelles stratégies :**
- `GRIM` — Coopère jusqu'à la première défection adverse, puis ALL-D définitif
- `PAVLOV` — Win-Stay Lose-Shift (répète si gain ≥ 3, change sinon)
- `TFT-2T` — Pardonne une défection, riposte seulement après deux D consécutifs
- `PROBER` — Test étendu (DDCC au début), puis TFT ou exploitation

### Installation
```bash
cd project2.1
pip install -r requirements.txt
```

### Lancer le tournoi
```bash
# Tournoi complet (toutes stratégies, 5 parties par paire, 200 tours)
python -m src.tournament.engine

# Ou importer et lancer programmatiquement
python -c "
from src.tournament.engine import jouer_tournoi
from src.tournament.strategies import STRATEGIES
scores = jouer_tournoi(STRATEGIES, nb_parties=5, nb_tours=200, seed=42)
"
```

### Fichiers principaux
```
project2.1/
├── src/tournament/
│   ├── __init__.py
│   ├── gains.py          # Matrice de gains (T=5, R=3, P=2, S=0)
│   ├── strategies.py     # 10 stratégies (5 base + 5 nouvelles)
│   └── engine.py         # Moteur partie + tournoi round-robin
├── experiments/
│   ├── step1_base.py     # Étape 1 : 5 stratégies base
│   ├── step2_new.py      # Étape 2 : 10 stratégies
│   ├── step3_mods.py     # Étape 3 : Modifications
│   └── step3_noise.py    # Étape 3 : Bruit
├── tests/
│   └── test_strategies.py
├── outputs/              # Résultats CSV, graphiques
├── pyproject.toml
├── pytest.ini
└── requirements.txt
```

---

## Partie 2 : Jeu du T-shirt (`project2.2/`)

### Description
Simulation d'un **jeu d'évolution de couleurs** (le "Jeu du T-shirt") où une population d'agents choisit une couleur (Rouge/Bleu) et met à jour son choix selon des règles d'imitation. L'objectif est d'étudier la convergence, la coexistence et l'effet de modifications structurelles.

### Règles de décision

| Règle | Auteur | Description |
|-------|--------|-------------|
| `MajorityRule` | A (Heythem) | Adopte la couleur majoritaire dans sa mémoire |
| `ImitateBest` | B (Sara) | Copie la couleur de l'agent au meilleur score |
| `Hysteresis` | A (Heythem) | Change seulement si l'autre couleur dépasse un seuil (hystérésis) |
| `MinoritySeeker` | B (Sara) | Préfère la couleur minoritaire (anti-conformisme) |

### Modifications (Étape 3 — Personne B)

| Modification | Description |
|--------------|-------------|
| **Mémoire variable** | M change aléatoirement (1..10), reset périodique, reset aléatoire (5%) |
| **Voisinage/Grille** | Structure spatiale 10×10 : Von Neumann (4 voisins) ou Moore (8 voisins) |

### Installation
```bash
cd project2.2
pip install -r requirements.txt
```
Dépendances : `numpy`, `pandas`, `matplotlib`, `fpdf2`

### Commandes de lancement

#### Étape 1 : Jeu de base
```bash
python -m experiments.step1_base
```
- Règles : `MajorityRule` + `ImitateBest`
- 30 graines, N=100, M=5, 500 tours max
- Sorties : `outputs/etape1_resultats_globaux.csv`, `outputs/etape1_*.csv`

#### Étape 2 : Nouvelles règles
```bash
python -m experiments.step2_new_rules
```
- Ajoute `Hysteresis` + `MinoritySeeker`
- Comparatif avec Étape 1
- Sorties : `outputs/etape2_comparaison.csv`, `outputs/etape2_*.csv`

#### Étape 3C : Mémoire variable
```bash
python -m experiments.step3c_memory
```
- 4 modes : `fixe`, `variable`, `reset_periodic`, `reset_random`
- Règle testée : `ImitateBest`
- Sorties : `outputs/etape3c_memoire.csv`

#### Étape 3D : Voisinage/Grille
```bash
python -m experiments.step3d_neighborhood
```
- 3 configs : `aleatoire_global`, `grille_von_neumann`, `grille_moore`
- Sorties : `outputs/etape3d_voisinage.csv`

### Reproductibilité
Toutes les expériences utilisent des graines déterministes :
- Graine de base : **42**
- Graines dérivées : `42 + g * 100` pour g = 0..29

### Paramètres par défaut
| Paramètre | Valeur |
|-----------|--------|
| Population (N) | 100 |
| Mémoire (M) | 5 |
| Tours max | 500 |
| Graines | 30 |
| Seed base | 42 |
| Seuil convergence | 100% même couleur |

### Fichiers principaux
```
project2.2/
├── src/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── gains.py          # Matrice de gains partagée
│   │   ├── population.py     # Agents, mémoire, couleurs
│   │   ├── pairing.py        # Paires, convergence, simulation
│   │   └── runner.py         # Boucle principale, logging
│   ├── rules/
│   │   ├── __init__.py
│   │   ├── base_rules.py     # MajorityRule, ImitateBest
│   │   ├── new_rules.py      # Hysteresis, MinoritySeeker
│   │   └── registry.py       # Registre central des règles
│   └── modifications/
│       ├── __init__.py
│       ├── variable_memory.py     # Mémoire variable
│       └── neighborhood.py        # Grille/Voisinage
├── experiments/
│   ├── __init__.py
│   ├── step1_base.py
│   ├── step2_new_rules.py
│   ├── step3c_memory.py
│   └── step3d_neighborhood.py
├── outputs/                    # Résultats CSV, graphiques
├── journal/
│   ├── journal_A.md / .pdf     # Journal Personne A (Heythem)
│   └── journal_B.md / .pdf     # Journal Personne B (Sara)
├── requirements.txt
└── README.md                   # Ce fichier (copie dans project2.2/)
```

---

## Journaux de bord

Chaque partie possède des journaux détaillés (Markdown + PDF) documentant :
- Protocole expérimental
- Règles et stratégies implémentées
- Prédictions pour l'Étape 3
- Captures d'écran des résultats
- Reproductibilité
- Impasses et difficultés

| Fichier | Auteur |
|---------|--------|
| `project2.1/journal/journal_A.md` | Heythem |
| `project2.1/journal/journal_B.md` | Sara |
| `project2.2/journal/journal_A.md` | Heythem |
| `project2.2/journal/journal_B.md` | Sara |

---

## Auteurs

| Partie | Personne A (Heythem) | Personne B (Sara) |
|--------|---------------------|-------------------|
| **Partie 1** | Stratégies base, GRIM, PAVLOV, engine, tests, README | Stratégies base, TESTER, JOSS, TFT-2T, PROBER, experiments, bruit |
| **Partie 2** | MajorityRule, Hysteresis, Têtus, Gains asymétriques, README, engine | ImitateBest, MinoritySeeker, Mémoire variable, Voisinage/Grille, pairing, runner, journal principal |

---

## Licence

Projet académique — HAI716I 2026