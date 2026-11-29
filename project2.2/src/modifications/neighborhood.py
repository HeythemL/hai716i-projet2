"""
Modification : Voisinage/Grille (Étape 3 - Personne B).

Les agents sont placés sur une grille ou un réseau.
À chaque tour, chaque agent est apparié à un voisin libre tiré au hasard.
Un agent sans voisin libre ne joue pas ce tour.
"""

import random
from ..core.gains import R, B, gain


class GridAgent:
    """Agent placé sur une grille."""

    def __init__(self, x, y, couleur_initiale=None, M=5, regle=None, têtu=False):
        self.x = x
        self.y = y
        self.couleur = couleur_initiale if couleur_initiale else random.choice([R, B])
        self.memoire = []
        self.M = M
        self.regle = regle
        self.têtu = têtu

    def observer(self, couleur_partenaire):
        # Gain = 1 si même couleur, 0 sinon (comme Agent standard)
        gain_obtenu = 1 if self.couleur == couleur_partenaire else 0
        self.memoire.append((couleur_partenaire, gain_obtenu))
        if len(self.memoire) > self.M:
            self.memoire = self.memoire[-self.M:]

    def mettre_a_jour(self, tour):
        if self.têtu:
            return self.couleur
        if self.regle is None:
            return self.couleur
        return self.regle(self.memoire, self.couleur, tour)

    def position(self):
        return (self.x, self.y)

    def __repr__(self):
        return f"GridAgent(pos=({self.x},{self.y}), couleur={self.couleur})"


def creer_grille(grid_size, M=5, regle=None, proportion_têtus=0.0, seed=None):
    """
    Crée une grille carrée d'agents.

    Args:
        grid_size: Taille de la grille (grid_size x grid_size agents)
        M: Longueur mémoire
        regle: Fonction de règle
        proportion_têtus: Proportion agents têtus
        seed: Graine aléatoire

    Returns:
        dict {(x, y): agent} - dictionnaire position -> agent
    """
    if seed is not None:
        random.seed(seed)

    agents = {}
    nb_total = grid_size * grid_size
    nb_têtus = int(nb_total * proportion_têtus)
    count = 0

    for x in range(grid_size):
        for y in range(grid_size):
            têtu = count < nb_têtus
            couleur = random.choice([R, B])
            agents[(x, y)] = GridAgent(x, y, couleur, M, regle, têtu)
            count += 1

    return agents


def get_voisins(grille, x, y, grid_size, voisinage='von_neumann'):
    """
    Retourne les positions des voisins d'une case.

    Args:
        grille: dict {(x, y): agent}
        x, y: Position de l'agent
        grid_size: Taille de la grille
        voisinage: 'von_neumann' (4 voisins) ou 'moore' (8 voisins)

    Returns:
        Liste de positions (x, y) des voisins existants
    """
    if voisinage == 'von_neumann':
        # 4 voisins : haut, bas, gauche, droite
        deltas = [(0, 1), (0, -1), (1, 0), (-1, 0)]
    elif voisinage == 'moore':
        # 8 voisins : tous les adjacents
        deltas = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if not (dx == 0 and dy == 0)]
    else:
        deltas = [(0, 1), (0, -1), (1, 0), (-1, 0)]

    voisins = []
    for dx, dy in deltas:
        nx, ny = x + dx, y + dy
        # Grille tore (périodique) ou bords fermés
        if 0 <= nx < grid_size and 0 <= ny < grid_size:
            voisins.append((nx, ny))

    return voisins


def former_paires_grille(grille, grid_size, seed=None, voisinage='von_neumann'):
    """
    Forme des paires en tirant au hasard un voisin libre pour chaque agent.

    Algorithme :
    1. Tous les agents sont initialement "libres"
    2. Pour chaque agent libre (dans ordre aléatoire) :
       - Trouver ses voisins libres
       - Si au moins un voisin libre : choisir un au hasard, former paire, marquer les deux comme occupés
       - Sinon : l'agent ne joue pas ce tour

    Args:
        grille: dict {(x, y): agent}
        grid_size: Taille de la grille
        seed: Graine aléatoire
        voisinage: Type de voisinage

    Returns:
        Liste de tuples ((x1, y1), (x2, y2)) positions des paires formées
    """
    if seed is not None:
        random.seed(seed)

    # Positions de tous les agents
    positions = list(grille.keys())
    random.shuffle(positions)

    libres = set(positions)
    paires = []

    for pos in positions:
        if pos not in libres:
            continue  # Déjà apparié

        x, y = pos
        # Trouver voisins libres
        voisins_pos = get_voisins(grille, x, y, grid_size, voisinage)
        voisins_libres = [v for v in voisins_pos if v in libres]

        if voisins_libres:
            # Choisir un voisin libre au hasard
            voisin_choisi = random.choice(voisins_libres)
            paires.append((pos, voisin_choisi))
            libres.remove(pos)
            libres.remove(voisin_choisi)
        # Sinon : l'agent reste libre et ne joue pas ce tour

    return paires


