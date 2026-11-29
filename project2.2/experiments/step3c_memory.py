"""
Etape 3C : Modification Memoire Variable (Personne B).

Teste l'effet de la memoire variable sur la convergence.
Prediction -> Simulation -> Analyse.
"""

import sys
import os
import csv
from collections import Counter

# Ajouter le repertoire racine au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.core.runner import lancer_experience
from src.rules.base_rules import imitate_best
from src.modifications.variable_memory import (
    creer_population_variable_memory,
    simulation_variable_memory
)


def sauvegarder_csv(resultats, fichier):
    """Sauvegarde resultats en CSV."""
    os.makedirs(os.path.dirname(fichier), exist_ok=True)
    with open(fichier, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Mode', 'Seed', 'Converge', 'Tours', 'Couleur_Finale', 'R_Final', 'B_Final'])
        for mode, res_list in resultats.items():
            for r in res_list:
                if r['historique']:
                    dernier = r['historique'][-1]
                    R_final = dernier['R']
                    B_final = dernier['B']
                else:
                    R_final = B_final = 0
                writer.writerow([
                    mode, r['seed'], r['converge'], r['tours'],
                    r['couleur_finale'], R_final, B_final
                ])
    print(f"\nResultats sauves : {fichier}")


def main():
    # ========================================
    # PARAMETRES FIXES
    # ========================================
    SEED_BASE = 42
    N = 100
    M = 5
    NB_GRAINES = 30
    MAX_TOURS = 500

    print("=" * 60)
    print("ETAPE 3C : MODIFICATION MEMOIRE VARIABLE (Personne B)")
    print("=" * 60)

    # ========================================
    # PREDICTION (ECRITE AVANT EXECUTION)
    # ========================================
    print("\n[PREDICTION (ecrite AVANT execution)] :")
    print("-" * 40)
    print("Mode 'variable' (M change chaque tour) :")
    print("  -> Convergence PLUS LENTE : l'agent 'oublie' vite,")
    print("     moins d'information pour coordonner.")
    print("  -> Fiabilite MOINDRE : instabilite memoire = difficulte")
    print("     a maintenir coordination.")
    print()
    print("Mode 'reset_periodic' (reset tous les 20 tours) :")
    print("  -> Perturbations periodiques -> convergence retardee")
    print("  -> Peut aider a sortir de blocs locaux (si coince)")
    print()
    print("Mode 'reset_random' (5% chance reset/tour) :")
    print("  -> Bruit memoire -> convergence plus lente, moins fiable")
    print("  -> Similaire a 'variable' mais plus stochastique")
    print()
    print("Regle de base pour test : ImitateBest (regle B)")
    print("Comparaison : memoire fixe (standard) vs variable")
    print()

    # ========================================
    # EXPERIENCES
    # ========================================

    modes = ['fixe', 'variable', 'reset_periodic', 'reset_random']
    tous_resultats = {}

    for mode in modes:
        print(f"\n{'='*20} MODE: {mode.upper()} {'='*20}")

        resultats_mode = []

        for g in range(NB_GRAINES):
            seed = SEED_BASE + g * 100

            if mode == 'fixe':
                # Population standard (memoire fixe M=5)
                from src.core.pairing import creer_population, simulation
                agents = creer_population(N, M, imitate_best, seed=seed)
                res = simulation(agents, max_tours=MAX_TOURS, seed=seed)
            else:
                # Population memoire variable
                if mode == 'variable':
                    agents = creer_population_variable_memory(
                        N, M, imitate_best, mode='variable', M_max=10, seed=seed)
                elif mode == 'reset_periodic':
                    agents = creer_population_variable_memory(
                        N, M, imitate_best, mode='reset_periodic', reset_period=20, seed=seed)
                elif mode == 'reset_random':
                    agents = creer_population_variable_memory(
                        N, M, imitate_best, mode='reset_random', reset_prob=0.05, seed=seed)

                res = simulation_variable_memory(agents, max_tours=MAX_TOURS, seed=seed)

            res['seed'] = seed
            resultats_mode.append(res)

        tous_resultats[mode] = resultats_mode

        # Stats rapides
        convergences = [r for r in resultats_mode if r['converge']]
        nb_conv = len(convergences)
        taux = nb_conv / NB_GRAINES * 100
        if convergences:
            tours_moy = sum(r['tours'] for r in convergences) / nb_conv
        else:
            tours_moy = MAX_TOURS

        print(f"  Convergence: {nb_conv}/{NB_GRAINES} ({taux:.1f}%)")
        print(f"  Tours moyen: {tours_moy:.1f}")

    # Sauvegarder
    sauvegarder_csv(tous_resultats, 'outputs/etape3c_memoire.csv')

    # ========================================
    # ANALYSE PREDICTION vs REALITE
    # ========================================
    print(f"\n{'='*60}")
    print("ANALYSE : PREDICTION vs REALITE")
    print(f"{'='*60}")

    print(f"\n{'Mode':<20} | {'Conv.%':>6} | {'Tours moy.':>10} | {'vs Fixé':>15}")
    print("-" * 55)

    # Reference : mode fixe
    ref_conv = [r for r in tous_resultats['fixe'] if r['converge']]
    ref_taux = len(ref_conv) / NB_GRAINES * 100
    ref_tours = sum(r['tours'] for r in ref_conv) / len(ref_conv) if ref_conv else MAX_TOURS

    print(f"{'fixe (reference)':<20} | {ref_taux:>6.1f} | {ref_tours:>10.1f} | {'--':>15}")

    for mode in ['variable', 'reset_periodic', 'reset_random']:
        conv = [r for r in tous_resultats[mode] if r['converge']]
        taux = len(conv) / NB_GRAINES * 100
        tours = sum(r['tours'] for r in conv) / len(conv) if conv else MAX_TOURS

        delta_taux = taux - ref_taux
        delta_tours = tours - ref_tours

        print(f"{mode:<20} | {taux:>6.1f} | {tours:>10.1f} | "
              f"DConv:{delta_taux:+.1f}% DTours:{delta_tours:+.1f}")

    print(f"\n{'='*60}")
    print("CONCLUSION ETAPE 3C")
    print(f"{'='*60}")

    # Analyser resultats
    var_conv = [r for r in tous_resultats['variable'] if r['converge']]
    var_taux = len(var_conv) / NB_GRAINES * 100
    var_tours = sum(r['tours'] for r in var_conv) / len(var_conv) if var_conv else MAX_TOURS

    if var_taux < ref_taux:
        print("[OK] CONFIRME : Memoire variable REDUIT la fiabilite de convergence")
    else:
        print("[KO] INVERSE : Memoire variable AMELIORE la fiabilite (surprenant)")

    if var_tours > ref_tours:
        print("[OK] CONFIRME : Memoire variable RALENTIT la convergence")
    else:
        print("[KO] INVERSE : Memoire variable ACCELERE la convergence (surprenant)")

    print("\nExplication :")
    print("- Memoire variable = perte d'information historique")
    print("- ImitateBest a besoin de l'historique recent pour decider")
    print("- Sans memoire stable, l'agent ne peut pas coordonner efficacement")
    print("- Reset periodique/aleatoire = perturbations regulieres -> instabilite")

    return tous_resultats


if __name__ == "__main__":
    main()