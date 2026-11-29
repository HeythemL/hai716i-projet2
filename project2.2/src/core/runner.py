"""
Boucle principale, seeds, logging CSV (Partagé A+B).
"""

import csv
import os
import sys
from .pairing import simulation, simulation_multiples_graines, creer_population
from .population import Agent


def lancer_experience(N, M, regle, nb_graines=30, max_tours=500,
                      proportion_têtus=0.0, nom_experience="experience"):
    """
    Lance une expérience complète avec plusieurs graines et sauvegarde les résultats.

    Args:
        N: Taille population
        M: Longueur mémoire
        regle: Fonction de règle de mise à jour
        nb_graines: Nombre de graines
        max_tours: Tours max
        proportion_têtus: Proportion agents têtus
        nom_experience: Nom pour les fichiers de sortie

    Returns:
        Liste de résultats par graine
    """
    print(f"\n{'='*60}")
    print(f"EXPÉRIENCE : {nom_experience}")
    print(f"{'='*60}")
    print(f"Population: N={N}, Mémoire: M={M}, Tours max: {max_tours}")
    print(f"Graines: {nb_graines}, Têtus: {proportion_têtus*100:.0f}%")
    print(f"Règle: {regle.__name__ if hasattr(regle, '__name__') else 'custom'}")

    resultats = simulation_multiples_graines(
        N=N, M=M, regle=regle,
        nb_graines=nb_graines,
        max_tours=max_tours,
        proportion_têtus=proportion_têtus
    )

    # Statistiques
    convergences = [r for r in resultats if r['converge']]
    nb_converge = len(convergences)
    taux_convergence = nb_converge / nb_graines * 100

    if convergences:
        tours_moyen = sum(r['tours'] for r in convergences) / nb_converge
        couleurs = [r['couleur_finale'] for r in convergences]
        from collections import Counter
        distrib_couleurs = Counter(couleurs)
    else:
        tours_moyen = max_tours
        distrib_couleurs = {}

    print(f"\nRésultats sur {nb_graines} graines :")
    print(f"  Convergence : {nb_converge}/{nb_graines} ({taux_convergence:.1f}%)")
    if convergences:
        print(f"  Tours moyen (convergés) : {tours_moyen:.1f}")
        print(f"  Couleurs finales : {dict(distrib_couleurs)}")
    else:
        print(f"  Aucune convergence")

    # Sauvegarder CSV
    sauvegarder_resultats_csv(resultats, nom_experience)

    return resultats


def sauvegarder_resultats_csv(resultats, nom_experience):
    """Sauvegarde les résultats détaillés en CSV."""
    os.makedirs('outputs', exist_ok=True)
    fichier = f'outputs/{nom_experience}_resultats.csv'

    with open(fichier, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['seed', 'converge', 'tours', 'couleur_finale', 'R_final', 'B_final'])
        for r in resultats:
            # Récupérer comptage final depuis historique
            if r['historique']:
                dernier = r['historique'][-1]
                R_final = dernier['R']
                B_final = dernier['B']
            else:
                R_final = B_final = 0
            writer.writerow([
                r['seed'],
                r['converge'],
                r['tours'],
                r['couleur_finale'],
                R_final,
                B_final
            ])
    print(f"  Résultats sauvés : {fichier}")


def sauvegarder_historique_csv(resultats, nom_experience):
    """Sauvegarde l'historique complet (tous les tours) en CSV."""
    os.makedirs('outputs', exist_ok=True)
    fichier = f'outputs/{nom_experience}_historique.csv'

    with open(fichier, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['seed', 'tour', 'R', 'B', 'converge'])
        for r in resultats:
            for h in r['historique']:
                writer.writerow([r['seed'], h['tour'], h['R'], h['B'], h['converge']])
    print(f"  Historique sauvé : {fichier}")


def comparer_regles(N, M, regles, nb_graines=30, max_tours=500, proportion_têtus=0.0):
    """
    Compare plusieurs règles sur les mêmes paramètres.

    Args:
        regles: dict {nom_regle: fonction_regle}

    Returns:
        dict {nom_regle: resultats}
    """
    tous_resultats = {}

    for nom, regle in regles.items():
        print(f"\n--- Test règle : {nom} ---")
        resultats = lancer_experience(
            N=N, M=M, regle=regle,
            nb_graines=nb_graines,
            max_tours=max_tours,
            proportion_têtus=proportion_têtus,
            nom_experience=f"comparaison_{nom}"
        )
        tous_resultats[nom] = resultats

    # Résumé comparatif
    print(f"\n{'='*60}")
    print("RÉSUMÉ COMPARATIF")
    print(f"{'='*60}")
    print(f"{'Règle':<20} {'Convergence':>12} {'Tours moy.':>12} {'Couleur R':>10} {'Couleur B':>10}")
    print("-" * 64)

    for nom, resultats in tous_resultats.items():
        convergences = [r for r in resultats if r['converge']]
        nb_conv = len(convergences)
        taux = nb_conv / nb_graines * 100
        if convergences:
            tours_moy = sum(r['tours'] for r in convergences) / nb_conv
            from collections import Counter
            couleurs = Counter(r['couleur_finale'] for r in convergences)
            cR = couleurs.get('R', 0)
            cB = couleurs.get('B', 0)
        else:
            tours_moy = max_tours
            cR = cB = 0
        print(f"{nom:<20} {taux:>10.1f}% {tours_moy:>12.1f} {cR:>10} {cB:>10}")

    return tous_resultats


if __name__ == "__main__":
    # Test avec une règle simple
    def regle_majority(memoire, couleur, tour):
        """Règle Majority : adopte la couleur majoritaire en mémoire."""
        if not memoire:
            return couleur
        from collections import Counter
        compte = Counter(memoire)
        return compte.most_common(1)[0][0]

    # Test rapide
    resultats = lancer_experience(
        N=100, M=5, regle=regle_majority,
        nb_graines=10, max_tours=200,
        nom_experience="test_runner"
    )