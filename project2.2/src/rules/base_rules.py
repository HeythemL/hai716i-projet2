"""
Base update rules for the T-shirt game (Étape 1).

Person A: Majority Rule (strongest cumulative reward from course) - 0/1 color API
Person B: Imitate Best (strongest cumulative reward from course) - R/B color API
"""

from typing import Any, Optional
from collections import Counter

# Import Person B's color constants
from src.core.gains import R, B


# =============================================================================
# PERSON A API (0/1 colors, agent objects with dict memory)
# =============================================================================

def majority_rule(
    agent: Any,
    partner: Any,
    my_gain: float,
    partner_gain: float,
) -> Optional[int]:
    """
    Majority Rule: Agent looks at own memory of partner colors, picks the majority.

    This is the rule with the strongest cumulative reward from the course.
    The agent examines its memory of past interactions and chooses the color
    that its partners have used most frequently.

    Args:
        agent: The agent making the decision (has 'memory' and 'color' attributes)
        partner: The partner agent (not used in this rule)
        my_gain: Gain obtained in this round
        partner_gain: Gain obtained by partner in this round

    Returns:
        New color (0 or 1), or None to keep current color
    """
    if not hasattr(agent, 'memory') or not agent.memory:
        return None  # No memory yet, keep current color

    # Count partner colors seen in memory (what the agent observed from others)
    color_counts = Counter()
    for entry in agent.memory:
        color_counts[entry['partner_color']] += 1

    if not color_counts:
        return None

    # Get majority color among observed partners
    majority_color = color_counts.most_common(1)[0][0]

    # If tie, keep current color
    if len(color_counts) > 1 and color_counts.most_common(2)[0][1] == color_counts.most_common(2)[1][1]:
        return None

    return majority_color


# Registry of Person A's base rules
BASE_RULES_A = {
    'majority': majority_rule,
}


def get_base_rule_a(name: str):
    """Get a base rule by name (Person A's rules)."""
    return BASE_RULES_A.get(name)


# =============================================================================
# PERSON B API (R/B colors, tuples memory)
# =============================================================================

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


def majority_rule_b(memoire, couleur_actuelle, tour):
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
    "MajorityRule": majority_rule_b,      # Personne A (API B)
    "ImitateBest": imitate_best,          # Personne B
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
    print(f"  Mémoire={memoire} -> {majority_rule_b(memoire, 'R', 3)} (attendu: R)")