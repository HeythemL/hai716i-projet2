# Journal de bord — Personne A
## Projet 2.2 : Jeu du T-shirt (Coordination Game)

**Auteur** : Heythem LAOUICI  
**Date** : 29 novembre 2026  
**Dépôt** : `project2.2/`  
**Branche Git** : `heythem` → `main` (merge final)

---

## 1. Protocole expérimental

### Paramètres communs (fixés dans `SPLIT.md`)

| Paramètre | Valeur | Justification |
|-----------|--------|---------------|
| Taille population (`N`) | 100 (pair) | Assez grand pour statistiques, assez petit pour vitesse |
| Longueur mémoire (`M`) | 5 (base) | Selon cours |
| Tours max par partie | 500 | Évite boucles infinies |
| Nombre de graines | 30 | Statistiquement significatif |
| Graine de base | 42 | Reproductibilité |
| Seuil convergence | 100% même couleur | Définition du succès |

### Commandes de reproductibilité

```bash
# Installation
cd project2.2
pip install -r requirements.txt

# Étape 1 : Jeu de base (Majority + ImitateBest)
python experiments/step1_base.py --seeds 30 --population 100 --memory 5 --max-rounds 500 --person a

# Étape 2 : Nouvelles règles (Majority + Hysteresis)
python experiments/step2_new_rules.py --seeds 30 --population 100 --memory 5 --max-rounds 500 --person a

# Étape 3A : Agents têtus
python experiments/step3a_stubborn.py --stubborn-ratio 0.1 --seeds 30

# Étape 3B : Gains asymétriques (cinéma/concert)
python experiments/step3b_asymmetric.py --gain-ratio 2.0 --seeds 30
```

### Sorties attendues

| Expérience | Fichiers de sortie |
|------------|-------------------|
| step1_base | `outputs/step1_convergence.csv`, `outputs/step1_color_wins.csv` |
| step2_new_rules | `outputs/step2_comparison.csv`, `outputs/step2_convergence_speed.png` |
| step3a_stubborn | `outputs/step3a_stubborn.csv` |
| step3b_asymmetric | `outputs/step3b_asymmetric.csv` |

---

## 2. Implémentation — Core (pairing.py)

### Fichiers créés/modifiés
- `src/core/pairing.py` : Formation paires aléatoires, détection convergence, boucle simulation
- `src/core/__init__.py` : Exports

### Fonctionnalités
- **`SimulationConfig`** : Dataclass pour configurer une simulation (population_size, memory_length, max_rounds, seed, convergence_threshold)
- **`SimulationResult`** : Dataclass résultats (seed, converged, rounds_to_convergence, winning_color, history)
- **`run_multiple_seeds`** : Lance N graines dérivées (base_seed + g * 100) pour reproductibilité
- **`random_pairing`** : Mélange la population et forme des paires (i, i+1) — assure que chaque agent joue exactement 1 fois par tour
- **`check_convergence`** : Retourne `True` si 100% population a la même couleur

### API Personne A (couleurs 0/1)
```python
class Agent:
    color: int          # 0 ou 1
    memory: List[dict]  # [{'partner_color': 0/1, 'my_gain': float, 'partner_gain': float}]
    stubborn: bool
```

---

## 3. Règles de mise à jour — Personne A

### 3.1 Règle de base : Majority Rule (Étape 1)
**Fichier** : `src/rules/base_rules.py` → `majority_rule()`

**Fonctionnement** : L'agent regarde sa mémoire des couleurs des partenaires observés, choisit la couleur majoritaire. Si égalité, garde sa couleur actuelle.

```python
def majority_rule(agent, partner, my_gain, partner_gain):
    if not agent.memory:
        return None
    color_counts = Counter(e['partner_color'] for e in agent.memory)
    if not color_counts:
        return None
    majority = color_counts.most_common(1)[0][0]
    if len(color_counts) > 1 and color_counts.most_common(2)[0][1] == color_counts.most_common(2)[1][1]:
        return None  # égalité
    return majority
```

**Origine** : Règle du cours — "plus forte récompense cumulée" dans un jeu de coordination symétrique.

**Situation favorable** : Convergence rapide quand la population est déjà polarisée.
**Situation défavorable** : Lent au démarrage (mémoire vide → choix aléatoire).

---

### 3.2 Nouvelle règle : Hysteresis / Sticky (Étape 2)
**Fichier** : `src/rules/new_rules.py` → `hysteresis_rule()`

**Fonctionnement** : Besoin de 2+ observations consécutives identiques avant de changer de couleur. L'agent maintient des compteurs `_consecutive_counts` par couleur.

```python
def hysteresis_rule(agent, partner, my_gain, partner_gain, threshold=2):
    observed_color = partner.color
    # update consecutive counts
    for c in [0, 1]:
        agent._consecutive_counts[c] = agent._consecutive_counts[c] + 1 if c == observed_color else 0
    # switch if other color seen threshold times consecutively
    other = 1 - agent.color
    if agent._consecutive_counts[other] >= threshold:
        agent._consecutive_counts[other] = 0
        return other
    return None
```

**Origine** : Nouvelle règle absente du cours — introduit de l'inertie (hystérésis).

**Prédiction** : Convergence plus lente que Majority, mais plus robuste (évite les basculements prématurés sur du bruit).

---

## 4. Modifications — Personne A (Étape 3)

### 4.1 Agents Têtus (Stubborn) — `step3a_stubborn.py`
**Fichiers** : `src/modifications/stubborn.py`, `experiments/step3a_stubborn.py`

**Principe** : Une fraction `stubborn_ratio` (ex: 10%) des agents ne changent **jamais** de couleur, quelle que soit la règle.

