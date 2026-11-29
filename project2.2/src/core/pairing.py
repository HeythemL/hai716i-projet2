"""
Core pairing and simulation logic for the T-shirt game.

Person A responsibilities (0/1 color API):
- Random pair formation
- Convergence detection
- Simulation loop with fixed seeds
- Stubborn agents & asymmetric gains support

Person B responsibilities (R/B color API):
- Pair formation for grid/standard agents
- Simulation loop with history tracking
- Multi-seed experiments
"""

import numpy as np
import random
from typing import List, Tuple, Optional, Callable, Any
from dataclasses import dataclass, field


# =============================================================================
# PERSON A API (0/1 colors, numpy-based)
# =============================================================================

@dataclass
class SimulationConfig:
    """Configuration for a simulation run (Person A API)."""
    population_size: int = 100
    memory_length: int = 5
    max_rounds: int = 500
    seed: int = 42
    convergence_threshold: float = 1.0  # 1.0 = 100% same color

    # Rule functions (to be set by experiment)
    update_rule: Optional[Callable] = None
    initial_colors: Optional[List[int]] = None  # 0 or 1 for two colors

    # Modifications
    stubborn_ratio: float = 0.0  # Fraction of agents that never change
    asymmetric_gains: bool = False
    gain_ratio: float = 1.0  # For asymmetric gains


@dataclass
class SimulationResult:
    """Result of a simulation run (Person A API)."""
    converged: bool
    rounds_to_convergence: int
    winning_color: Optional[int]  # 0 or 1, None if not converged
    color_history: List[List[int]]  # Color of each agent per round
    seed: int


def random_pairing(agents: List[Any], rng: np.random.Generator) -> List[Tuple[Any, Any]]:
    """
    Shuffle agents and form random pairs (Person A API).

    Args:
        agents: List of agent objects
        rng: Random number generator

    Returns:
        List of (agent1, agent2) tuples
    """
    indices = np.arange(len(agents))
    rng.shuffle(indices)

    pairs = []
    for i in range(0, len(indices), 2):
        if i + 1 < len(indices):
            pairs.append((agents[indices[i]], agents[indices[i + 1]]))

    return pairs


def check_convergence(agents: List[Any], threshold: float = 1.0) -> Tuple[bool, Optional[int]]:
    """
    Check if population has converged to a single color (Person A API).

    Args:
        agents: List of agent objects with 'color' attribute (0 or 1)
        threshold: Fraction of agents that must have same color (1.0 = 100%)

    Returns:
        Tuple of (converged: bool, winning_color: Optional[int])
    """
    if not agents:
        return True, None

    colors = [agent.color for agent in agents]
    unique_colors = set(colors)

    if len(unique_colors) == 1:
        return True, colors[0]

    # Check if threshold is met (e.g., 95% same color)
    if threshold < 1.0:
        from collections import Counter
        color_counts = Counter(colors)
        most_common_color, count = color_counts.most_common(1)[0]
        if count / len(agents) >= threshold:
            return True, most_common_color

    return False, None


