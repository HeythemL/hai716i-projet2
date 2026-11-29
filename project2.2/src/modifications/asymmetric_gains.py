"""
Asymmetric gains modification (Étape 3B).

Person A: Cinema/Concert payoff matrix with asymmetric rewards.
Two colors represent Cinema (0) and Concert (1).
Asymmetric coordination game where payoffs differ.
"""

import numpy as np
from typing import Tuple, Any, Optional
from rules.base_rules import majority_rule
from rules.new_rules import hysteresis_rule


def create_asymmetric_gain_matrix(
    gain_ratio: float = 2.0,
    base_gain: float = 1.0,
) -> np.ndarray:
    """
    Create asymmetric gain matrix for Cinema/Concert game.

    Color 0 = Cinema, Color 1 = Concert

    Matrix structure: gain_matrix[my_color, partner_color]

    Asymmetric version:
    - Both Cinema: (base_gain, base_gain)  -- symmetric baseline
    - Both Concert: (base_gain * gain_ratio, base_gain * gain_ratio)  -- preferred
    - Mismatch: (0, 0)

    Args:
        gain_ratio: Ratio of concert gain to cinema gain (default 2.0)
        base_gain: Base gain for coordination (default 1.0)

    Returns:
        2x2 gain matrix
    """
    # Symmetric but weighted coordination game
    cinema_gain = base_gain
    concert_gain = base_gain * gain_ratio

    return np.array([
        [cinema_gain, 0],      # Cinema vs Cinema, Cinema vs Concert
        [0, concert_gain],     # Concert vs Cinema, Concert vs Concert
    ])


# Wrapper rules that use asymmetric gains (gains handled by simulation loop)
def asymmetric_majority_rule(
    agent: Any,
    partner: Any,
    my_gain: float,
    partner_gain: float,
) -> Optional[int]:
    """Majority rule - gains already handled by simulation loop."""
    return majority_rule(agent, partner, my_gain, partner_gain)


def asymmetric_hysteresis_rule(
    agent: Any,
    partner: Any,
    my_gain: float,
    partner_gain: float,
    threshold: int = 2,
) -> Optional[int]:
    """Hysteresis rule - gains already handled by simulation loop."""
    return hysteresis_rule(agent, partner, my_gain, partner_gain, threshold)


# Registry of modified rules
MODIFIED_RULES_A_ASYMMETRIC = {
    'asymmetric_majority': asymmetric_majority_rule,
    'asymmetric_hysteresis': asymmetric_hysteresis_rule,
}


def get_asymmetric_rule_a(name: str):
    """Get an asymmetric modified rule by name."""
    return MODIFIED_RULES_A_ASYMMETRIC.get(name)


def run_asymmetric_experiment(
    agent_factory,
    config,
    base_rule_name: str = 'majority',
    gain_ratios: list = None,
    num_seeds: int = 30,
) -> dict:
    """
    Run experiment varying asymmetric gain ratio.

    Args:
        agent_factory: Function to create fresh agent population
        config: SimulationConfig
        base_rule_name: Base rule to use
        gain_ratios: List of gain ratios to test
        num_seeds: Number of seeds per ratio

    Returns:
        Dictionary with results per ratio
    """
    from core.pairing import run_multiple_seeds

    if gain_ratios is None:
        gain_ratios = [0.5, 1.0, 1.5, 2.0, 3.0, 5.0]

    if base_rule_name == 'majority':
        base_rule = majority_rule
        modified_rule = asymmetric_majority_rule
    elif base_rule_name == 'hysteresis':
        base_rule = hysteresis_rule
        modified_rule = asymmetric_hysteresis_rule
    else:
        raise ValueError(f"Unknown rule: {base_rule_name}")

    results = {}

    for ratio in gain_ratios:
        config.asymmetric_gains = True
        config.gain_ratio = ratio
        gain_matrix = create_asymmetric_gain_matrix(gain_ratio=ratio)

        seed_results = run_multiple_seeds(
            agent_factory, config, modified_rule, gain_matrix=gain_matrix, num_seeds=num_seeds
        )

        converged = [r for r in seed_results if r.converged]
        convergence_rate = len(converged) / len(seed_results)
        avg_rounds = np.mean([r.rounds_to_convergence for r in converged]) if converged else config.max_rounds

        from collections import Counter
        color_dist = Counter(r.winning_color for r in converged if r.winning_color is not None)

        cinema_wins = sum(1 for r in seed_results if r.winning_color == 0)
        concert_wins = sum(1 for r in seed_results if r.winning_color == 1)

        results[ratio] = {
            'convergence_rate': convergence_rate,
            'avg_rounds': avg_rounds,
            'color_distribution': dict(color_dist),
            'cinema_wins': cinema_wins,
            'concert_wins': concert_wins,
            'raw_results': seed_results,
        }

    config.asymmetric_gains = False
    config.gain_ratio = 1.0
    return results