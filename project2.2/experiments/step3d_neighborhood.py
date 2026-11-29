"""
Etape 3D : Modification Voisinage/Grille (Personne B).

Teste l'effet de la structure spatiale (grille) sur la convergence.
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
from src.modifications.neighborhood import (
    creer_grille,
    simulation_grille,
    simulation_grille_multiples_graines
)


def sauvegarder_csv(resultats, fichier):
    """Sauvegarde resultats en CSV."""
    os.makedirs(os.path.dirname(fichier), exist_ok=True)
    with open(fichier, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Configuration', 'Seed', 'Converge', 'Tours', 'Couleur_Finale', 'R_Final', 'B_Final', 'Paires_Moy'])
        for config, res_list in resultats.items():
            for r in res_list:
                if r['historique']:
                    dernier = r['historique'][-1]
                    R_final = dernier['R']
                    B_final = dernier['B']
                    paires_moy = sum(h['paires_jouees'] for h in r['historique']) / len(r['historique'])
                else:
                    R_final = B_final = 0
                    paires_moy = 0
                writer.writerow([
                    config, r['seed'], r['converge'], r['tours'],
                    r['couleur_finale'], R_final, B_final, f"{paires_moy:.1f}"
                ])
    print(f"\nResultats sauves : {fichier}")


def main():
    # ========================================
    # PARAMETRES FIXES
    # ========================================
    SEED_BASE = 42
    N = 100  # Population de reference pour comparaison
    M = 5
    NB_GRAINES = 30
    MAX_TOURS = 500

    # Grille : 10x10 = 100 agents (comparable a N=100)
    GRID_SIZE = 10

    print("=" * 60)
    print("ETAPE 3D : MODIFICATION VOISINAGE/GRILLE (Personne B)")
    print("=" * 60)
    print(f"Grille: {GRID_SIZE}x{GRID_SIZE} = {GRID_SIZE*GRID_SIZE} agents")
    print(f"Memoire: M={M}, Graines: {NB_GRAINES}, Tours max: {MAX_TOURS}")
    print(f"Regle: ImitateBest")
    print()

    # ========================================
    # PREDICTION (ECRITE AVANT EXECUTION)
    # ========================================
    print("\n[PREDICTION (ecrite AVANT execution)] :")
    print("-" * 40)
    print("Structure spatiale (grille) vs paires aleatoires globales :")
    print()
    print("Von Neumann (4 voisins) :")
    print("  -> Convergence PLUS LENTE : diffusion locale seulement,")
    print("     pas de melange global -> domaines de couleur se forment")
    print("  -> Fiabilite : Peut creer des 'bulles' stables de couleurs")
    print("     differentes -> convergence partielle possible")
    print("  -> Frontieres entre domaines -> coexistence longue duree")
    print()
    print("Moore (8 voisins) :")
    print("  -> Plus de connexions -> convergence PLUS RAPIDE que Von Neumann")
    print("  -> Mais encore plus lent que paires aleatoires globales")
    print("  -> Melange local plus efficace")
    print()
    print("Comparaison avec paires aleatoires (Etape 1) :")
    print("  -> Paires aleatoires = melange global = convergence rapide")
    print("  -> Grille = diffusion locale = convergence lente, domaines")
    print()

    # ========================================
    # EXPERIENCES
    # ========================================

    configurations = [
        ('aleatoire_global', None, 'von_neumann'),  # Reference : paires aleatoires
        ('grille_von_neumann', GRID_SIZE, 'von_neumann'),
        ('grille_moore', GRID_SIZE, 'moore'),
    ]

    tous_resultats = {}

    for config_name, grid_size, voisinage in configurations:
        print(f"\n{'='*20} CONFIG: {config_name.upper()} {'='*20}")

        if config_name == 'aleatoire_global':
            # Reference : paires aleatoires globales (Etape 1)
            from src.core.pairing import creer_population, simulation
            resultats_config = []
            for g in range(NB_GRAINES):
                seed = SEED_BASE + g * 100
                agents = creer_population(N, M, imitate_best, seed=seed)
                res = simulation(agents, max_tours=MAX_TOURS, seed=seed)
                res['seed'] = seed
                # Ajouter paires_jouees pour compatibilite
                for h in res['historique']:
                    h['paires_jouees'] = N // 2
                resultats_config.append(res)
        else:
            # Grille
            resultats_config = simulation_grille_multiples_graines(
                grid_size=grid_size,
                M=M,
                regle=imitate_best,
                nb_graines=NB_GRAINES,
                max_tours=MAX_TOURS,
                voisinage=voisinage
            )

        tous_resultats[config_name] = resultats_config

        # Stats
        convergences = [r for r in resultats_config if r['converge']]
        nb_conv = len(convergences)
        taux = nb_conv / NB_GRAINES * 100
        if convergences:
            tours_moy = sum(r['tours'] for r in convergences) / nb_conv
        else:
            tours_moy = MAX_TOURS

        print(f"  Convergence: {nb_conv}/{NB_GRAINES} ({taux:.1f}%)")
        print(f"  Tours moyen: {tours_moy:.1f}")

    # Sauvegarder
    sauvegarder_csv(tous_resultats, 'outputs/etape3d_voisinage.csv')

    # ========================================
    # ANALYSE PREDICTION vs REALITE
    # ========================================
    print(f"\n{'='*60}")
    print("ANALYSE : PREDICTION vs REALITE")
    print(f"{'='*60}")

    print(f"\n{'Configuration':<25} | {'Conv.%':>6} | {'Tours moy.':>10} | {'vs Aléatoire':>15}")
    print("-" * 60)

    # Reference : aleatoire global
    ref = tous_resultats['aleatoire_global']
    ref_conv = [r for r in ref if r['converge']]
    ref_taux = len(ref_conv) / NB_GRAINES * 100
    ref_tours = sum(r['tours'] for r in ref_conv) / len(ref_conv) if ref_conv else MAX_TOURS

    print(f"{'aleatoire global (ref)':<25} | {ref_taux:>6.1f} | {ref_tours:>10.1f} | {'--':>15}")

    for config in ['grille_von_neumann', 'grille_moore']:
        res = tous_resultats[config]
        conv = [r for r in res if r['converge']]
        taux = len(conv) / NB_GRAINES * 100
        tours = sum(r['tours'] for r in conv) / len(conv) if conv else MAX_TOURS

        delta_taux = taux - ref_taux
        delta_tours = tours - ref_tours

        print(f"{config:<25} | {taux:>6.1f} | {tours:>10.1f} | "
              f"DConv:{delta_taux:+.1f}% DTours:{delta_tours:+.1f}")

    # Analyse domaines / coexistence
    print(f"\n{'='*60}")
    print("ANALYSE DES DOMAINES (non-convergence)")
    print(f"{'='*60}")

    for config in ['grille_von_neumann', 'grille_moore']:
        res = tous_resultats[config]
        non_conv = [r for r in res if not r['converge']]
        if non_conv:
            print(f"\n{config} : {len(non_conv)} non-convergences sur {NB_GRAINES}")
            # Regarder l'etat final
            for r in non_conv[:3]:  # Premiers 3 exemples
                dernier = r['historique'][-1]
                print(f"  Seed {r['seed']}: R={dernier['R']}, B={dernier['B']} "
                      f"(diff={abs(dernier['R']-dernier['B'])})")

    print(f"\n{'='*60}")
    print("CONCLUSION ETAPE 3D")
    print(f"{'='*60}")

    vn = tous_resultats['grille_von_neumann']
    vn_conv = [r for r in vn if r['converge']]
    vn_taux = len(vn_conv) / NB_GRAINES * 100
    vn_tours = sum(r['tours'] for r in vn_conv) / len(vn_conv) if vn_conv else MAX_TOURS

    moore = tous_resultats['grille_moore']
    moore_conv = [r for r in moore if r['converge']]
    moore_taux = len(moore_conv) / NB_GRAINES * 100
    moore_tours = sum(r['tours'] for r in moore_conv) / len(moore_conv) if moore_conv else MAX_TOURS

    if vn_tours > ref_tours:
        print("[OK] CONFIRME : Grille Von Neumann PLUS LENTE que paires aleatoires")
    else:
        print("[KO] INVERSE : Grille Von Neumann plus rapide (surprenant)")

    if moore_tours < vn_tours:
        print("[OK] CONFIRME : Moore PLUS RAPIDE que Von Neumann (plus de voisins)")
    else:
        print("[KO] INVERSE : Von Neumann plus rapide que Moore")

    if vn_taux < ref_taux:
        print("[OK] CONFIRME : Grille MOINS FIABLE (plus de non-convergence)")
    else:
        print("[KO] INVERSE : Grille plus fiable")

    print("\nExplication :")
    print("- Structure spatiale = diffusion locale de l'information")
    print("- Formation de domaines (clusters) de meme couleur")
    print("- Frontieres entre domaines stables -> coexistence long terme")
    print("- Von Neumann (4 voisins) : diffusion plus lente que Moore (8)")
    print("- Paires aleatoires = 'mean field' = convergence optimale rapide")

    return tous_resultats


if __name__ == "__main__":
    main()