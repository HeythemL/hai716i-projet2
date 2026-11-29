"""
Étape 2: Nouvelles règles - Combined experiment (Person A + Person B).

Person A: Majority + Hysteresis (0/1 API)
Person B: ImitateBest + MinoritySeeker + Hysteresis (R/B API)

Outputs:
- outputs/step2_comparison.csv: Comparison metrics per rule (Person A)
- outputs/step2_convergence_speed.png: Convergence speed plot (Person A)
- outputs/etape2_comparaison.csv: Comparaison Étape 1 vs Étape 2 (Person B)
"""

import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import csv
import os
import sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

# Person A imports
from src.core.pairing import SimulationConfig, run_multiple_seeds
from src.rules.base_rules import majority_rule, get_base_rule_a
from src.rules.new_rules import hysteresis_rule, get_new_rule_a

# Person B imports
from src.core.runner import lancer_experience
from src.rules.base_rules import imitate_best, majority_rule_b
from src.rules.new_rules import minority_seeker, hysteresis_sticky
from src.rules.registry import REGLES_A, REGLES_B


# =============================================================================
# PERSON A: Minimal Agent and population factory (0/1 colors)
# =============================================================================

class AgentA:
    def __init__(self, color=None):
        self.color = color if color is not None else np.random.randint(0, 2)
        self.memory = []
        self.stubborn = False
        self._consecutive_counts = {0: 0, 1: 0}


def create_population_a(population_size: int, memory_length: int = 5):
    if population_size % 2 != 0:
        population_size += 1
    return [AgentA() for _ in range(population_size)]


def run_step2_experiment_a(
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
        return create_population_a(population_size, memory_length)

    config = SimulationConfig(
        population_size=population_size,
        memory_length=memory_length,
        max_rounds=max_rounds,
        seed=base_seed,
        convergence_threshold=1.0,
    )

    rules_to_test = {
        'majority': majority_rule,
        'hysteresis': hysteresis_rule,
    }

    results = {}
    all_data = []

    for rule_name, rule_func in rules_to_test.items():
        print(f"Running {rule_name} rule (Person A)...")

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

        color_dist = Counter(r.winning_color for r in converged_results if r.winning_color is not None)

        results[rule_name] = {
            'convergence_rate': convergence_rate,
            'avg_rounds': avg_rounds,
            'std_rounds': std_rounds,
            'color_distribution': dict(color_dist),
        }

        print(f"  Convergence rate: {convergence_rate:.2%}")
        print(f"  Avg rounds: {avg_rounds:.1f} ± {std_rounds:.1f}")

    df = pd.DataFrame(all_data)
    df.to_csv(Path(output_dir) / 'step2_comparison.csv', index=False)

    _create_plot_a(results, output_dir)

    print(f"\nPerson A results saved to {output_dir}/")
    return results


def _create_plot_a(results: dict, output_dir: str):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))

    rules = list(results.keys())
    conv_rates = [results[r]['convergence_rate'] for r in rules]
    avg_rounds = [results[r]['avg_rounds'] for r in rules]
    std_rounds = [results[r].get('std_rounds', 0) for r in rules]

    ax1 = axes[0]
    bars = ax1.bar(rules, conv_rates, color=['tab:blue', 'tab:orange'], alpha=0.7, edgecolor='black')
    ax1.set_ylabel('Convergence Rate')
    ax1.set_title('Convergence Rate by Rule (Person A)')
    ax1.set_ylim(0, 1.1)
    ax1.grid(axis='y', alpha=0.3)
    for bar, rate in zip(bars, conv_rates):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                f'{rate:.1%}', ha='center', va='bottom')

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


