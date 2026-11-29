"""
Étape 1 : Jeu de base - Partie B (Personne B).

Implémente la règle Imitate Best et lance la simulation de base.
Mesure : tours pour convergence, couleur gagnante, multi-graines.
"""

import sys
import os
import csv

# Ajouter le répertoire racine au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.core.runner import lancer_experience
from src.rules.base_rules import imitate_best
from src.rules.registry import REGLES_A, REGLES_B


def sauvegarder_csv_global(resultats, fichier):
    """Sauvegarde un résumé global en CSV."""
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


def main():
    # ========================================
    # PARAMÈTRES FIXES (reproductibilité)
    # ========================================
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
            from collections import Counter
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

    from collections import Counter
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


if __name__ == "__main__":
    main()