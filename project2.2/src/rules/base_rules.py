"""
Règles de base du cours (Étape 1) - Personne B.

Règle implémentée par Personne B :
- Imitate Best : Choisit la couleur qui aurait donné le plus fort gain cumulé
  (dans ce jeu de coordination symétrique = couleur majoritaire chez les partenaires)
"""

from collections import Counter
from ..core.gains import R, B


def imitate_best(memoire, couleur_actuelle, tour):
    """
    IMITATE BEST (Règle du cours - plus forte récompense cumulée) :

    L'agent évalue quelle couleur (R ou B) lui aurait donné le plus de gain
    s'il l'avait jouée contre tous les partenaires observés en mémoire.

    Dans ce jeu de coordination (gain=1 si même couleur, 0 sinon) :
    - Gain cumulé si agent joue R = nombre de partenaires ayant joué R
    - Gain cumulé si agent joue B = nombre de partenaires ayant joué B

    Cela revient à choisir la couleur majoritaire dans la mémoire des partenaires.

    Args:
        memoire: Liste de tuples (couleur_partenaire, gain) (max M éléments)
        couleur_actuelle: Couleur actuelle de l'agent ('R' ou 'B')
        tour: Numéro du tour courant (0-indexé)

    Returns:
        Nouvelle couleur ('R' ou 'B')
    """
    # Tour 0 : pas d'historique, garde sa couleur initiale
    if tour == 0 or not memoire:
        return couleur_actuelle

    # Compter les couleurs des partenaires (gain cumulé hypothétique)
    couleurs_partenaires = [cp for cp, _ in memoire]
    compte = Counter(couleurs_partenaires)

    # Gain si je joue R = nb partenaires R
    # Gain si je joue B = nb partenaires B
    gain_R = compte.get(R, 0)
    gain_B = compte.get(B, 0)

    # Choisir la couleur avec le plus fort gain cumulé
    if gain_R > gain_B:
        return R
    elif gain_B > gain_R:
        return B
    else:
        # Égalité parfaite : garde sa couleur actuelle
        return couleur_actuelle


def majority_rule(memoire, couleur_actuelle, tour):
    """
    MAJORITY RULE (Règle du cours - implémentée par Personne A) :
    Adopte la couleur majoritaire dans la mémoire (partenaires observés).

    La mémoire contient des tuples (couleur_partenaire, gain).
    Identique à ImitateBest dans ce jeu symétrique.
    """
    if not memoire:
        return couleur_actuelle

    # Compter couleurs des partenaires (ignorer le gain)
    couleurs_partenaires = [cp for cp, _ in memoire]
    compte = Counter(couleurs_partenaires)

    # En cas d'égalité, garde sa couleur
    if compte[R] == compte[B]:
        return couleur_actuelle
    return compte.most_common(1)[0][0]


# Dictionnaire des règles de base (Personne B)
REGLES_BASE_B = {
    "ImitateBest": imitate_best,
}

# Toutes les règles de base (A + B) pour compatibilité
REGLES_BASE = {
    "MajorityRule": majority_rule,      # Personne A
    "ImitateBest": imitate_best,        # Personne B
}


if __name__ == "__main__":
    # Test rapide avec nouvelle mémoire (tuples)
    print("Test ImitateBest (nouvelle mémoire) :")

    # Cas 1 : Partenaires majoritairement R
    memoire = [('R', 1), ('R', 1), ('B', 0), ('R', 1)]
    couleur = 'R'
    print(f"  Mémoire={memoire}, Couleur={couleur} -> {imitate_best(memoire, couleur, 4)} (attendu: R)")

    # Cas 2 : Partenaires majoritairement B
    memoire = [('R', 0), ('B', 1), ('B', 1), ('B', 1)]
    couleur = 'R'
    print(f"  Mémoire={memoire}, Couleur={couleur} -> {imitate_best(memoire, couleur, 4)} (attendu: B)")

    # Cas 3 : Égalité
    memoire = [('R', 1), ('B', 1)]
    couleur = 'R'
    print(f"  Mémoire={memoire}, Couleur={couleur} -> {imitate_best(memoire, couleur, 2)} (attendu: R - garde)")

    # Cas 4 : Tour 0
    memoire = []
    couleur = 'R'
    print(f"  Mémoire={memoire}, Couleur={couleur}, tour=0 -> {imitate_best(memoire, couleur, 0)} (attendu: R)")

    print("\nTest MajorityRule :")
    memoire = [('R', 1), ('R', 1), ('B', 0)]
    print(f"  Mémoire={memoire} -> {majority_rule(memoire, 'R', 3)} (attendu: R)")