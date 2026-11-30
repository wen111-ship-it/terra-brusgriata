from matplotlib.animation import FuncAnimation
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from matplotlib.widgets import Button

COULEURS = ["sandybrown", "forestgreen", "orangered", "dimgray"]
NOMS_ETATS = ["Vide", "Arbre", "Feu", "Cendre"]
COULEURS_ETATS = ListedColormap(COULEURS)


def _ajouter_controles_animation(figure, animation):
    figure.subplots_adjust(bottom=0.2)
    axe_pause = figure.add_axes([0.19, 0.04, 0.14, 0.08])
    axe_normale = figure.add_axes([0.35, 0.04, 0.16, 0.08])
    axe_vitesse_x2 = figure.add_axes([0.53, 0.04, 0.11, 0.08])
    axe_vitesse_x4 = figure.add_axes([0.66, 0.04, 0.11, 0.08])
    bouton_pause = Button(axe_pause, "Pause")
    bouton_normale = Button(axe_normale, "Normale")
    bouton_vitesse_x2 = Button(axe_vitesse_x2, "x2")
    bouton_vitesse_x4 = Button(axe_vitesse_x4, "x4")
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

    def vitesse_normale(_):
        animation.event_source.interval = 250

    def vitesse_x2(_):
        animation.event_source.interval = 125

    def vitesse_x4(_):
        animation.event_source.interval = 62

    bouton_pause.on_clicked(basculer_pause)
    bouton_normale.on_clicked(vitesse_normale)
    bouton_vitesse_x2.on_clicked(vitesse_x2)
    bouton_vitesse_x4.on_clicked(vitesse_x4)
    figure._animation_controls = (
        bouton_pause,
        bouton_normale,
        bouton_vitesse_x2,
        bouton_vitesse_x4,
    )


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
        interval=250,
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
        interval=250,
        blit=True,
        repeat=False,
    )
    figure.tight_layout()
    _ajouter_controles_animation(figure, animation)
    plt.show()
    return animation


def afficher_modes(grilles_normales, titres_normaux, generer_historiques_feu, titres_feu):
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
    bouton_normale = Button(figure.add_axes([0.42, 0.04, 0.15, 0.08]), "Normale")
    bouton_x2 = Button(figure.add_axes([0.59, 0.04, 0.10, 0.08]), "x2")
    bouton_x4 = Button(figure.add_axes([0.71, 0.04, 0.10, 0.08]), "x4")
    etat = {
        "mode": "normal",
        "historiques": None,
        "animation": None,
        "pause": False,
        "intervalle": 250,
    }

    def mettre_grille(axe, image, grille):
        hauteur, largeur = grille.shape
        image.set_data(grille)
        image.set_extent((-0.5, largeur - 0.5, hauteur - 0.5, -0.5))
        axe.set_xlim(-0.5, largeur - 0.5)
        axe.set_ylim(hauteur - 0.5, -0.5)

    def changer_vitesse(intervalle):
        etat["intervalle"] = intervalle
        if etat["animation"] is not None:
            etat["animation"].event_source.interval = intervalle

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
                image.set_animated(True)
                mettre_grille(axe, image, historique[0])
            etat["animation"] = FuncAnimation(
                figure,
                mettre_a_jour,
                frames=max(len(historique) for historique in historiques),
                interval=etat["intervalle"],
                blit=True,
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
    bouton_normale.on_clicked(lambda _: changer_vitesse(250))
    bouton_x2.on_clicked(lambda _: changer_vitesse(125))
    bouton_x4.on_clicked(lambda _: changer_vitesse(62))
    figure._mode_controls = (
        bouton_mode,
        bouton_pause,
        bouton_normale,
        bouton_x2,
        bouton_x4,
    )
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