def run_simulation(
    agents: List[Any],
    config: SimulationConfig,
    update_rule: Callable,
    gain_matrix: Optional[np.ndarray] = None,
) -> SimulationResult:
    """
    Run the main simulation loop (Person A API).

    Args:
        agents: List of agent objects (must have color, memory, stubborn attributes)
        config: Simulation configuration
        update_rule: Function(agent, partner, my_gain, partner_gain) -> new_color
        gain_matrix: Optional 2x2 gain matrix for asymmetric gains

    Returns:
        SimulationResult with convergence info and history
    """
    rng = np.random.Generator(np.random.PCG64(config.seed))

    # Mark stubborn agents if ratio > 0
    if config.stubborn_ratio > 0:
        num_stubborn = int(len(agents) * config.stubborn_ratio)
        stubborn_indices = rng.choice(len(agents), size=num_stubborn, replace=False)
        for idx in stubborn_indices:
            agents[idx].stubborn = True

    # Default symmetric gain matrix (coordination game)
    if gain_matrix is None:
        gain_matrix = np.array([
            [1, 0],  # Both choose 0: gain 1, different: gain 0
            [0, 1],  # Both choose 1: gain 1, different: gain 0
        ])

    color_history = []
    converged = False
    winning_color = None
    rounds_to_convergence = config.max_rounds

    for round_num in range(config.max_rounds):
        # Record current colors
        current_colors = [agent.color for agent in agents]
        color_history.append(current_colors.copy())

        # Check convergence
        converged, winning_color = check_convergence(agents, config.convergence_threshold)
        if converged:
            rounds_to_convergence = round_num
            break

        # Form random pairs
        pairs = random_pairing(agents, rng)

        # Play game for each pair
        for agent1, agent2 in pairs:
            # Skip if both are stubborn (no learning possible)
            if getattr(agent1, 'stubborn', False) and getattr(agent2, 'stubborn', False):
                continue

            color1 = agent1.color
            color2 = agent2.color

            # Get gains from matrix
            my_gain = gain_matrix[color1, color2]
            partner_gain = gain_matrix[color2, color1]

            # Apply update rule (unless stubborn)
            if not getattr(agent1, 'stubborn', False):
                new_color1 = update_rule(agent1, agent2, my_gain, partner_gain)
                if new_color1 is not None:
                    agent1.color = new_color1

            if not getattr(agent2, 'stubborn', False):
                new_color2 = update_rule(agent2, agent1, partner_gain, my_gain)
                if new_color2 is not None:
                    agent2.color = new_color2

            # Update memory for both agents
            _update_memory(agent1, color1, color2, my_gain, partner_gain, config.memory_length)
            _update_memory(agent2, color2, color1, partner_gain, my_gain, config.memory_length)

    # Final convergence check
    if not converged:
        converged, winning_color = check_convergence(agents, config.convergence_threshold)
        if converged:
            rounds_to_convergence = config.max_rounds

    return SimulationResult(
        converged=converged,
        rounds_to_convergence=rounds_to_convergence,
        winning_color=winning_color,
        color_history=color_history,
        seed=config.seed,
    )


def _update_memory(
    agent: Any,
    my_color: int,
    partner_color: int,
    my_gain: float,
    partner_gain: float,
    memory_length: int,
) -> None:
    """Update agent's memory with latest interaction (Person A API)."""
    if not hasattr(agent, 'memory'):
        agent.memory = []

    agent.memory.append({
        'my_color': my_color,
        'partner_color': partner_color,
        'my_gain': my_gain,
        'partner_gain': partner_gain,
    })

    # Keep only last M entries
    if len(agent.memory) > memory_length:
        agent.memory = agent.memory[-memory_length:]


def run_multiple_seeds(
    agent_factory: Callable[[], List[Any]],
    config: SimulationConfig,
    update_rule: Callable,
    gain_matrix: Optional[np.ndarray] = None,
    num_seeds: int = 30,
) -> List[SimulationResult]:
    """
    Run simulation with multiple seeds for statistical significance (Person A API).

    Args:
        agent_factory: Function that creates a fresh population of agents
        config: Base configuration (seed will be overridden)
        update_rule: Update rule function
        gain_matrix: Optional gain matrix
        num_seeds: Number of different seeds to run

    Returns:
        List of SimulationResult for each seed
    """
    results = []
    base_seed = config.seed

    for i in range(num_seeds):
        config.seed = base_seed + i
        agents = agent_factory()
        result = run_simulation(agents, config, update_rule, gain_matrix)
        results.append(result)

    config.seed = base_seed  # Restore
    return results


# =============================================================================
# PERSON B API (R/B colors, random module based) - for compatibility
# =============================================================================

# Import Person B's core types
from .population import Agent, compter_couleurs, est_converge, couleur_gagnante
from .gains import gain, R, B


def former_paires_aleatoires(agents, seed=None):
    """
    Forme des paires aléatoires parmi les agents (Person B API).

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


def simulation_b(agents, max_tours=500, regle=None, seed=None, verbose=False):
    """
    Lance la simulation complète jusqu'à convergence ou max_tours (Person B API).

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
    Lance plusieurs simulations avec différentes graines pour statistiques (Person B API).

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
        resultat = simulation_b(agents, max_tours=max_tours, seed=seed)
        resultat['seed'] = seed
        resultats.append(resultat)

    return resultats


def creer_population(N, M=5, regle=None, proportion_têtus=0.0, seed=None):
    """Wrapper pour créer une population (import depuis population.py)."""
    from .population import creer_population as _creer_population
    return _creer_population(N, M, regle, proportion_têtus, seed)


# Alias pour compatibilité avec runner.py (Person B API)
def simulation(agents, max_tours=500, regle=None, seed=None, verbose=False):
    """
    Alias pour simulation_b - Lance la simulation complète (Person B API).
    """
    return simulation_b(agents, max_tours, regle, seed, verbose)