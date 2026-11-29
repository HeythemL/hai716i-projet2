"""
Population et agents pour le jeu du T-shirt (Partie 2).

Chaque agent :
- A une couleur actuelle (R ou B)
- A une mémoire des couleurs observées chez ses partenaires
- Suit une règle de mise à jour pour décider de changer de couleur
"""

import random
from .gains import R, B, gain


class Agent:
    """
    Agent du jeu du T-shirt.

    Attributs:
        couleur: Couleur actuelle ('R' ou 'B')
        memoire: Liste des couleurs observées chez les partenaires (max longueur M)
        regle: Fonction de mise à jour (historique_observations, couleur_actuelle, tour) -> nouvelle_couleur
        M: Longueur de la mémoire
        têtu: Booléen, si True l'agent ne change jamais de couleur (Modification Têtus)
    """

    def __init__(self, couleur_initiale=None, M=5, regle=None, têtu=False):
        self.couleur = couleur_initiale if couleur_initiale else random.choice([R, B])
        self.memoire = []  # Liste des couleurs observées (partenaires)
        self.M = M  # Longueur max de la mémoire
        self.regle = regle  # Fonction de décision
        self.têtu = têtu  # Modification Têtus : ne change jamais

    def observer(self, couleur_partenaire):
        """
        Enregistre la couleur du partenaire et le gain obtenu.
        Mémoire stocke des tuples : (couleur_partenaire, gain)
        où gain = 1 si même couleur que le partenaire, 0 sinon.
        """
        gain_obtenu = 1 if self.couleur == couleur_partenaire else 0
        self.memoire.append((couleur_partenaire, gain_obtenu))
        # Garder seulement les M dernières observations
        if len(self.memoire) > self.M:
            self.memoire = self.memoire[-self.M:]

    def mettre_a_jour(self, tour):
        """
        Applique la règle de mise à jour pour décider de la nouvelle couleur.

        Returns:
            Nouvelle couleur ('R' ou 'B')
        """
        if self.têtu:
            return self.couleur  # Ne change jamais

        if self.regle is None:
            return self.couleur  # Par défaut : garde sa couleur

        return self.regle(self.memoire, self.couleur, tour)

    def reset_memoire(self):
        """Remet la mémoire à zéro (pour Modification Mémoire variable)."""
        self.memoire = []

    def __repr__(self):
        return f"Agent(couleur={self.couleur}, M={self.M}, têtu={self.têtu})"


def creer_population(N, M=5, regle=None, proportion_têtus=0.0, seed=None):
    """
    Crée une population de N agents.

    Args:
        N: Nombre d'agents (doit être pair pour les paires)
        M: Longueur de la mémoire
        regle: Fonction de règle de mise à jour
        proportion_têtus: Proportion d'agents têtus (0.0 à 1.0)
        seed: Graine aléatoire pour reproductibilité

    Returns:
        Liste d'agents
    """
    if seed is not None:
        random.seed(seed)

    # S'assurer que N est pair
    if N % 2 != 0:
        N += 1

    nb_têtus = int(N * proportion_têtus)
    agents = []

    for i in range(N):
        têtu = i < nb_têtus
        # Couleur initiale aléatoire
        couleur = random.choice([R, B])
        agents.append(Agent(couleur_initiale=couleur, M=M, regle=regle, têtu=têtu))

    return agents


def compter_couleurs(agents):
    """Compte le nombre d'agents par couleur."""
    nb_R = sum(1 for a in agents if a.couleur == R)
    nb_B = sum(1 for a in agents if a.couleur == B)
    return {R: nb_R, B: nb_B}


def est_converge(agents):
    """Vérifie si tous les agents ont la même couleur."""
    couleurs = {a.couleur for a in agents}
    return len(couleurs) == 1


def couleur_gagnante(agents):
    """Retourne la couleur majoritaire (ou la seule si convergé)."""
    comptage = compter_couleurs(agents)
    return R if comptage[R] >= comptage[B] else B


if __name__ == "__main__":
    # Test rapide
    agents = creer_population(10, M=5, seed=42)
    print("Population initiale :")
    for a in agents:
        print(f"  {a}")
    print(f"Comptage : {compter_couleurs(agents)}")
    print(f"Convergé : {est_converge(agents)}")
    print(f"Couleur gagnante : {couleur_gagnante(agents)}")