"""
Modification : Mémoire variable (Étape 3 - Personne B).

La longueur de la mémoire des agents varie, ou elle est remise à zéro de temps en temps.
"""

import random
from ..core.gains import R, B


class VariableMemoryAgent:
    """
    Agent avec mémoire variable.

    Modes supportés :
    - 'variable' : La longueur M change aléatoirement à chaque tour (entre 1 et M_max)
    - 'reset_periodic' : La mémoire est remise à zéro tous les K tours
    - 'reset_random' : La mémoire a une probabilité p d'être remise à zéro à chaque tour
    """

    def __init__(self, couleur_initiale=None, M=5, regle=None,
                 mode='variable', M_max=10, reset_period=20, reset_prob=0.05, têtu=False):
        self.couleur = couleur_initiale if couleur_initiale else random.choice([R, B])
        self.memoire = []
        self.M_base = M
        self.M_max = M_max
        self.regle = regle
        self.mode = mode
        self.reset_period = reset_period
        self.reset_prob = reset_prob
        self.têtu = têtu
        self.tour = 0

    def observer(self, couleur_partenaire):
        """Enregistre la couleur du partenaire et le gain, avec longueur de mémoire variable."""
        # Gain = 1 si même couleur, 0 sinon (comme Agent standard)
        gain_obtenu = 1 if self.couleur == couleur_partenaire else 0
        self.memoire.append((couleur_partenaire, gain_obtenu))

        # Déterminer la longueur effective de mémoire selon le mode
        if self.mode == 'variable':
            # M varie entre 1 et M_max
            M_effective = random.randint(1, self.M_max)
        elif self.mode == 'reset_periodic':
            M_effective = self.M_base
        elif self.mode == 'reset_random':
            M_effective = self.M_base
        else:
            M_effective = self.M_base

        # Tronquer la mémoire
        if len(self.memoire) > M_effective:
            self.memoire = self.memoire[-M_effective:]

    def check_reset(self):
        """Vérifie si la mémoire doit être remise à zéro."""
        if self.mode == 'reset_periodic':
            # Reset tous les K tours
            if self.tour > 0 and self.tour % self.reset_period == 0:
                self.memoire = []
                return True
        elif self.mode == 'reset_random':
            # Reset avec probabilité p
            if random.random() < self.reset_prob:
                self.memoire = []
                return True
        return False

    def mettre_a_jour(self, tour):
        """Applique la règle de mise à jour."""
        self.tour = tour

        if self.têtu:
            return self.couleur

        if self.regle is None:
            return self.couleur

        # Vérifier reset avant d'appliquer la règle
        self.check_reset()

        return self.regle(self.memoire, self.couleur, tour)

    def __repr__(self):
        return f"VariableMemoryAgent(couleur={self.couleur}, mode={self.mode}, M_max={self.M_max})"


def creer_population_variable_memory(N, M=5, regle=None, mode='variable',
                                      M_max=10, reset_period=20, reset_prob=0.05,
                                      proportion_têtus=0.0, seed=None):
    """
    Crée une population d'agents avec mémoire variable.

    Args:
        N: Nombre d'agents
        M: Longueur de mémoire de base
        regle: Fonction de règle de mise à jour
        mode: 'variable', 'reset_periodic', ou 'reset_random'
        M_max: Longueur max pour mode 'variable'
        reset_period: Période de reset pour mode 'reset_periodic'
        reset_prob: Probabilité de reset pour mode 'reset_random'
        proportion_têtus: Proportion d'agents têtus
        seed: Graine aléatoire

    Returns:
        Liste d'agents VariableMemoryAgent
    """
    if seed is not None:
        random.seed(seed)

    if N % 2 != 0:
        N += 1

    nb_têtus = int(N * proportion_têtus)
    agents = []

    for i in range(N):
        têtu = i < nb_têtus
        couleur = random.choice([R, B])
        agents.append(VariableMemoryAgent(
            couleur_initiale=couleur,
            M=M,
            regle=regle,
            mode=mode,
            M_max=M_max,
            reset_period=reset_period,
            reset_prob=reset_prob,
            têtu=têtu
        ))

    return agents


def simulation_variable_memory(agents, max_tours=500, seed=None, verbose=False):
    """
    Lance simulation avec agents à mémoire variable.
    """
    if seed is not None:
        random.seed(seed)

    from ..core.population import compter_couleurs, est_converge, couleur_gagnante
    from ..core.pairing import former_paires_aleatoires
    from ..core.gains import gain

    historique = []

    for tour in range(max_tours):
        paires = former_paires_aleatoires(agents, seed=seed + tour * 1000 if seed else None)

        # Observation
        for agent_i, agent_j in paires:
            agent_i.observer(agent_j.couleur)
            agent_j.observer(agent_i.couleur)

        # Mise à jour
        nouvelles_couleurs = {}
        for agent in agents:
            nouvelles_couleurs[id(agent)] = agent.mettre_a_jour(tour)
        for agent in agents:
            agent.couleur = nouvelles_couleurs[id(agent)]

        # Historique
        comptage = compter_couleurs(agents)
        historique.append({
            'tour': tour,
            'R': comptage[R],
            'B': comptage[B],
            'converge': est_converge(agents)
        })

        if verbose:
            print(f"Tour {tour}: R={comptage[R]}, B={comptage[B]}")

        if est_converge(agents):
            if verbose:
                print(f"Convergence au tour {tour} ! Couleur : {couleur_gagnante(agents)}")
            return {
                'converge': True,
                'tours': tour + 1,
                'couleur_finale': couleur_gagnante(agents),
                'historique': historique
            }

    if verbose:
        print(f"Pas de convergence après {max_tours} tours")
    return {
        'converge': False,
        'tours': max_tours,
        'couleur_finale': couleur_gagnante(agents),
        'historique': historique
    }


if __name__ == "__main__":
    # Test rapide
    def regle_test(memoire, couleur, tour):
        if not memoire:
            return couleur
        from collections import Counter
        compte = Counter(memoire)
        return compte.most_common(1)[0][0]

    print("Test Variable Memory - Mode 'variable' :")
    agents = creer_population_variable_memory(10, M=5, regle=regle_test, mode='variable', M_max=8, seed=42)
    for a in agents:
        print(f"  {a}")

    print("\nTest simulation 20 tours :")
    resultat = simulation_variable_memory(agents, max_tours=20, verbose=True)
    print(f"Résultat : {resultat}")