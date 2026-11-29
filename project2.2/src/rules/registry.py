"""
Registre central de toutes les règles (Partagé A+B).
"""

from .base_rules import REGLES_BASE, REGLES_BASE_B
from .new_rules import NOUVELLES_REGLES, NOUVELLES_REGLES_B

# Toutes les règles de base (Étape 1)
REGLES_BASE_TOUTES = REGLES_BASE.copy()

# Toutes les règles Étapes 1+2
REGLES_TOUTES = {}
REGLES_TOUTES.update(REGLES_BASE)
REGLES_TOUTES.update(NOUVELLES_REGLES)

# Règles par personne
REGLES_A = {
    "MajorityRule": REGLES_BASE["MajorityRule"],
    "Hysteresis": NOUVELLES_REGLES["Hysteresis"],
}

REGLES_B = {
    "ImitateBest": REGLES_BASE_B["ImitateBest"],
    "MinoritySeeker": NOUVELLES_REGLES_B["MinoritySeeker"],
}


def get_regle(nom):
    """Récupère une règle par son nom."""
    return REGLES_TOUTES.get(nom)


def lister_regles():
    """Retourne la liste de toutes les règles disponibles."""
    return list(REGLES_TOUTES.keys())


if __name__ == "__main__":
    print("Règles disponibles :")
    for nom in lister_regles():
        print(f"  - {nom}")

    print("\nRègles Personne A :", list(REGLES_A.keys()))
    print("Règles Personne B :", list(REGLES_B.keys()))