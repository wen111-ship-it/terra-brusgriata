import numpy as np

from foret import ARBRE, INFLAMMABILITE, VIDE, creer_etat


TABLE_INFLAMMABILITE = np.array(
    [INFLAMMABILITE[type_vegetation] for type_vegetation in range(7)],
    dtype=float,
)


def grille_depuis_vegetation(vegetation):
    """Grille initiale : ARBRE sur les cases combustibles, VIDE ailleurs."""
    vegetation = np.asarray(vegetation)
    return np.where(TABLE_INFLAMMABILITE[vegetation] > 0, ARBRE, VIDE)


def creer_etat_terrain(vegetation, altitude, taille_case):
    """État complet à partir d'une carte de végétation, d'un relief et de la taille des cases."""
    vegetation = np.asarray(vegetation)
    etat = creer_etat(grille_depuis_vegetation(vegetation))
    etat["vegetation"] = vegetation
    etat["altitude"] = altitude
    etat["taille_case"] = taille_case
    return etat


def colline(forme, ligne, colonne, hauteur, rayon):
    """Colline en cloche centrée sur (ligne, colonne)."""
    if rayon <= 0:
        raise ValueError("rayon doit être strictement positif.")

    hauteur_grille, largeur_grille = forme
    lignes = np.arange(hauteur_grille)[:, np.newaxis]
    colonnes = np.arange(largeur_grille)[np.newaxis, :]
    distance_carre = (lignes - ligne) ** 2 + (colonnes - colonne) ** 2
    return hauteur * np.exp(-distance_carre / (2 * rayon ** 2))


def relief_collines(forme, collines):
    """Somme de collines données par une liste de (ligne, colonne, hauteur, rayon)."""
    altitude = np.zeros(forme, dtype=float)
    for ligne, colonne, hauteur, rayon in collines:
        altitude += colline(forme, ligne, colonne, hauteur, rayon)
    return altitude


def plan_incline(forme, pente_degres, taille_case):
    """Terrain qui monte vers le haut de la carte avec une pente constante."""
    if taille_case <= 0:
        raise ValueError("taille_case doit être strictement positive.")

    hauteur_grille, largeur_grille = forme
    lignes = np.arange(hauteur_grille)[:, np.newaxis]
    altitude = (
        (hauteur_grille - 1 - lignes)
        * taille_case
        * np.tan(np.deg2rad(pente_degres))
    )
    return np.broadcast_to(altitude, (hauteur_grille, largeur_grille)).copy()


def lisser(altitude):
    """Remplace chaque altitude par la moyenne de sa case et de ses quatre voisines."""
    altitude = np.asarray(altitude, dtype=float)
    borde = np.pad(altitude, 1, mode="edge")
    return (
        altitude
        + borde[:-2, 1:-1]
        + borde[2:, 1:-1]
        + borde[1:-1, :-2]
        + borde[1:-1, 2:]
    ) / 5


def relief_aleatoire(forme, amplitude, n_lissages, rng):
    """Génère un relief aléatoire puis le lisse et le ramène entre 0 et amplitude."""
    if amplitude < 0:
        raise ValueError("amplitude doit être positive ou nulle.")
    if n_lissages < 0:
        raise ValueError("n_lissages doit être positif ou nul.")

    altitude = rng.random(forme)
    for _ in range(n_lissages):
        altitude = lisser(altitude)

    minimum = float(np.min(altitude))
    maximum = float(np.max(altitude))
    if np.isclose(maximum, minimum):
        return np.zeros(forme, dtype=float)
    altitude = (altitude - minimum) / (maximum - minimum)
    return altitude * amplitude