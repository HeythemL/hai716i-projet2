"""
Étape 3B: Gains asymétriques (Asymmetric gains) - Person A's modification.

Outputs:
- outputs/step3b_asymmetric.csv: Results per gain ratio
"""

import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.pairing import SimulationConfig
from modifications.asymmetric_gains import run_asymmetric_experiment, create_asymmetric_gain_matrix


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


def run_step3b_experiment(
    population_size: int = 100,
    memory_length: int = 5,
    max_rounds: int = 500,
    num_seeds: int = 30,
    base_seed: int = 42,
    output_dir: str = 'outputs',
    base_rule: str = 'majority',
    gain_ratios: list = None,
) -> dict:
    """Run Étape 3B experiment: Asymmetric gains modification."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    if gain_ratios is None:
        gain_ratios = [0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0, 5.0]

    def agent_factory():
        return create_population(population_size, memory_length)

    config = SimulationConfig(
        population_size=population_size,
        memory_length=memory_length,
        max_rounds=max_rounds,
        seed=base_seed,
        convergence_threshold=1.0,
    )

    print(f"Running Asymmetric Gains experiment with {base_rule} rule...")
    print(f"Testing gain ratios: {gain_ratios}")

    results = run_asymmetric_experiment(
        agent_factory, config, base_rule_name=base_rule,
        gain_ratios=gain_ratios, num_seeds=num_seeds
    )

    # Convert to DataFrame for CSV
    rows = []
    for ratio, data in results.items():
        rows.append({
            'base_rule': base_rule,
            'gain_ratio': ratio,
            'convergence_rate': data['convergence_rate'],
            'avg_rounds': data.get('avg_rounds', 0),
            'cinema_wins': data['cinema_wins'],
            'concert_wins': data['concert_wins'],
        })

    df = pd.DataFrame(rows)
    df.to_csv(Path(output_dir) / 'step3b_asymmetric.csv', index=False)

    # Create plots
    _create_plots(results, base_rule, output_dir)

    print("\nResults:")
    for ratio, data in sorted(results.items()):
        total = data['cinema_wins'] + data['concert_wins']
        cinema_pct = data['cinema_wins'] / total * 100 if total > 0 else 0
        concert_pct = data['concert_wins'] / total * 100 if total > 0 else 0
        print(f"  Ratio {ratio:.2f}: Convergence={data['convergence_rate']:.2%}, "
              f"Avg rounds={data.get('avg_rounds', 0):.1f}, "
              f"Cinema={cinema_pct:.1f}%, Concert={concert_pct:.1f}%")

    print(f"\nResults saved to {output_dir}/")
    return results


def _create_plots(results: dict, base_rule: str, output_dir: str):
    fig, axes = plt.subplots(2, 2, figsize=(10, 8))

    ratios = sorted(results.keys())
    conv_rates = [results[r]['convergence_rate'] for r in ratios]
    avg_rounds = [results[r].get('avg_rounds', 0) for r in ratios]
    cinema_pref = [results[r]['cinema_wins'] / (results[r]['cinema_wins'] + results[r]['concert_wins'])
                   if (results[r]['cinema_wins'] + results[r]['concert_wins']) > 0 else 0.5
                   for r in ratios]
    concert_pref = [1 - c for c in cinema_pref]

    ax1 = axes[0, 0]
    ax1.plot(ratios, conv_rates, 'o-', color='tab:blue', linewidth=2, markersize=8)
    ax1.set_xlabel('Gain Ratio (Concert/Cinema)')
    ax1.set_ylabel('Convergence Rate')
    ax1.set_title(f'Convergence Rate vs Gain Ratio ({base_rule})')
    ax1.set_ylim(0, 1.05)
    ax1.set_xscale('log')
    ax1.grid(True, alpha=0.3)

    ax2 = axes[0, 1]
    ax2.plot(ratios, avg_rounds, 's-', color='tab:orange', linewidth=2, markersize=8)
    ax2.set_xlabel('Gain Ratio (Concert/Cinema)')
    ax2.set_ylabel('Average Rounds to Convergence')
    ax2.set_title(f'Convergence Speed vs Gain Ratio ({base_rule})')
    ax2.set_xscale('log')
    ax2.grid(True, alpha=0.3)

    ax3 = axes[1, 0]
    ax3.plot(ratios, cinema_pref, 'o-', label='Cinema (Color 0)', color='tab:blue', linewidth=2, markersize=8)
    ax3.plot(ratios, concert_pref, 's-', label='Concert (Color 1)', color='tab:orange', linewidth=2, markersize=8)
    ax3.axhline(y=0.5, color='gray', linestyle='--', alpha=0.5)
    ax3.set_xlabel('Gain Ratio (Concert/Cinema)')
    ax3.set_ylabel('Winning Color Proportion')
    ax3.set_title(f'Color Preference vs Gain Ratio ({base_rule})')
    ax3.set_ylim(0, 1.05)
    ax3.set_xscale('log')
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    ax4 = axes[1, 1]
    for i, ratio in enumerate([0.5, 1.0, 2.0, 5.0]):
        if ratio in ratios:
            matrix = create_asymmetric_gain_matrix(ratio)
            ax4.text(0.1, 0.8 - i*0.15, f'Ratio {ratio}: Cinema={matrix[0,0]}, Concert={matrix[1,1]}',
                    transform=ax4.transAxes, fontsize=10)
    ax4.set_xlim(0, 1)
    ax4.set_ylim(0, 1)
    ax4.axis('off')
    ax4.set_title('Example Payoff Matrices')

    plt.tight_layout()
    plt.savefig(Path(output_dir) / f'step3b_asymmetric_{base_rule}.png', dpi=150, bbox_inches='tight')
    plt.close()


def main():
    parser = argparse.ArgumentParser(description='Étape 3B: Asymmetric gains experiment')
    parser.add_argument('--population', type=int, default=100)
    parser.add_argument('--memory', type=int, default=5)
    parser.add_argument('--max-rounds', type=int, default=500)
    parser.add_argument('--seeds', type=int, default=30)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--output', type=str, default='outputs')
    parser.add_argument('--rule', type=str, default='majority', choices=['majority', 'hysteresis'])
    parser.add_argument('--ratios', nargs='+', type=float, default=None)

    args = parser.parse_args()

    run_step3b_experiment(
        population_size=args.population,
        memory_length=args.memory,
        max_rounds=args.max_rounds,
        num_seeds=args.seeds,
        base_seed=args.seed,
        output_dir=args.output,
        base_rule=args.rule,
        gain_ratios=args.ratios,
    )


if __name__ == '__main__':
    main()