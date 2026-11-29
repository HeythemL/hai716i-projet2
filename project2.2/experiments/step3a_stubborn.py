"""
Étape 3A: Têtus (Stubborn agents) - Person A's modification.

Outputs:
- outputs/step3a_stubborn.csv: Results per stubborn ratio
"""

import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.pairing import SimulationConfig
from modifications.stubborn import run_stubborn_experiment


# Minimal Agent and population factory
class Agent:
    def __init__(self, color=None):
        self.color = color if color is not None else np.random.randint(0, 2)
        self.memory = []
        self.stubborn = False
        self._consecutive_counts = {0: 0, 1: 0}


def create_population(population_size: int, memory_length: int = 5):
    if population_size % 2 != 0:
        population_size += 1
    return [Agent() for _ in range(population_size)]


def run_step3a_experiment(
    population_size: int = 100,
    memory_length: int = 5,
    max_rounds: int = 500,
    num_seeds: int = 30,
    base_seed: int = 42,
    output_dir: str = 'outputs',
    base_rule: str = 'majority',
    stubborn_ratios: list = None,
) -> dict:
    """Run Étape 3A experiment: Stubborn agents modification."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    if stubborn_ratios is None:
        stubborn_ratios = [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5]

    def agent_factory():
        return create_population(population_size, memory_length)

    config = SimulationConfig(
        population_size=population_size,
        memory_length=memory_length,
        max_rounds=max_rounds,
        seed=base_seed,
        convergence_threshold=1.0,
    )

    print(f"Running Stubborn Agents experiment with {base_rule} rule...")
    print(f"Testing ratios: {stubborn_ratios}")

    results = run_stubborn_experiment(
        agent_factory, config, base_rule_name=base_rule,
        stubborn_ratios=stubborn_ratios, num_seeds=num_seeds
    )

    # Convert to DataFrame for CSV
    rows = []
    for ratio, data in results.items():
        rows.append({
            'base_rule': base_rule,
            'stubborn_ratio': ratio,
            'convergence_rate': data['convergence_rate'],
            'avg_rounds': data.get('avg_rounds', 0),
            'color_0_wins': data['color_distribution'].get(0, 0),
            'color_1_wins': data['color_distribution'].get(1, 0),
        })

    df = pd.DataFrame(rows)
    df.to_csv(Path(output_dir) / 'step3a_stubborn.csv', index=False)

    # Create plot
    _create_plot(results, base_rule, output_dir)

    print("\nResults:")
    for ratio, data in results.items():
        print(f"  Ratio {ratio:.2f}: Convergence={data['convergence_rate']:.2%}, "
              f"Avg rounds={data.get('avg_rounds', 0):.1f}")

    print(f"\nResults saved to {output_dir}/")
    return results


def _create_plot(results: dict, base_rule: str, output_dir: str):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))

    ratios = sorted(results.keys())
    conv_rates = [results[r]['convergence_rate'] for r in ratios]
    avg_rounds = [results[r].get('avg_rounds', 0) for r in ratios]

    ax1 = axes[0]
    ax1.plot(ratios, conv_rates, 'o-', color='tab:blue', linewidth=2, markersize=8)
    ax1.set_xlabel('Stubborn Agent Ratio')
    ax1.set_ylabel('Convergence Rate')
    ax1.set_title(f'Convergence Rate vs Stubborn Ratio ({base_rule})')
    ax1.set_ylim(0, 1.05)
    ax1.grid(True, alpha=0.3)

    ax2 = axes[1]
    ax2.plot(ratios, avg_rounds, 's-', color='tab:orange', linewidth=2, markersize=8)
    ax2.set_xlabel('Stubborn Agent Ratio')
    ax2.set_ylabel('Average Rounds to Convergence')
    ax2.set_title(f'Convergence Speed vs Stubborn Ratio ({base_rule})')
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(Path(output_dir) / f'step3a_stubborn_{base_rule}.png', dpi=150, bbox_inches='tight')
    plt.close()


def main():
    parser = argparse.ArgumentParser(description='Étape 3A: Stubborn agents experiment')
    parser.add_argument('--population', type=int, default=100)
    parser.add_argument('--memory', type=int, default=5)
    parser.add_argument('--max-rounds', type=int, default=500)
    parser.add_argument('--seeds', type=int, default=30)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--output', type=str, default='outputs')
    parser.add_argument('--rule', type=str, default='majority', choices=['majority', 'hysteresis'])
    parser.add_argument('--ratios', nargs='+', type=float, default=None)

    args = parser.parse_args()

    run_step3a_experiment(
        population_size=args.population,
        memory_length=args.memory,
        max_rounds=args.max_rounds,
        num_seeds=args.seeds,
        base_seed=args.seed,
        output_dir=args.output,
        base_rule=args.rule,
        stubborn_ratios=args.ratios,
    )


if __name__ == '__main__':
    main()