import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

COULEURS = ["sandybrown", "forestgreen", "orangered", "dimgray"]
NOMS_ETATS = ["Vide", "Arbre", "Feu", "Cendre"]
COULEURS_ETATS = ListedColormap(COULEURS)


def afficher(grille, titre=""):
    """Affiche la grille avec une couleur fixe pour chacun de ses états."""
    plt.imshow(grille, cmap=COULEURS_ETATS, vmin=0, vmax=3)
    plt.title(titre)
    plt.legend(
        handles=[
            Patch(facecolor=couleur, label=nom)
            for couleur, nom in zip(COULEURS, NOMS_ETATS)
        ]
    )
    plt.show()