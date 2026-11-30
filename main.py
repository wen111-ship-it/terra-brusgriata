#debut
import matplotlib.pyplot as plt
import numpy as np
import pytest as pt

from affichage import COULEURS_ETATS
from foret import creer_foret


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


if __name__ == "__main__":
    afficher_comparaison_densites()
