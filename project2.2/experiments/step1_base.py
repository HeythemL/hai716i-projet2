"""
Étape 1: Jeu de base - Combined experiment (Person A + Person B).

Person A: Majority rule (0/1 API)
Person B: ImitateBest rule (R/B API)

Outputs:
- outputs/step1_convergence.csv: Convergence rounds per seed (Person A)
- outputs/step1_color_wins.csv: Winning color distribution (Person A)
- outputs/etape1_resultats_globaux.csv: Global results (Person B)
"""

import argparse
import numpy as np
import pandas as pd
import csv
import os
import sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

# Person A imports
from src.core.pairing import SimulationConfig, run_multiple_seeds
from src.rules.base_rules import majority_rule, get_base_rule_a

# Person B imports
from src.core.runner import lancer_experience
from src.rules.base_rules import imitate_best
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
    """Create population with random initial colors (Person A API)."""
    if population_size % 2 != 0:
        population_size += 1
    return [AgentA() for _ in range(population_size)]


def run_step1_experiment_a(
    population_size: int = 100,
    memory_length: int = 5,
    max_rounds: int = 500,
    num_seeds: int = 30,
    base_seed: int = 42,
    output_dir: str = 'outputs',
) -> dict:
    """Run Étape 1 experiment with Person A's Majority rule."""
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

    color_dist = Counter(r.winning_color for r in converged_results if r.winning_color is not None)

    print(f"  Convergence rate: {convergence_rate:.2%}")
    print(f"  Avg rounds: {avg_rounds:.1f}")
    print(f"  Color distribution: {dict(color_dist)}")

    # Save CSV outputs
    convergence_df = pd.DataFrame(all_convergence_data)
    convergence_df.to_csv(Path(output_dir) / 'step1_convergence.csv', index=False)

    color_df = pd.DataFrame(all_color_data)
    color_df.to_csv(Path(output_dir) / 'step1_color_wins.csv', index=False)

    print(f"\nPerson A results saved to {output_dir}/")
    return {
        'convergence_rate': convergence_rate,
        'avg_rounds': avg_rounds,
        'color_distribution': dict(color_dist),
    }


