# HAI716I Projet 2 (Partie 2) — Jeu du T-shirt

**Équipe** : Heythem (Personne A) & Sara (Personne B)  
**Dépôt** : `project2.2/`  
**Date limite** : Dimanche 29 novembre 2026, 23h59 (Paris)

---

## Installation

```bash
cd project2.2
pip install -r requirements.txt
```

Dépendances : `numpy`, `pandas`, `matplotlib`, `fpdf2`

---

## Structure du projet

```
project2.2/
├── src/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── gains.py          # Matrice de gains (Partagé)
│   │   ├── population.py     # Agents, mémoire, couleurs (Personne B)
│   │   ├── pairing.py        # Paires, convergence, simulation (Personne B)
│   │   └── runner.py         # Boucle principale, logging (Partagé)
│   ├── rules/
│   │   ├── __init__.py
│   │   ├── base_rules.py     # MajorityRule (A), ImitateBest (B)
│   │   ├── new_rules.py      # Hysteresis (A), MinoritySeeker (B)
│   │   └── registry.py       # Registre central (Partagé)
│   └── modifications/
│       ├── __init__.py
│       ├── variable_memory.py     # Mémoire variable (Personne B)
│       └── neighborhood.py        # Grille/Voisinage (Personne B)
├── experiments/
│   ├── __init__.py
│   ├── step1_base.py           # Étape 1 : Jeu de base (A+B)
│   ├── step2_new_rules.py      # Étape 2 : Nouvelles règles (A+B)
│   ├── step3c_memory.py        # Étape 3C : Mémoire variable (B)
│   └── step3d_neighborhood.py  # Étape 3D : Voisinage/Grille (B)
├── outputs/                    # Résultats CSV, graphiques
├── journal/
│   ├── journal_A.md / .pdf     # Journal Personne A (Heythem)
│   └── journal_B.md / .pdf     # Journal Personne B (Sara)
└── README.md                   # Ce fichier
```

---

## Commandes de lancement

### Étape 1 : Jeu de base
Lance les règles de base (MajorityRule + ImitateBest) avec 30 graines.

```bash
# Depuis project2.2/
python -m experiments.step1_base
```

**Sorties :**
- `outputs/etape1_resultats_globaux.csv` — Résultats détaillés par graine et règle
- `outputs/etape1_*.csv` — Résultats par règle individuelle
- Affichage console : classement, taux convergence, tours moyen, couleur gagnante

**Question répondue :** *Quelle couleur l'emporte ?* → Analyse de la distribution des couleurs finales sur 30 graines.

---

### Étape 2 : Nouvelles règles
Ajoute Hysteresis (A) et MinoritySeeker (B), compare avec l'Étape 1.

```bash
python -m experiments.step2_new_rules
```

**Sorties :**
- `outputs/etape2_comparaison.csv` — Comparatif Étape 1 vs Étape 2
- `outputs/etape2_*.csv` — Résultats par règle
- Analyse comparative : vitesse convergence, fiabilité, explication

---

### Étape 3C : Modification Mémoire Variable (Personne B)
Teste 3 modes de mémoire variable avec ImitateBest.

```bash
python -m experiments.step3c_memory
```

**Modes testés :**
1. `fixe` — Mémoire standard M=5 (référence)
2. `variable` — M change aléatoirement 1..10 chaque tour
3. `reset_periodic` — Reset mémoire tous les 20 tours
4. `reset_random` — 5% chance de reset mémoire par tour

**Sorties :**
- `outputs/etape3c_memoire.csv` — Résultats par mode et graine
- Analyse prédiction vs réalité

**Prédiction :** Mémoire variable → convergence plus lente, moins fiable.

---

### Étape 3D : Modification Voisinage/Grille (Personne B)
Teste la structure spatiale (grille 10×10) vs paires aléatoires globales.

```bash
python -m experiments.step3d_neighborhood
```

**Configurations testées :**
1. `aleatoire_global` — Paires aléatoires globales (référence, N=100)
2. `grille_von_neumann` — Grille 10×10, 4 voisins (haut/bas/gauche/droite)
3. `grille_moore` — Grille 10×10, 8 voisins (tous adjacents)

**Sorties :**
- `outputs/etape3d_voisinage.csv` — Résultats par config et graine
- Analyse domaines, coexistence, prédiction vs réalité

**Prédiction :** Grille → convergence plus lente, domaines stables, coexistence.

---

## Reproductibilité

Toutes les expériences utilisent des graines fixes déterministes :
- Graine de base : **42**
- Graines dérivées : `42 + g * 100` pour g = 0..29

Pour relancer une expérience exacte :
```bash
# Exemple : Étape 1, règle ImitateBest, seed 42
python -c "
from src.core.runner import lancer_experience
from src.rules.base_rules import imitate_best
lancer_experience(N=100, M=5, regle=imitate_best, nb_graines=1, max_tours=500, seed=42)
"
```

---

## Journal de bord

Deux journaux (Markdown + PDF) :
- `journal/journal_A.md` & `.pdf` — Personne A (Heythem)
- `journal/journal_B.md` & `.pdf` — Personne B (Sara)

Contenu : protocole, règles, prédictions Étape 3, captures d'écran, reproductibilité, impasses.

---

## Paramètres par défaut (protocole commun)

| Paramètre | Valeur | Justification |
|-----------|--------|---------------|
| Population (N) | 100 | Pair, assez grand pour stats |
| Mémoire (M) | 5 | Selon cours |
| Tours max | 500 | Évite boucles infinies |
| Graines | 30 | Statistiquement significatif |
| Seed base | 42 | Reproductibilité |
| Seuil convergence | 100% même couleur | Définition du succès |

---

## Auteurs

- **Personne A (Heythem)** : MajorityRule, Hysteresis, Têtus, Gains asymétriques, README, engine
- **Personne B (Sara)** : ImitateBest, MinoritySeeker, Mémoire variable, Voisinage/Grille, pairing, runner, journal principal