def simulation_grille(grille, grid_size, max_tours=500, regle=None,
                      voisinage='von_neumann', seed=None, verbose=False):
    """
    Lance la simulation sur grille.

    Args:
        grille: dict {(x, y): agent}
        grid_size: Taille de la grille
        max_tours: Tours maximum
        regle: Fonction de règle (si None, utilise agent.regle)
        voisinage: 'von_neumann' ou 'moore'
        seed: Graine
        verbose: Affichage détaillé

    Returns:
        dict avec résultats
    """
    if seed is not None:
        random.seed(seed)

    from ..core.population import compter_couleurs, est_converge, couleur_gagnante

    # Assigner règle si fournie
    if regle is not None:
        for agent in grille.values():
            agent.regle = regle

    historique = []
    agents_list = list(grille.values())

    for tour in range(max_tours):
        # Former paires sur grille
        paires_pos = former_paires_grille(grille, grid_size, seed=seed + tour * 1000 if seed else None, voisinage=voisinage)

        # Jouer les paires
        for pos1, pos2 in paires_pos:
            agent1 = grille[pos1]
            agent2 = grille[pos2]

            # Observation mutuelle
            agent1.observer(agent2.couleur)
            agent2.observer(agent1.couleur)

        # Mise à jour simultanée (tous les agents, même ceux qui n'ont pas joué)
        nouvelles_couleurs = {}
        for agent in agents_list:
            nouvelles_couleurs[id(agent)] = agent.mettre_a_jour(tour)
        for agent in agents_list:
            agent.couleur = nouvelles_couleurs[id(agent)]

        # Historérique
        comptage = compter_couleurs(agents_list)
        historique.append({
            'tour': tour,
            'R': comptage[R],
            'B': comptage[B],
            'converge': est_converge(agents_list),
            'paires_jouees': len(paires_pos)
        })

        if verbose:
            print(f"Tour {tour}: R={comptage[R]}, B={comptage[B]}, Paires={len(paires_pos)}")

        if est_converge(agents_list):
            if verbose:
                print(f"Convergence au tour {tour} ! Couleur : {couleur_gagnante(agents_list)}")
            return {
                'converge': True,
                'tours': tour + 1,
                'couleur_finale': couleur_gagnante(agents_list),
                'historique': historique
            }

    if verbose:
        print(f"Pas de convergence après {max_tours} tours")
    return {
        'converge': False,
        'tours': max_tours,
        'couleur_finale': couleur_gagnante(agents_list),
        'historique': historique
    }


def simulation_grille_multiples_graines(grid_size, M, regle, nb_graines=30, max_tours=500,
                                         voisinage='von_neumann', proportion_têtus=0.0):
    """Lance plusieurs simulations sur grille avec différentes graines."""
    resultats = []

    for g in range(nb_graines):
        seed = 42 + g * 100
        grille = creer_grille(grid_size, M, regle, proportion_têtus, seed=seed)
        resultat = simulation_grille(grille, grid_size, max_tours, regle, voisinage, seed)
        resultat['seed'] = seed
        resultats.append(resultat)

    return resultats


if __name__ == "__main__":
    # Test rapide
    def regle_test(memoire, couleur, tour):
        if not memoire:
            return couleur
        from collections import Counter
        compte = Counter(memoire)
        return compte.most_common(1)[0][0]

    print("Test Grille 5x5 (25 agents) :")
    grille = creer_grille(5, M=5, regle=regle_test, seed=42)
    print(f"Agents créés : {len(grille)}")

    # Vérifier voisins
    print("\nVoisins de (2,2) - Von Neumann :")
    voisins = get_voisins(grille, 2, 2, 5, 'von_neumann')
    print(f"  {voisins}")

    print("Voisins de (0,0) - Von Neumann (bord) :")
    voisins = get_voisins(grille, 0, 0, 5, 'von_neumann')
    print(f"  {voisins}")

    print("\nTest simulation 20 tours :")
    resultat = simulation_grille(grille, 5, max_tours=20, verbose=True)
    print(f"Résultat : {resultat}")