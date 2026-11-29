"""
Formation des paires, détection de convergence, boucle de simulation (Personne B).

Responsable : Personne B (Sara)
"""

import random
from .population import Agent, compter_couleurs, est_converge, couleur_gagnante
from .gains import gain, R, B


def former_paires_aleatoires(agents, seed=None):
    """
    Forme des paires aléatoires parmi les agents.

    Args:
        agents: Liste des agents
        seed: Graine pour reproductibilité

    Returns:
        Liste de tuples (agent_i, agent_j)
    """
    if seed is not None:
        random.seed(seed)

    indices = list(range(len(agents)))
    random.shuffle(indices)

    paires = []
    for i in range(0, len(indices), 2):
        if i + 1 < len(indices):
            paires.append((agents[indices[i]], agents[indices[i + 1]]))

    return paires


def jouer_tour(agents, paires):
    """
    Joue un tour : chaque paire interagit, agents observent, puis mise à jour.

    Args:
        agents: Liste de tous les agents
        paires: Liste de tuples (agent_i, agent_j)

    Returns:
        dict avec gains totaux et observations
    """
    gains_totaux = {R: 0, B: 0}

    # Phase 1 : Interaction et observation
    for agent_i, agent_j in paires:
        # Gain pour ce tour
        g_i, g_j = gain(agent_i.couleur, agent_j.couleur)
        gains_totaux[agent_i.couleur] += g_i
        gains_totaux[agent_j.couleur] += g_j

        # Chaque agent observe la couleur de son partenaire
        agent_i.observer(agent_j.couleur)
        agent_j.observer(agent_i.couleur)

    # Phase 2 : Mise à jour des couleurs (simultanée)
    # On calcule les nouvelles couleurs d'abord
    nouvelles_couleurs = {}
    for agent in agents:
        nouvelles_couleurs[id(agent)] = agent.mettre_a_jour(tour=0)  # tour sera passé par le caller

    # Puis on applique
    for agent in agents:
        agent.couleur = nouvelles_couleurs[id(agent)]

    return gains_totaux


def simulation(agents, max_tours=500, regle=None, seed=None, verbose=False):
    """
    Lance la simulation complète jusqu'à convergence ou max_tours.

    Args:
        agents: Liste d'agents initialisés
        max_tours: Nombre maximum de tours
        regle: Fonction de règle de mise à jour (si None, utilise agent.regle)
        seed: Graine aléatoire
        verbose: Afficher les détails

    Returns:
        dict avec résultats : {'converge': bool, 'tours': int, 'couleur_finale': str, 'historique': list}
    """
    if seed is not None:
        random.seed(seed)

    # Assigner la règle à tous les agents si fournie
    if regle is not None:
        for agent in agents:
            agent.regle = regle

    historique = []

    for tour in range(max_tours):
        # Former paires aléatoires
        paires = former_paires_aleatoires(agents, seed=seed + tour * 1000 if seed else None)

        # Jouer le tour
        for agent_i, agent_j in paires:
            # Observation
            agent_i.observer(agent_j.couleur)
            agent_j.observer(agent_i.couleur)

        # Mise à jour simultanée
        nouvelles_couleurs = {}
        for agent in agents:
            nouvelles_couleurs[id(agent)] = agent.mettre_a_jour(tour)
        for agent in agents:
            agent.couleur = nouvelles_couleurs[id(agent)]

        # Enregistrer l'état
        comptage = compter_couleurs(agents)
        historique.append({
            'tour': tour,
            'R': comptage[R],
            'B': comptage[B],
            'converge': est_converge(agents)
        })

        if verbose:
            print(f"Tour {tour}: R={comptage[R]}, B={comptage[B]}")

        # Vérifier convergence
        if est_converge(agents):
            if verbose:
                print(f"Convergence au tour {tour} ! Couleur : {couleur_gagnante(agents)}")
            return {
                'converge': True,
                'tours': tour + 1,
                'couleur_finale': couleur_gagnante(agents),
                'historique': historique
            }

    # Pas de convergence
    if verbose:
        print(f"Pas de convergence après {max_tours} tours")
    return {
        'converge': False,
        'tours': max_tours,
        'couleur_finale': couleur_gagnante(agents),
        'historique': historique
    }


def simulation_multiples_graines(N, M, regle, nb_graines=30, max_tours=500, proportion_têtus=0.0):
    """
    Lance plusieurs simulations avec différentes graines pour statistiques.

    Args:
        N: Taille population
        M: Longueur mémoire
        regle: Fonction de règle
        nb_graines: Nombre de graines à tester
        max_tours: Tours max par simulation
        proportion_têtus: Proportion d'agents têtus

    Returns:
        Liste de résultats par graine
    """
    resultats = []

    for g in range(nb_graines):
        seed = 42 + g * 100  # Graines déterministes
        agents = creer_population(N, M, regle, proportion_têtus, seed=seed)
        resultat = simulation(agents, max_tours=max_tours, seed=seed)
        resultat['seed'] = seed
        resultats.append(resultat)

    return resultats


def creer_population(N, M=5, regle=None, proportion_têtus=0.0, seed=None):
    """Wrapper pour créer une population (import depuis population.py)."""
    from .population import creer_population as _creer_population
    return _creer_population(N, M, regle, proportion_têtus, seed)


if __name__ == "__main__":
    # Test rapide
    from .population import Agent

    def regle_test(memoire, couleur, tour):
        return couleur  # Ne change jamais

    agents = creer_population(10, M=5, regle=regle_test, seed=42)
    print("Test simulation 10 agents, 20 tours max :")
    resultat = simulation(agents, max_tours=20, verbose=True)
    print(f"Résultat : {resultat}")