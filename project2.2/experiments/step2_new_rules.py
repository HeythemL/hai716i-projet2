"""
Étape 2: Nouvelles règles - Person A's rules (Majority + Hysteresis).

Outputs:
- outputs/step2_comparison.csv: Comparison metrics per rule
- outputs/step2_convergence_speed.png: Convergence speed plot
"""

import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.pairing import SimulationConfig, run_multiple_seeds
from rules.base_rules import majority_rule
from rules.new_rules import hysteresis_rule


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


def run_step2_experiment(
    population_size: int = 100,
    memory_length: int = 5,
    max_rounds: int = 500,
    num_seeds: int = 30,
    base_seed: int = 42,
    output_dir: str = 'outputs',
) -> dict:
    """Run Étape 2 experiment with Person A's rules."""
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

    # Person A's rules for comparison
    rules_to_test = {
        'majority': majority_rule,
        'hysteresis': hysteresis_rule,
    }

    results = {}
    all_data = []

    for rule_name, rule_func in rules_to_test.items():
        print(f"Running {rule_name} rule...")

        seed_results = run_multiple_seeds(
            agent_factory, config, rule_func, num_seeds=num_seeds
        )

        for r in seed_results:
            all_data.append({
                'rule': rule_name,
                'seed': r.seed,
                'converged': r.converged,
                'rounds_to_convergence': r.rounds_to_convergence,
                'winning_color': r.winning_color,
            })

        converged_results = [r for r in seed_results if r.converged]
        convergence_rate = len(converged_results) / len(seed_results)
        avg_rounds = np.mean([r.rounds_to_convergence for r in converged_results]) if converged_results else max_rounds
        std_rounds = np.std([r.rounds_to_convergence for r in converged_results]) if converged_results else 0

        from collections import Counter
        color_dist = Counter(r.winning_color for r in converged_results if r.winning_color is not None)

        results[rule_name] = {
            'convergence_rate': convergence_rate,
            'avg_rounds': avg_rounds,
            'std_rounds': std_rounds,
            'color_distribution': dict(color_dist),
        }

        print(f"  Convergence rate: {convergence_rate:.2%}")
        print(f"  Avg rounds: {avg_rounds:.1f} ± {std_rounds:.1f}")

    # Save CSV
    df = pd.DataFrame(all_data)
    df.to_csv(Path(output_dir) / 'step2_comparison.csv', index=False)

    # Create plot
    _create_plot(results, output_dir)

    print(f"\nResults saved to {output_dir}/")
    return results


def _create_plot(results: dict, output_dir: str):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))

    rules = list(results.keys())
    conv_rates = [results[r]['convergence_rate'] for r in rules]
    avg_rounds = [results[r]['avg_rounds'] for r in rules]
    std_rounds = [results[r].get('std_rounds', 0) for r in rules]

    # Plot 1: Convergence rates
    ax1 = axes[0]
    bars = ax1.bar(rules, conv_rates, color=['tab:blue', 'tab:orange'], alpha=0.7, edgecolor='black')
    ax1.set_ylabel('Convergence Rate')
    ax1.set_title('Convergence Rate by Rule (Person A)')
    ax1.set_ylim(0, 1.1)
    ax1.grid(axis='y', alpha=0.3)
    for bar, rate in zip(bars, conv_rates):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                f'{rate:.1%}', ha='center', va='bottom')

    # Plot 2: Average rounds
    ax2 = axes[1]
    bars2 = ax2.bar(rules, avg_rounds, yerr=std_rounds, color=['tab:blue', 'tab:orange'], alpha=0.7,
                    edgecolor='black', capsize=5)
    ax2.set_ylabel('Average Rounds to Convergence')
    ax2.set_title('Convergence Speed by Rule (Person A)')
    ax2.grid(axis='y', alpha=0.3)
    for bar, avg, std in zip(bars2, avg_rounds, std_rounds):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + std + 5,
                f'{avg:.0f}', ha='center', va='bottom')

    plt.tight_layout()
    plt.savefig(Path(output_dir) / 'step2_convergence_speed.png', dpi=150, bbox_inches='tight')
    plt.close()


def main():
    parser = argparse.ArgumentParser(description='Étape 2: New rules comparison (Person A)')
    parser.add_argument('--population', type=int, default=100)
    parser.add_argument('--memory', type=int, default=5)
    parser.add_argument('--max-rounds', type=int, default=500)
    parser.add_argument('--seeds', type=int, default=30)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--output', type=str, default='outputs')

    args = parser.parse_args()

    run_step2_experiment(
        population_size=args.population,
        memory_length=args.memory,
        max_rounds=args.max_rounds,
        num_seeds=args.seeds,
        base_seed=args.seed,
        output_dir=args.output,
    )


if __name__ == '__main__':
    main()