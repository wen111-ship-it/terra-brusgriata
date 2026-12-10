from matplotlib.animation import FuncAnimation
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from matplotlib.widgets import Button
import numpy as np

from foret import CENDRE, FEU, NOMS_TYPES

COULEURS = ["sandybrown", "forestgreen", "orangered", "dimgray"]
NOMS_ETATS = ["Vide", "Arbre", "Feu", "Cendre"]
COULEURS_ETATS = ListedColormap(COULEURS)
INTERVALLE_ANIMATION = 50
COULEURS_TYPES = np.array(
    [
        [0.23, 0.48, 0.84],
        [0.62, 0.62, 0.62],
        [0.33, 0.33, 0.33],
        [0.79, 0.84, 0.49],
        [0.48, 0.60, 0.23],
        [0.12, 0.42, 0.18],
        [0.85, 0.33, 0.31],
    ]
)
COULEUR_FEU = np.array([1.0, 0.48, 0.0])
COULEUR_CENDRE = np.array([0.15, 0.15, 0.15])


def _ajouter_controles_animation(figure, animation):
    figure.subplots_adjust(bottom=0.2)
    axe_pause = figure.add_axes([0.19, 0.04, 0.14, 0.08])
    bouton_pause = Button(axe_pause, "Pause")
    pause = {"active": False}

    def basculer_pause(_):
        if pause["active"]:
            animation.event_source.start()
            bouton_pause.label.set_text("Pause")
        else:
            animation.event_source.stop()
            bouton_pause.label.set_text("Reprendre")
        pause["active"] = not pause["active"]
        figure.canvas.draw_idle()

    bouton_pause.on_clicked(basculer_pause)
    figure._animation_controls = (bouton_pause,)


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
    titre = axe.set_title("Tour 0")

    def mettre_a_jour(indice):
        image.set_data(historique[indice])
        titre.set_text("Tour {}".format(indice))
        return image, titre

    animation = FuncAnimation(
        figure,
        mettre_a_jour,
        frames=len(historique),
        interval=INTERVALLE_ANIMATION,
        blit=True,
        repeat=False,
    )
    _ajouter_controles_animation(figure, animation)
    plt.show()
    return animation


def animer_comparaison(historiques, titres):
    """Anime plusieurs historiques côte à côte sur la même échelle de temps."""
    if not historiques or any(not historique for historique in historiques):
        raise ValueError("Chaque historique doit contenir au moins une grille.")
    if len(historiques) != len(titres):
        raise ValueError("Il faut un titre par historique.")

    forme = historiques[0][0].shape
    if any(
        grille.shape != forme
        for historique in historiques
        for grille in historique
    ):
        raise ValueError("Toutes les grilles doivent avoir la même forme.")

    figure, axes = plt.subplots(
        1, len(historiques), figsize=(4 * len(historiques), 4), squeeze=False
    )
    images = []
    textes = []
    for axe, historique, titre in zip(axes[0], historiques, titres):
        images.append(
            axe.imshow(
                historique[0],
                cmap=COULEURS_ETATS,
                vmin=0,
                vmax=3,
                animated=True,
            )
        )
        axe.axis("off")
        textes.append(axe.set_title("{} — Tour 0".format(titre)))

    def mettre_a_jour(indice):
        for image, texte, historique, titre in zip(
            images, textes, historiques, titres
        ):
            tour = min(indice, len(historique) - 1)
            image.set_data(historique[tour])
            texte.set_text("{} — Tour {}".format(titre, tour))
        return tuple(images + textes)

    animation = FuncAnimation(
        figure,
        mettre_a_jour,
        frames=max(len(historique) for historique in historiques),
        interval=INTERVALLE_ANIMATION,
        blit=True,
        repeat=False,
    )
    figure.tight_layout()
    _ajouter_controles_animation(figure, animation)
    plt.show()
    return animation