def sauvegarder_csv_global(resultats, fichier):
    """Sauvegarde un résumé global en CSV (Person B format)."""
    os.makedirs(os.path.dirname(fichier), exist_ok=True)
    with open(fichier, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Regle', 'Seed', 'Converge', 'Tours', 'Couleur_Finale', 'R_Final', 'B_Final'])
        for nom_regle, res_list in resultats.items():
            for r in res_list:
                if r['historique']:
                    dernier = r['historique'][-1]
                    R_final = dernier['R']
                    B_final = dernier['B']
                else:
                    R_final = B_final = 0
                writer.writerow([
                    nom_regle, r['seed'], r['converge'], r['tours'],
                    r['couleur_finale'], R_final, B_final
                ])
    print(f"\nRésultats globaux sauvés : {fichier}")


# =============================================================================
# PERSON B: Main experiment runner
# =============================================================================

def run_step1_experiment_b():
    """Run Étape 1 experiment with Person B's ImitateBest rule."""
    # PARAMÈTRES FIXES (reproductibilité)
    SEED_BASE = 42
    N = 100          # Taille population (pair)
    M = 5            # Longueur mémoire
    NB_GRAINES = 30  # Nombre de graines pour statistiques
    MAX_TOURS = 500  # Tours max par simulation

    print("=" * 60)
    print("ÉTAPE 1 : JEU DE BASE - PARTIE B (Personne B)")
    print("=" * 60)
    print(f"Population: N={N}, Mémoire: M={M}")
    print(f"Graines: {NB_GRAINES} (base={SEED_BASE})")
    print(f"Tours max: {MAX_TOURS}")
    print(f"Règles testées: {list(REGLES_B.keys())}")
    print()

    # Lancer expériences pour les règles de Personne B
    resultats_B = {}

    for nom_regle, regle in REGLES_B.items():
        print(f"\n--- Règle : {nom_regle} ---")
        resultats = lancer_experience(
            N=N, M=M, regle=regle,
            nb_graines=NB_GRAINES,
            max_tours=MAX_TOURS,
            nom_experience=f"etape1_{nom_regle}"
        )
        resultats_B[nom_regle] = resultats

    # Aussi tester les règles de Personne A pour comparaison complète
    print("\n" + "=" * 60)
    print("COMPARAISON AVEC RÈGLES PERSONNE A")
    print("=" * 60)

    resultats_A = {}
    for nom_regle, regle in REGLES_A.items():
        print(f"\n--- Règle : {nom_regle} ---")
        resultats = lancer_experience(
            N=N, M=M, regle=regle,
            nb_graines=NB_GRAINES,
            max_tours=MAX_TOURS,
            nom_experience=f"etape1_{nom_regle}"
        )
        resultats_A[nom_regle] = resultats

    # Résultats combinés
    tous_resultats = {}
    tous_resultats.update(resultats_A)
    tous_resultats.update(resultats_B)

    # Sauvegarder CSV global
    sauvegarder_csv_global(tous_resultats, 'outputs/etape1_resultats_globaux.csv')

    # Résumé final
    print(f"\n{'='*60}")
    print("RÉSUMÉ FINAL ÉTAPE 1 (Toutes règles)")
    print(f"{'='*60}")
    print(f"{'Règle':<20} {'Convergence':>12} {'Tours moy.':>12} {'Couleur R':>10} {'Couleur B':>10}")
    print("-" * 64)

    for nom, resultats in tous_resultats.items():
        convergences = [r for r in resultats if r['converge']]
        nb_conv = len(convergences)
        taux = nb_conv / NB_GRAINES * 100
        if convergences:
            tours_moy = sum(r['tours'] for r in convergences) / nb_conv
            couleurs = Counter(r['couleur_finale'] for r in convergences)
            cR = couleurs.get('R', 0)
            cB = couleurs.get('B', 0)
        else:
            tours_moy = MAX_TOURS
            cR = cB = 0
        print(f"{nom:<20} {taux:>10.1f}% {tours_moy:>12.1f} {cR:>10} {cB:>10}")

    # Question : quelle couleur l'emporte ?
    print(f"\n{'='*60}")
    print("RÉPONSE À LA QUESTION : QUELLE COULEUR L'EMPORTE ?")
    print(f"{'='*60}")

    # Analyser la couleur gagnante globale
    toutes_couleurs = []
    for resultats in tous_resultats.values():
        for r in resultats:
            if r['converge']:
                toutes_couleurs.append(r['couleur_finale'])

    dist = Counter(toutes_couleurs)
    total = sum(dist.values())

    print(f"Sur {total} convergences :")
    for couleur, count in dist.most_common():
        print(f"  {couleur} : {count} ({count/total*100:.1f}%)")

    if dist.get('R', 0) > dist.get('B', 0):
        print("\n=> ROUGE l'emporte légèrement (avantage initial aléatoire amplifié)")
    elif dist.get('B', 0) > dist.get('R', 0):
        print("\n=> BLEU l'emporte légèrement")
    else:
        print("\n=> ÉGALITÉ parfaite (symétrie du jeu respectée)")

    print("\nExplication : Le jeu est symétrique (R et B équivalents).")
    print("La couleur gagnante dépend des fluctuations initiales (graines).")
    print("Avec beaucoup de graines, on tend vers 50/50.")

    return tous_resultats


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description='Étape 1: Base rule experiment (Majority + ImitateBest)')
    parser.add_argument('--population', type=int, default=100, help='Population size')
    parser.add_argument('--memory', type=int, default=5, help='Memory length')
    parser.add_argument('--max-rounds', type=int, default=500, help='Max rounds per simulation')
    parser.add_argument('--seeds', type=int, default=30, help='Number of seeds')
    parser.add_argument('--seed', type=int, default=42, help='Base seed')
    parser.add_argument('--output', type=str, default='outputs', help='Output directory')
    parser.add_argument('--person', type=str, default='both', choices=['a', 'b', 'both'],
                        help='Run Person A, Person B, or both experiments')

    args = parser.parse_args()

    if args.person in ('a', 'both'):
        run_step1_experiment_a(
            population_size=args.population,
            memory_length=args.memory,
            max_rounds=args.max_rounds,
            num_seeds=args.seeds,
            base_seed=args.seed,
            output_dir=args.output,
        )

    if args.person in ('b', 'both'):
        run_step1_experiment_b()


if __name__ == '__main__':
    main()