def charger_resultats_etape1(fichier):
    """Charge les résultats de l'Étape 1 depuis le CSV global (Person B)."""
    resultats = {}
    if os.path.exists(fichier):
        with open(fichier, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                nom = row['Regle']
                if nom not in resultats:
                    resultats[nom] = []
                resultats[nom].append({
                    'seed': int(row['Seed']),
                    'converge': row['Converge'] == 'True',
                    'tours': int(row['Tours']),
                    'couleur_finale': row['Couleur_Finale'],
                })
    return resultats


def sauvegarder_comparaison_csv(resultats_etape1, resultats_etape2, fichier):
    """Sauvegarde la comparaison Étape 1 vs Étape 2 (Person B)."""
    os.makedirs(os.path.dirname(fichier), exist_ok=True)
    with open(fichier, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'Regle', 'Etape', 'Convergence_%', 'Tours_Moyen', 'Couleur_R', 'Couleur_B'
        ])

        for nom, resultats in resultats_etape1.items():
            convergences = [r for r in resultats if r['converge']]
            nb_conv = len(convergences)
            taux = nb_conv / len(resultats) * 100 if resultats else 0
            if convergences:
                tours_moy = sum(r['tours'] for r in convergences) / nb_conv
                couleurs = Counter(r['couleur_finale'] for r in convergences)
                cR = couleurs.get('R', 0)
                cB = couleurs.get('B', 0)
            else:
                tours_moy = 0
                cR = cB = 0
            writer.writerow([nom, 'Etape1', f"{taux:.1f}", f"{tours_moy:.1f}", cR, cB])

        for nom, resultats in resultats_etape2.items():
            convergences = [r for r in resultats if r['converge']]
            nb_conv = len(convergences)
            taux = nb_conv / len(resultats) * 100 if resultats else 0
            if convergences:
                tours_moy = sum(r['tours'] for r in convergences) / nb_conv
                couleurs = Counter(r['couleur_finale'] for r in convergences)
                cR = couleurs.get('R', 0)
                cB = couleurs.get('B', 0)
            else:
                tours_moy = 0
                cR = cB = 0
            writer.writerow([nom, 'Etape2', f"{taux:.1f}", f"{tours_moy:.1f}", cR, cB])

    print(f"Comparaison sauvée : {fichier}")


# =============================================================================
# PERSON B: Main experiment runner
# =============================================================================