def afficher_modes(
    grilles_normales,
    titres_normaux,
    generer_historiques_feu,
    titres_feu,
    afficher_courbe=None,
):
    """Affiche les cartes normales et permet de basculer vers les feux animés."""
    if not grilles_normales:
        raise ValueError("Il faut au moins une grille normale.")
    if len(grilles_normales) != len(titres_normaux):
        raise ValueError("Il faut un titre par grille normale.")
    if len(titres_feu) != len(grilles_normales):
        raise ValueError("Il faut un titre de feu par grille.")

    forme_normale = grilles_normales[0].shape
    if any(grille.shape != forme_normale for grille in grilles_normales):
        raise ValueError("Toutes les grilles normales doivent avoir la même forme.")

    figure, axes = plt.subplots(
        1, len(grilles_normales), figsize=(12, 4), squeeze=False
    )
    axes = axes[0]
    images = []
    textes = []
    for axe, grille, titre in zip(axes, grilles_normales, titres_normaux):
        images.append(
            axe.imshow(grille, cmap=COULEURS_ETATS, vmin=0, vmax=3)
        )
        axe.axis("off")
        textes.append(axe.set_title(titre))

    figure.subplots_adjust(bottom=0.2)
    bouton_mode = Button(figure.add_axes([0.06, 0.04, 0.17, 0.08]), "Mode feu")
    bouton_pause = Button(figure.add_axes([0.26, 0.04, 0.14, 0.08]), "Pause")
    bouton_courbe = None
    if afficher_courbe is not None:
        bouton_courbe = Button(
            figure.add_axes([0.43, 0.04, 0.22, 0.08]), "Courbe 7.3 / 7.4"
        )
    etat = {
        "mode": "normal",
        "historiques": None,
        "animation": None,
        "pause": False,
    }

    def mettre_grille(axe, image, grille):
        hauteur, largeur = grille.shape
        image.set_data(grille)
        image.set_extent((-0.5, largeur - 0.5, hauteur - 0.5, -0.5))
        axe.set_xlim(-0.5, largeur - 0.5)
        axe.set_ylim(hauteur - 0.5, -0.5)

    def mettre_a_jour(indice):
        for axe, image, texte, historique, titre in zip(
            axes, images, textes, etat["historiques"], titres_feu
        ):
            tour = min(indice, len(historique) - 1)
            mettre_grille(axe, image, historique[tour])
            texte.set_text("{} — Tour {}".format(titre, tour))
        return tuple(images + textes)

    def basculer_mode(_):
        if etat["mode"] == "normal":
            historiques = generer_historiques_feu()
            if not historiques or any(not historique for historique in historiques):
                raise ValueError("Chaque historique de feu doit être non vide.")
            if len(historiques) != len(grilles_normales):
                raise ValueError("Il faut un historique de feu par grille.")
            forme_feu = historiques[0][0].shape
            if any(
                grille.shape != forme_feu
                for historique in historiques
                for grille in historique
            ):
                raise ValueError("Toutes les grilles de feu doivent avoir la même forme.")

            etat["historiques"] = historiques
            etat["mode"] = "feu"
            bouton_mode.label.set_text("Mode normal")
            for axe, image, historique in zip(axes, images, historiques):
                mettre_grille(axe, image, historique[0])
            etat["animation"] = FuncAnimation(
                figure,
                mettre_a_jour,
                frames=max(len(historique) for historique in historiques),
                interval=INTERVALLE_ANIMATION,
                blit=False,
                repeat=False,
            )
        else:
            if etat["animation"] is not None:
                etat["animation"].event_source.stop()
            etat["animation"] = None
            etat["historiques"] = None
            etat["mode"] = "normal"
            etat["pause"] = False
            bouton_mode.label.set_text("Mode feu")
            bouton_pause.label.set_text("Pause")
            for axe, image, grille, texte, titre in zip(
                axes, images, grilles_normales, textes, titres_normaux
            ):
                image.set_animated(False)
                mettre_grille(axe, image, grille)
                texte.set_text(titre)
        figure.canvas.draw_idle()

    def basculer_pause(_):
        animation = etat["animation"]
        if animation is None:
            return
        if etat["pause"]:
            animation.event_source.start()
            bouton_pause.label.set_text("Pause")
        else:
            animation.event_source.stop()
            bouton_pause.label.set_text("Reprendre")
        etat["pause"] = not etat["pause"]
        figure.canvas.draw_idle()

    bouton_mode.on_clicked(basculer_mode)
    bouton_pause.on_clicked(basculer_pause)
    controles = [bouton_mode, bouton_pause]
    if bouton_courbe is not None:
        bouton_courbe.on_clicked(lambda _: afficher_courbe())
        controles.append(bouton_courbe)
    figure._mode_controls = tuple(controles)
    figure._mode_state = etat
    plt.show()
    return figure, axes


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


