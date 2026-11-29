"""
New update rules for the T-shirt game (Étape 2).

Person A: Hysteresis / Sticky Rule - need 2+ consecutive same observations to switch (0/1 API)
Person B: Minority Seeker - switch if local minority (R/B API)
"""

from typing import Any, Optional
from collections import Counter

# Import Person B's color constants
from ..core.gains import R, B


# =============================================================================
# PERSON A API (0/1 colors, agent objects with dict memory)
# =============================================================================

def hysteresis_rule(
    agent: Any,
    partner: Any,
    my_gain: float,
    partner_gain: float,
    threshold: int = 2,
) -> Optional[int]:
    """
    Hysteresis/Sticky Rule: Need 2+ consecutive same observations before switching.

    The agent tracks consecutive observations of each color. It only switches
    to a new color if it has observed that color `threshold` times in a row.

    Args:
        agent: The agent making the decision (has 'memory' and 'color' attributes)
        partner: The partner agent
        my_gain: Gain obtained in this round
        partner_gain: Gain obtained by partner in this round
        threshold: Number of consecutive same observations needed to switch (default 2)

    Returns:
        New color (0 or 1), or None to keep current color
    """
    if not hasattr(agent, 'memory') or not agent.memory:
        return None

    if not hasattr(agent, '_consecutive_counts'):
        agent._consecutive_counts = {0: 0, 1: 0}

    # Get the color we just observed from partner
    observed_color = partner.color

    # Update consecutive counts
    for color in [0, 1]:
        if color == observed_color:
            agent._consecutive_counts[color] += 1
        else:
            agent._consecutive_counts[color] = 0

    # Check if we should switch
    current_color = agent.color
    other_color = 1 - current_color

    # If we've seen the other color enough times consecutively, switch
    if agent._consecutive_counts[other_color] >= threshold:
        # Reset the counter for the color we're switching to
        agent._consecutive_counts[other_color] = 0
        return other_color

    return None


# Registry of Person A's new rules
NEW_RULES_A = {
    'hysteresis': hysteresis_rule,
}


def get_new_rule_a(name: str):
    """Get a new rule by name (Person A's rules)."""
    return NEW_RULES_A.get(name)


# =============================================================================
# PERSON B API (R/B colors, tuples memory)
# =============================================================================

def minority_seeker(memoire, couleur_actuelle, tour):
    """
    MINORITY SEEKER (Nouvelle règle - absente du cours) :

    L'agent cherche à être dans la minorité (anti-conformisme).
    - Regarde la distribution des couleurs des partenaires dans sa mémoire
    - Si sa couleur actuelle est dans la MAJORITÉ locale : il change pour l'autre couleur
    - Si sa couleur actuelle est dans la MINORITÉ locale : il garde sa couleur
    - Si égalité : garde sa couleur

    Idée : Dans un jeu de coordination, être dans la minorité signifie qu'on perd.
    Mais cette règle vise à créer de la diversité / éviter le verrouillage prématuré.
    Elle peut aider à explorer l'espace des couleurs avant convergence.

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

    # Compter les couleurs des partenaires dans la mémoire (ignorer le gain)
    couleurs_partenaires = [cp for cp, _ in memoire]
    compte = Counter(couleurs_partenaires)
    nb_R = compte.get(R, 0)
    nb_B = compte.get(B, 0)

    # Déterminer majorité/minorité locale
    if nb_R > nb_B:
        majorite_locale = R
        minorite_locale = B
    elif nb_B > nb_R:
        majorite_locale = B
        minorite_locale = R
    else:
        # Égalité : pas de majorité claire, garde sa couleur
        return couleur_actuelle

    # Logique Minority Seeker
    if couleur_actuelle == majorite_locale:
        # Je suis dans la majorité -> je change pour être dans la minorité
        return minorite_locale
    else:
        # Je suis déjà dans la minorité -> je garde ma couleur
        return couleur_actuelle


def hysteresis_sticky(memoire, couleur_actuelle, tour, seuil=2):
    """
    HYSTERESIS / STICKY (Nouvelle règle - Personne A) :
    Besoin de 2+ observations identiques consécutives pour changer de couleur.

    La mémoire contient des tuples (couleur_partenaire, gain).
    """
    if tour == 0 or len(memoire) < seuil:
        return couleur_actuelle

    # Regarder les 'seuil' dernières observations (couleurs partenaires)
    recentes = [cp for cp, _ in memoire[-seuil:]]
    compte = Counter(recentes)

    # Si toutes les 'seuil' dernières sont la même couleur ET différente de la mienne
    if len(compte) == 1:
        couleur_dominante = recentes[0]
        if couleur_dominante != couleur_actuelle:
            return couleur_dominante

    return couleur_actuelle


# Dictionnaire des nouvelles règles (Personne B)
NOUVELLES_REGLES_B = {
    "MinoritySeeker": minority_seeker,
}

# Toutes les nouvelles règles (A + B)
NOUVELLES_REGLES = {
    "Hysteresis": hysteresis_sticky,       # Personne A (API B)
    "MinoritySeeker": minority_seeker,     # Personne B
}


if __name__ == "__main__":
    print("Test MinoritySeeker (nouvelle mémoire) :")

    # Cas 1 : Majorité R en mémoire, agent est R -> change pour B
    memoire = [('R', 1), ('R', 1), ('R', 1), ('R', 1), ('B', 0)]
    couleur = 'R'
    print(f"  Mémoire={memoire}, Couleur={couleur} -> {minority_seeker(memoire, couleur, 5)} (attendu: B)")

    # Cas 2 : Majorité R en mémoire, agent est B -> garde B (minorité)
    memoire = [('R', 1), ('R', 1), ('R', 1), ('R', 1), ('B', 0)]
    couleur = 'B'
    print(f"  Mémoire={memoire}, Couleur={couleur} -> {minority_seeker(memoire, couleur, 5)} (attendu: B)")

    # Cas 3 : Égalité
    memoire = [('R', 1), ('R', 1), ('B', 0), ('B', 0)]
    couleur = 'R'
    print(f"  Mémoire={memoire}, Couleur={couleur} -> {minority_seeker(memoire, couleur, 4)} (attendu: R)")

    # Cas 4 : Tour 0
    memoire = []
    couleur = 'R'
    print(f"  Mémoire={memoire}, Couleur={couleur}, tour=0 -> {minority_seeker(memoire, couleur, 0)} (attendu: R)")

    print("\nTest Hysteresis :")
    memoire = [('R', 1), ('R', 1), ('R', 1)]
    couleur = 'B'
    print(f"  Mémoire={memoire}, Couleur={couleur}, seuil=2 -> {hysteresis_sticky(memoire, couleur, 3, seuil=2)} (attendu: R)")