def run_step2_experiment_b():
    """Run Étape 2 experiment with Person B's rules."""
    SEED_BASE = 42
    N = 100
    M = 5
    NB_GRAINES = 30
    MAX_TOURS = 500

    print("=" * 60)
    print("ETAPE 2 : NOUVELLES REGLES - PARTIE B (Personne B)")
    print("=" * 60)
    print(f"Population: N={N}, Memoire: M={M}")
    print(f"Graines: {NB_GRAINES}, Tours max: {MAX_TOURS}")
    print()

    resultats_etape1 = charger_resultats_etape1('outputs/etape1_resultats_globaux.csv')

    regles_etape1 = {
        "MajorityRule": majority_rule_b,
        "ImitateBest": imitate_best,
    }

    regles_etape2 = {
        "MajorityRule": majority_rule_b,
        "ImitateBest": imitate_best,
        "Hysteresis": hysteresis_sticky,
        "MinoritySeeker": minority_seeker,
    }

    print(f"Regles Etape 1 ({len(regles_etape1)}) : {list(regles_etape1.keys())}")
    print(f"Regles Etape 2 ({len(regles_etape2)}) : {list(regles_etape2.keys())}")
    print()

    resultats_etape2 = {}

    for nom_regle, regle in regles_etape2.items():
        print(f"\n--- Regle : {nom_regle} ---")
        resultats = lancer_experience(
            N=N, M=M, regle=regle,
            nb_graines=NB_GRAINES,
            max_tours=MAX_TOURS,
            nom_experience=f"etape2_{nom_regle}"
        )
        resultats_etape2[nom_regle] = resultats

    sauvegarder_comparaison_csv(resultats_etape1, resultats_etape2, 'outputs/etape2_comparaison.csv')

    print(f"\n{'='*60}")
    print("ANALYSE COMPARATIVE : VITESSE ET FIABILITE")
    print(f"{'='*60}")

    print(f"\n{'Regle':<20} | {'Etape':<6} | {'Conv.%':>6} | {'Tours moy.':>10} | {'D Tours':>8} | {'D Conv.%':>8}")
    print("-" * 75)

    for nom in sorted(set(list(regles_etape1.keys()) + list(regles_etape2.keys()))):
        if nom in resultats_etape1:
            r1 = resultats_etape1[nom]
            conv1 = [r for r in r1 if r['converge']]
            taux1 = len(conv1) / len(r1) * 100 if r1 else 0
            tours1 = sum(r['tours'] for r in conv1) / len(conv1) if conv1 else MAX_TOURS
        else:
            taux1 = tours1 = 0

        if nom in resultats_etape2:
            r2 = resultats_etape2[nom]
            conv2 = [r for r in r2 if r['converge']]
            taux2 = len(conv2) / len(r2) * 100 if r2 else 0
            tours2 = sum(r['tours'] for r in conv2) / len(conv2) if conv2 else MAX_TOURS
        else:
            taux2 = tours2 = 0

        delta_tours = tours2 - tours1 if tours1 and tours2 else 0
        delta_conv = taux2 - taux1

        print(f"{nom:<20} | {'E1':<6} | {taux1:>6.1f} | {tours1:>10.1f} | {'--':>8} | {'--':>8}")
        print(f"{'':<20} | {'E2':<6} | {taux2:>6.1f} | {tours2:>10.1f} | {delta_tours:>+8.1f} | {delta_conv:>+8.1f}")

    if 'MinoritySeeker' in resultats_etape2:
        ms = resultats_etape2['MinoritySeeker']
        conv = [r for r in ms if r['converge']]
        taux = len(conv) / len(ms) * 100
        tours_moy = sum(r['tours'] for r in conv) / len(conv) if conv else MAX_TOURS

        print(f"Taux de convergence : {taux:.1f}%")
        print(f"Tours moyen (converges) : {tours_moy:.1f}")

        if 'ImitateBest' in resultats_etape2:
            ib = resultats_etape2['ImitateBest']
            conv_ib = [r for r in ib if r['converge']]
            taux_ib = len(conv_ib) / len(ib) * 100
            tours_ib = sum(r['tours'] for r in conv_ib) / len(conv_ib) if conv_ib else MAX_TOURS

            print(f"\nComparaison avec ImitateBest (regle base B) :")
            print(f"  Convergence : MinoritySeeker {taux:.1f}% vs ImitateBest {taux_ib:.1f}%")
            print(f"  Vitesse : MinoritySeeker {tours_moy:.1f} tours vs ImitateBest {tours_ib:.1f} tours")

            if taux > taux_ib:
                print("  => MinoritySeeker PLUS FIABLE (converge plus souvent)")
            elif taux < taux_ib:
                print("  => ImitateBest PLUS FIABLE")
            else:
                print("  => Fiabilite EQUIVALENTE")

            if tours_moy < tours_ib:
                print("  => MinoritySeeker PLUS RAPIDE")
            elif tours_moy > tours_ib:
                print("  => ImitateBest PLUS RAPIDE")
            else:
                print("  => Vitesse EQUIVALENTE")

        print("\nExplication theorique :")
        print("- MinoritySeeker cherche a etre dans la minorite locale")
        print("- Cela cree de l'anti-conformisme, retardant la convergence")
        print("- Mais evite le verrouillage premature sur une mauvaise couleur")
        print("- Dans un jeu de coordination pur, etre minoritaire = perdre")
        print("- Donc convergence plus lente mais potentiellement plus robuste")

    return resultats_etape1, resultats_etape2


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description='Étape 2: New rules comparison (Person A + Person B)')
    parser.add_argument('--population', type=int, default=100)
    parser.add_argument('--memory', type=int, default=5)
    parser.add_argument('--max-rounds', type=int, default=500)
    parser.add_argument('--seeds', type=int, default=30)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--output', type=str, default='outputs')
    parser.add_argument('--person', type=str, default='both', choices=['a', 'b', 'both'],
                        help='Run Person A, Person B, or both experiments')

    args = parser.parse_args()

    if args.person in ('a', 'both'):
        run_step2_experiment_a(
            population_size=args.population,
            memory_length=args.memory,
            max_rounds=args.max_rounds,
            num_seeds=args.seeds,
            base_seed=args.seed,
            output_dir=args.output,
        )

    if args.person in ('b', 'both'):
        run_step2_experiment_b()


if __name__ == '__main__':
    main()