def afficher_relief(altitude, titre="Relief"):
    """Affiche une altitude en mètres avec une palette, des courbes et une barre de couleur."""
    altitude = np.asarray(altitude, dtype=float)
    figure, axe = plt.subplots()
    image = axe.imshow(altitude, cmap="terrain")
    axe.contour(altitude, colors="black", linewidths=0.5)
    axe.set_title(titre)
    axe.axis("off")
    figure.colorbar(image, ax=axe, label="Altitude (m)")
    figure.tight_layout()
    plt.show()
    return figure, axe


def image_terrain(grille, vegetation):
    """Renvoie l'image RVB du terrain et de son état actuel."""
    grille = np.asarray(grille)
    vegetation = np.asarray(vegetation)
    if grille.shape != vegetation.shape:
        raise ValueError("La grille et la végétation doivent avoir la même forme.")

    image = COULEURS_TYPES[vegetation].copy()
    image[grille == FEU] = COULEUR_FEU
    image[grille == CENDRE] = COULEUR_CENDRE
    return image


def legende_terrain(ax):
    """Ajoute à droite de la carte la légende du terrain et des états."""
    etiquettes = [
        Patch(facecolor=COULEURS_TYPES[type_], label=NOMS_TYPES[type_])
        for type_ in range(len(COULEURS_TYPES))
    ]
    etiquettes.extend(
        [
            Patch(facecolor=COULEUR_FEU, label="Feu"),
            Patch(facecolor=COULEUR_CENDRE, label="Cendre"),
        ]
    )
    return ax.legend(
        handles=etiquettes,
        bbox_to_anchor=(1.05, 1),
        loc="upper left",
    )


def dessiner_terrain(ax, grille, vegetation, titre="", altitude=None):
    """Affiche le terrain sur un axe et ajoute éventuellement les courbes de niveau."""
    image = ax.imshow(image_terrain(grille, vegetation))
    if altitude is not None:
        altitude = np.asarray(altitude, dtype=float)
        if altitude.shape != np.asarray(grille).shape:
            raise ValueError("La grille et l'altitude doivent avoir la même forme.")
        ax.contour(altitude, colors="black", linewidths=0.5)
    ax.set_title(titre)
    ax.axis("off")
    return image


def animer_terrain(historique, vegetation, intervalle=50, altitude=None):
    """Anime l'évolution d'un feu sur une carte de végétation fixe."""
    if not historique:
        raise ValueError("L'historique doit contenir au moins une grille.")

    vegetation = np.asarray(vegetation)
    if any(np.shape(grille) != vegetation.shape for grille in historique):
        raise ValueError("Toutes les grilles doivent avoir la forme de la végétation.")
    if altitude is not None:
        altitude = np.asarray(altitude, dtype=float)
        if altitude.shape != vegetation.shape:
            raise ValueError("La végétation et l'altitude doivent avoir la même forme.")

    figure, axe = plt.subplots()
    image = axe.imshow(
        image_terrain(historique[0], vegetation),
        animated=True,
    )
    if altitude is not None:
        axe.contour(altitude, colors="black", linewidths=0.5)
    axe.axis("off")
    titre = axe.set_title("Tour 0")

    def mettre_a_jour(indice):
        image.set_data(image_terrain(historique[indice], vegetation))
        titre.set_text("Tour {}".format(indice))
        return image, titre

    animation = FuncAnimation(
        figure,
        mettre_a_jour,
        frames=len(historique),
        interval=intervalle,
        blit=True,
        repeat=False,
    )
    _ajouter_controles_animation(figure, animation)
    plt.show()
    return animation