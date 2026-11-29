"""
Matrice de gains pour le jeu du T-shirt (Partie 2).

Règles du jeu :
- Chaque agent a un t-shirt ROUGE (R) ou BLEU (B)
- À chaque tour, on forme des paires aléatoires
- Gain = 1 si les couleurs sont identiques, 0 sinon
- But : convergence vers une seule couleur pour toute la population
"""

# Couleurs possibles
R = "R"  # Rouge
B = "B"  # Bleu

# Matrice de gains symétrique : gain[couleur_i][couleur_j] = (gain_i, gain_j)
# Gain = 1 si même couleur, 0 sinon
GAINS = {
    R: {R: (1, 1), B: (0, 0)},
    B: {R: (0, 0), B: (1, 1)},
}


def gain(couleur_i, couleur_j):
    """Retourne les gains pour une paire de couleurs (gain_i, gain_j)."""
    return GAINS[couleur_i][couleur_j]


def est_coordination():
    """Vérifie que c'est un jeu de coordination (gain max quand même choix)."""
    # R,R et B,B donnent 1 ; R,B et B,R donnent 0
    return GAINS[R][R][0] == 1 and GAINS[B][B][0] == 1 and GAINS[R][B][0] == 0


if __name__ == "__main__":
    print("Matrice de gains (Jeu du T-shirt) :")
    for c_i in (R, B):
        for c_j in (R, B):
            g_i, g_j = gain(c_i, c_j)
            print(f"  ({c_i}, {c_j}) -> ({g_i}, {g_j})")
    print(f"\nEst un jeu de coordination valide : {est_coordination()}")