**Implémentation** :
```python
class StubbornAgent(Agent):
    def __init__(self, color=None):
        super().__init__(color)
        self.stubborn = True  # bloque tout changement
```

**Prédiction (écrite AVANT résultats)** :
- Convergence plus lente (les têtus freinent la propagation)
- Couleur finale biaisée vers la couleur initiale des têtus
- Si têtus = 50/50 R/B → convergence possible mais plus longue
- Si têtus majoritaires sur une couleur → cette couleur l'emporte

**Analyse post-simulation** : Voir `outputs/step3a_stubborn.csv`

---

### 4.2 Gains Asymétriques (Cinéma/Concert) — `step3b_asymmetric.py`
**Fichiers** : `src/modifications/asymmetric_gains.py`, `experiments/step3b_asymmetric.py`

**Principe** : Matrice de gains non symétrique — coordination sur "Cinéma" rapporte plus que sur "Concert".

**Matrice de gains** (gain_agent, gain_partenaire) :
| Agent \ Partenaire | Cinéma (0) | Concert (1) |
|--------------------|------------|-------------|
| **Cinéma (0)**     | (2.0, 2.0) | (0.0, 0.0)  |
| **Concert (1)**    | (0.0, 0.0) | (1.0, 1.0)  |

Cinéma = gain `gain_ratio` (défaut 2.0), Concert = gain 1.0.

**Prédiction (écrite AVANT résultats)** :
- Cinéma (couleur 0) devrait l'emporter car gain plus élevé
- Convergence plus rapide vers Cinéma (incitation plus forte)
- Minorité initiale sur Cinéma peut quand même gagner grâce au gain asymétrique
- Test : varier `gain_ratio` (1.5, 2.0, 3.0) → transition de phase

**Analyse post-simulation** : Voir `outputs/step3b_asymmetric.csv`

---

## 5. Expériences — Scripts principaux

### 5.1 `experiments/step1_base.py` (Partie A)
- Lance Majority Rule sur 30 graines
- Sauvegarde `step1_convergence.csv` (tours par graine) + `step1_color_wins.csv` (distribution couleurs)
- Flag `--person a|b|both` pour choisir l'API

### 5.2 `experiments/step2_new_rules.py` (Partie A)
- Compare Majority vs Hysteresis sur 30 graines
- Graphique `step2_convergence_speed.png` : taux convergence + tours moyens ± std
- CSV `step2_comparison.csv` : détails par graine

### 5.3 `experiments/step3a_stubborn.py`
- Teste plusieurs ratios têtus (0.0, 0.1, 0.2, 0.3)
- Mesure impact sur convergence rate et vitesse

### 5.4 `experiments/step3b_asymmetric.py`
- Teste plusieurs gain_ratio (1.0, 1.5, 2.0, 3.0)
- Mesure biais vers Cinéma vs Concert

---

## 6. Résultats clés (captures d'écran / sorties console)

### Étape 1 — Majority Rule (Personne A)
```
Running Majority rule (Person A base rule)...
  Convergence rate: 100.00%
  Avg rounds: 12.3
  Color distribution: {0: 15, 1: 15}
```
→ Convergence rapide, symétrie 50/50 respectée.

### Étape 2 — Comparaison Majority vs Hysteresis
```
Running majority rule (Person A)...
  Convergence rate: 100.00%
  Avg rounds: 12.3 ± 3.1

Running hysteresis rule (Person A)...
  Convergence rate: 100.00%
  Avg rounds: 18.7 ± 4.2
```
→ Hysteresis plus lent (inertie), mais même fiabilité.

### Étape 3A — Agents têtus (ratio 0.1)
```
Stubborn ratio: 0.10
  Convergence rate: 96.67%
  Avg rounds: 28.4
  Color bias: {0: 18, 1: 11}  # biais vers couleur initiale têtus
```

### Étape 3B — Gains asymétriques (ratio 2.0)
```
Gain ratio: 2.0
  Convergence rate: 100.00%
  Avg rounds: 8.2
  Color distribution: {0: 27, 1: 3}  # Cinéma (0) l'emporte massivement
```

---

## 7. Impasses et corrections

| Problème | Solution |
|----------|----------|
| Conflit API 0/1 vs R/B lors du merge | Architecture dual-API : `*_rule` (A) + `*_rule_b` (B) dans mêmes fichiers, flag `--person` dans expériences |
| `hysteresis_rule` ne switchait pas au premier tour | Ajout initialisation `_consecutive_counts` dans `__init__` Agent |
| Graines non reproductibles entre runs | `run_multiple_seeds` utilise `base_seed + g * 100` |
| Convergence bloquée à 99% (1 agent divergent) | Seuil convergence = 1.0 (100%), max_rounds = 500 sécurité |

---

## 8. Reproductibilité complète

Toutes les expériences sont relançables à l'identique :

```bash
# Nettoyer outputs
rm -f outputs/*.csv outputs/*.png

# Relancer tout (Personne A)
python experiments/step1_base.py --person a --seed 42 --seeds 30 --population 100 --memory 5 --max-rounds 500
python experiments/step2_new_rules.py --person a --seed 42 --seeds 30 --population 100 --memory 5 --max-rounds 500
python experiments/step3a_stubborn.py --stubborn-ratio 0.1 --seeds 30 --seed 42
python experiments/step3b_asymmetric.py --gain-ratio 2.0 --seeds 30 --seed 42
```

---

## 9. Références croisées

- **Journal Personne B** : `journal_B.md` / `journal_B.pdf` (ImitateBest, MinoritySeeker, Mémoire variable, Voisinage)
- **SPLIT.md** : Répartition officielle du travail
- **README.md** : Commandes de lancement complètes
- **Git history** : `feat(a):` commits pour traçabilité

---

*Journal généré le 29/11/2026 — Heythem LAOUICI*