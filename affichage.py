from matplotlib.animation import FuncAnimation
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


def animer(historique):
    """Affiche l'historique sous forme d'animation et renvoie l'animation."""
    if not historique:
        raise ValueError("L'historique doit contenir au moins une grille.")

    figure, axe = plt.subplots()
    image = axe.imshow(
        historique[0],
        cmap=COULEURS_ETATS,
        vmin=0,
        vmax=3,
        animated=True,
    )
    axe.axis("off")

    def mettre_a_jour(indice):
        image.set_data(historique[indice])
        axe.set_title("Tour {}".format(indice))
        return (image,)

    animation = FuncAnimation(
        figure,
        mettre_a_jour,
        frames=len(historique),
        interval=100,
        blit=True,
    )
    plt.show()
    return animation


def afficher_humidite(grille, humidite):
    """Affiche la forêt et sa carte d'humidité avec une échelle continue."""
    if grille.shape != humidite.shape:
        raise ValueError("La grille et l'humidité doivent avoir la même forme.")

    figure, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].imshow(grille, cmap=COULEURS_ETATS, vmin=0, vmax=3)
    axes[0].set_title("Forêt")
    image_humidite = axes[1].imshow(
        humidite, cmap="Blues", vmin=0, vmax=1
    )
    axes[1].set_title("Humidité")
    figure.colorbar(image_humidite, ax=axes[1], label="Humidité")
    figure.tight_layout()
    plt.show()
    return figure, axes