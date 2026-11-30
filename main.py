#debut
import matplotlib.pyplot as plt
import numpy as np
import pytest as pt

from affichage import COULEURS_ETATS
from foret import FEU, creer_etat, creer_foret, simuler


def afficher_comparaison_densites(graine=0):
    """Affiche trois forêts de densités différentes avec la même graine."""
    densites = (0.3, 0.6, 0.9)
    figure, axes = plt.subplots(1, 3, figsize=(12, 4))

    for axe, densite in zip(axes, densites):
        rng = np.random.default_rng(graine)
        grille = creer_foret(100, 100, densite, rng)
        axe.imshow(grille, cmap=COULEURS_ETATS, vmin=0, vmax=3)
        axe.set_title("Densité : {}".format(densite))
        axe.axis("off")

    figure.tight_layout()
    plt.show()
    return figure, axes


def comparer_formes_feu_vent(graine=0, taille=150, densite=0.8, p_base=0.6):
    """Affiche les zones brûlées pour trois forces de vent vers la droite."""
    grille_initiale = creer_foret(
        taille, taille, densite, np.random.default_rng(graine)
    )
    forces = (0.0, 0.5, 1.0)
    figure, axes = plt.subplots(1, len(forces), figsize=(12, 4))
    finales = []

    for axe, force in zip(axes, forces):
        grille = grille_initiale.copy()
        grille[taille // 2, taille // 2] = FEU
        etat = creer_etat(grille)
        etat["vent"] = (0.0, 1.0)
        etat["force_vent"] = force
        historique = simuler(
            etat, np.random.default_rng(graine + 1), p_base=p_base
        )
        finale = historique[-1]
        finales.append(finale)
        axe.imshow(finale, cmap=COULEURS_ETATS, vmin=0, vmax=3)
        axe.set_title("Force du vent : {}".format(force))
        axe.axis("off")

    figure.tight_layout()
    plt.show()
    return finales, figure, axes


if __name__ == "__main__":
    afficher_comparaison_densites()
