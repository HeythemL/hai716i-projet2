"""
Étape 1: Jeu de base - Person A's base rule (Majority).

Outputs:
- outputs/step1_convergence.csv: Convergence rounds per seed
- outputs/step1_color_wins.csv: Winning color distribution
"""

import argparse
import numpy as np
import pandas as pd
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.pairing import SimulationConfig, run_multiple_seeds
from rules.base_rules import majority_rule


# Minimal Agent and population factory (replace with Person B's module when available)
class Agent:
    def __init__(self, color=None):
        self.color = color if color is not None else np.random.randint(0, 2)
        self.memory = []
        self.stubborn = False
        self._consecutive_counts = {0: 0, 1: 0}


def create_population(population_size: int, memory_length: int = 5):
    """Create population with random initial colors."""
    if population_size % 2 != 0:
        population_size += 1
    return [Agent() for _ in range(population_size)]


def run_step1_experiment(
    population_size: int = 100,
    memory_length: int = 5,
    max_rounds: int = 500,
    num_seeds: int = 30,
    base_seed: int = 42,
    output_dir: str = 'outputs',
) -> dict:
    """Run Étape 1 experiment with Majority rule."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    def agent_factory():
        return create_population(population_size, memory_length)

    config = SimulationConfig(
        population_size=population_size,
        memory_length=memory_length,
        max_rounds=max_rounds,
        seed=base_seed,
        convergence_threshold=1.0,
    )

    print(f"Running Majority rule (Person A base rule)...")

    seed_results = run_multiple_seeds(
        agent_factory, config, majority_rule, num_seeds=num_seeds
    )

    # Collect data
    all_convergence_data = []
    all_color_data = []

    for r in seed_results:
        all_convergence_data.append({
            'rule': 'majority',
            'seed': r.seed,
            'converged': r.converged,
            'rounds_to_convergence': r.rounds_to_convergence,
            'winning_color': r.winning_color,
        })

        if r.converged and r.winning_color is not None:
            all_color_data.append({
                'rule': 'majority',
                'seed': r.seed,
                'winning_color': r.winning_color,
            })

    # Summary stats
    converged_results = [r for r in seed_results if r.converged]
    convergence_rate = len(converged_results) / len(seed_results)
    avg_rounds = np.mean([r.rounds_to_convergence for r in converged_results]) if converged_results else max_rounds

    from collections import Counter
    color_dist = Counter(r.winning_color for r in converged_results if r.winning_color is not None)

    print(f"  Convergence rate: {convergence_rate:.2%}")
    print(f"  Avg rounds: {avg_rounds:.1f}")
    print(f"  Color distribution: {dict(color_dist)}")

    # Save CSV outputs
    convergence_df = pd.DataFrame(all_convergence_data)
    convergence_df.to_csv(Path(output_dir) / 'step1_convergence.csv', index=False)

    color_df = pd.DataFrame(all_color_data)
    color_df.to_csv(Path(output_dir) / 'step1_color_wins.csv', index=False)

    print(f"\nResults saved to {output_dir}/")
    return {
        'convergence_rate': convergence_rate,
        'avg_rounds': avg_rounds,
        'color_distribution': dict(color_dist),
    }


def main():
    parser = argparse.ArgumentParser(description='Étape 1: Base rule experiment (Majority)')
    parser.add_argument('--population', type=int, default=100, help='Population size')
    parser.add_argument('--memory', type=int, default=5, help='Memory length')
    parser.add_argument('--max-rounds', type=int, default=500, help='Max rounds per simulation')
    parser.add_argument('--seeds', type=int, default=30, help='Number of seeds')
    parser.add_argument('--seed', type=int, default=42, help='Base seed')
    parser.add_argument('--output', type=str, default='outputs', help='Output directory')

    args = parser.parse_args()

    run_step1_experiment(
        population_size=args.population,
        memory_length=args.memory,
        max_rounds=args.max_rounds,
        num_seeds=args.seeds,
        base_seed=args.seed,
        output_dir=args.output,
    )


if __name__ == '__main__':
    main()