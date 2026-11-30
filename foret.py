import matplotlib.pyplot as plt
import numpy as np
import pytest as pt

VIDE = 0
ARBRE = 1
FEU = 2
CENDRE = 3

def creer_foret(hauteur, largeur, densite, rng):
    """Renvoie une grille où chaque case est ARBRE avec une probabilité densite, VIDE sinon."""
    foret = np.zeros((hauteur, largeur), dtype=int)  # Crée une grille vide
    for i in range(hauteur):
        for j in range(largeur):
            if rng.random() < densite:
                foret[i, j] = ARBRE  # Place un arbre
    return foret

def allumer(grille, ligne, colonne):
    """Met le feu à une case en modifiant la grille passée en paramètre."""
    grille[ligne, colonne] = FEU


def allumer_bord_gauche(grille):
    """Enflamme sur place tous les arbres de la première colonne."""
    for ligne in range(grille.shape[0]):
        if grille[ligne, 0] == ARBRE:
            allumer(grille, ligne, 0)


def compter(grille):
    """Renvoie le nombre de cases dans chacun des quatre états."""
    return {
        "vide": int(np.count_nonzero(grille == VIDE)),
        "arbre": int(np.count_nonzero(grille == ARBRE)),
        "feu": int(np.count_nonzero(grille == FEU)),
        "cendre": int(np.count_nonzero(grille == CENDRE)),
    }


def voisins(ligne, colonne, hauteur, largeur):
    """Renvoie les coordonnées des voisines existantes (haut, bas, gauche, droite)."""
    resultat = []
    if ligne > 0:
        resultat.append((ligne - 1, colonne))
    if ligne < hauteur - 1:
        resultat.append((ligne + 1, colonne))
    if colonne > 0:
        resultat.append((ligne, colonne - 1))
    if colonne < largeur - 1:
        resultat.append((ligne, colonne + 1))
    return resultat


if __name__ == "__main__":
    rng = np.random.default_rng()
    print(creer_foret(10, 10, 0.3, rng))