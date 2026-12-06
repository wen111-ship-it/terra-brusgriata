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