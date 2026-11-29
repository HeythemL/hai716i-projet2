"""
Étape 2 : Nouvelles règles - Partie B (Personne B).

Ajoute MinoritySeeker et compare avec les règles de l'Étape 1.
Mesure : vitesse convergence, fiabilité, explication.
"""

import sys
import os
import csv
from collections import Counter

# Ajouter le répertoire racine au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.core.runner import lancer_experience
from src.rules.base_rules import majority_rule, imitate_best
from src.rules.new_rules import minority_seeker, hysteresis_sticky


def charger_resultats_etape1(fichier):
    """Charge les résultats de l'Étape 1 depuis le CSV global."""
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
    """Sauvegarde la comparaison Étape 1 vs Étape 2."""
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


def main():
    # ========================================
    # PARAMÈTRES FIXES
    # ========================================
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

    # Charger résultats Étape 1 pour comparaison
    resultats_etape1 = charger_resultats_etape1('outputs/etape1_resultats_globaux.csv')

    # Règles Étape 1 (base seulement) : MajorityRule (A) + ImitateBest (B)
    regles_etape1 = {
        "MajorityRule": majority_rule,
        "ImitateBest": imitate_best,
    }

    # Règles Étape 2 : base + nouvelles (Hysteresis A + MinoritySeeker B)
    regles_etape2 = {
        "MajorityRule": majority_rule,
        "ImitateBest": imitate_best,
        "Hysteresis": hysteresis_sticky,
        "MinoritySeeker": minority_seeker,
    }

    print(f"Regles Etape 1 ({len(regles_etape1)}) : {list(regles_etape1.keys())}")
    print(f"Regles Etape 2 ({len(regles_etape2)}) : {list(regles_etape2.keys())}")
    print()

    # Lancer expériences Étape 2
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

    # Sauvegarder comparaison
    sauvegarder_comparaison_csv(resultats_etape1, resultats_etape2, 'outputs/etape2_comparaison.csv')

    # Analyse comparative détaillée
    print(f"\n{'='*60}")
    print("ANALYSE COMPARATIVE : VITESSE ET FIABILITE")
    print(f"{'='*60}")

    print(f"\n{'Regle':<20} | {'Etape':<6} | {'Conv.%':>6} | {'Tours moy.':>10} | {'D Tours':>8} | {'D Conv.%':>8}")
    print("-" * 75)

    for nom in sorted(set(list(regles_etape1.keys()) + list(regles_etape2.keys()))):
        # Etape 1
        if nom in resultats_etape1:
            r1 = resultats_etape1[nom]
            conv1 = [r for r in r1 if r['converge']]
            taux1 = len(conv1) / len(r1) * 100 if r1 else 0
            tours1 = sum(r['tours'] for r in conv1) / len(conv1) if conv1 else MAX_TOURS
        else:
            taux1 = tours1 = 0

        # Etape 2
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

    # Analyse spécifique MinoritySeeker
    print(f"\n{'='*60}")
    print("ANALYSE MINORITY SEEKER (Nouvelle regle B)")
    print(f"{'='*60}")

    if 'MinoritySeeker' in resultats_etape2:
        ms = resultats_etape2['MinoritySeeker']
        conv = [r for r in ms if r['converge']]
        taux = len(conv) / len(ms) * 100
        tours_moy = sum(r['tours'] for r in conv) / len(conv) if conv else MAX_TOURS

        print(f"Taux de convergence : {taux:.1f}%")
        print(f"Tours moyen (converges) : {tours_moy:.1f}")

        # Comparer avec ImitateBest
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


if __name__ == "__main__":
    main()