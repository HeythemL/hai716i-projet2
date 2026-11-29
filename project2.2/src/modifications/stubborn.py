"""
Stubborn agents modification (Étape 3A).

Person A: Some agents never change their color (configurable ratio).
"""

import numpy as np
from typing import List, Any, Optional
from rules.base_rules import majority_rule
from rules.new_rules import hysteresis_rule


def create_stubborn_agents(
    agents: List[Any],
    stubborn_ratio: float,
    rng: np.random.Generator,
) -> List[Any]:
    """
    Mark a fraction of agents as stubborn (never change color).

    Args:
        agents: List of agent objects
        stubborn_ratio: Fraction of agents to make stubborn (0.0 to 1.0)
        rng: Random number generator

    Returns:
        Modified agents list with 'stubborn' attribute set
    """
    if stubborn_ratio <= 0:
        for agent in agents:
            agent.stubborn = False
        return agents

    num_stubborn = int(len(agents) * stubborn_ratio)
    stubborn_indices = rng.choice(len(agents), size=num_stubborn, replace=False)

    for i, agent in enumerate(agents):
        agent.stubborn = (i in stubborn_indices)

    return agents


def is_stubborn(agent: Any) -> bool:
    """Check if an agent is stubborn."""
    return getattr(agent, 'stubborn', False)


# Wrapper rules that respect stubborn attribute
def stubborn_majority_rule(
    agent: Any,
    partner: Any,
    my_gain: float,
    partner_gain: float,
) -> Optional[int]:
    """Majority rule that respects stubborn agents."""
    if is_stubborn(agent):
        return None
    return majority_rule(agent, partner, my_gain, partner_gain)


def stubborn_hysteresis_rule(
    agent: Any,
    partner: Any,
    my_gain: float,
    partner_gain: float,
    threshold: int = 2,
) -> Optional[int]:
    """Hysteresis rule that respects stubborn agents."""
    if is_stubborn(agent):
        return None
    return hysteresis_rule(agent, partner, my_gain, partner_gain, threshold)


# Registry of modified rules
MODIFIED_RULES_A = {
    'stubborn_majority': stubborn_majority_rule,
    'stubborn_hysteresis': stubborn_hysteresis_rule,
}


def get_modified_rule_a(name: str):
    """Get a modified rule by name."""
    return MODIFIED_RULES_A.get(name)


def run_stubborn_experiment(
    agent_factory,
    config,
    base_rule_name: str = 'majority',
    stubborn_ratios: List[float] = None,
    num_seeds: int = 30,
) -> dict:
    """
    Run experiment varying stubborn agent ratio.

    Args:
        agent_factory: Function to create fresh agent population
        config: SimulationConfig
        base_rule_name: Base rule to use ('majority' or 'hysteresis')
        stubborn_ratios: List of stubborn ratios to test
        num_seeds: Number of seeds per ratio

    Returns:
        Dictionary with results per ratio
    """
    from core.pairing import run_multiple_seeds

    if stubborn_ratios is None:
        stubborn_ratios = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]

    if base_rule_name == 'majority':
        base_rule = majority_rule
        modified_rule = stubborn_majority_rule
    elif base_rule_name == 'hysteresis':
        base_rule = hysteresis_rule
        modified_rule = stubborn_hysteresis_rule
    else:
        raise ValueError(f"Unknown rule: {base_rule_name}")

    results = {}

    for ratio in stubborn_ratios:
        config.stubborn_ratio = ratio

        seed_results = run_multiple_seeds(
            agent_factory, config, modified_rule, num_seeds=num_seeds
        )

        converged = [r for r in seed_results if r.converged]
        convergence_rate = len(converged) / len(seed_results)
        avg_rounds = np.mean([r.rounds_to_convergence for r in converged]) if converged else config.max_rounds

        from collections import Counter
        color_dist = Counter(r.winning_color for r in converged if r.winning_color is not None)

        results[ratio] = {
            'convergence_rate': convergence_rate,
            'avg_rounds': avg_rounds,
            'color_distribution': dict(color_dist),
            'raw_results': seed_results,
        }

    config.stubborn_ratio = 0.0  # Reset
    return results