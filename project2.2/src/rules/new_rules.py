"""
Nouvelles règles (Étape 2) - Personne B.

Règle implémentée par Personne B :
- Minority Seeker : Change de couleur si dans la minorité locale
"""

from collections import Counter
from ..core.gains import R, B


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
    "Hysteresis": hysteresis_sticky,       # Personne A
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