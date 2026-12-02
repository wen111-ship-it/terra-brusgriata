#debut
import matplotlib.pyplot as plt
import numpy as np

from affichage import COULEURS_ETATS, afficher_modes, animer_comparaison
from experiences import tracer_transition_densite
from foret import (
    FEU,
    allumer_bord_gauche,
    creer_etat,
    creer_foret,
    simuler,
)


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


def _simuler_formes_feu_vent(graine, taille, densite, p_base):
    grille_initiale = creer_foret(
        taille, taille, densite, np.random.default_rng(graine)
    )
    forces = (0.0, 0.5, 1.0)
    historiques = []

    for force in forces:
        grille = grille_initiale.copy()
        grille[taille // 2, taille // 2] = FEU
        etat = creer_etat(grille)
        etat["vent"] = (0.0, 1.0)
        etat["force_vent"] = force
        historiques.append(
            simuler(etat, np.random.default_rng(graine + 1), p_base=p_base)
        )

    return forces, historiques


def comparer_formes_feu_vent(graine=0, taille=150, densite=0.8, p_base=0.6):
    """Affiche les zones brûlées pour trois forces de vent vers la droite."""
    forces, historiques = _simuler_formes_feu_vent(
        graine, taille, densite, p_base
    )
    figure, axes = plt.subplots(1, len(forces), figsize=(12, 4))
    finales = []

    for axe, force, historique in zip(axes, forces, historiques):
        finale = historique[-1]
        finales.append(finale)
        axe.imshow(finale, cmap=COULEURS_ETATS, vmin=0, vmax=3)
        axe.set_title("Force du vent : {}".format(force))
        axe.axis("off")

    figure.tight_layout()
    plt.show()
    return finales, figure, axes


def animer_formes_feu_vent(graine=0, taille=150, densite=0.8, p_base=0.6):
    """Anime côte à côte trois feux partis du centre sous des vents différents."""
    forces, historiques = _simuler_formes_feu_vent(
        graine, taille, densite, p_base
    )
    titres = ["Force du vent : {}".format(force) for force in forces]
    return animer_comparaison(historiques, titres)


def lancer_interface(graine=0):
    """Ouvre les cartes de densité avec un bouton pour passer au mode feu."""
    densites = (0.3, 0.6, 0.9)
    grilles = [
        creer_foret(100, 100, densite, np.random.default_rng(graine))
        for densite in densites
    ]
    titres = ["Densité : {}".format(densite) for densite in densites]

    def generer_historiques_feu():
        return _simuler_formes_feu_vent(graine, 150, 0.8, 0.6)[1]

    forces = (0.0, 0.5, 1.0)
    titres_feu = ["Force du vent : {}".format(force) for force in forces]
    return afficher_modes(
        grilles,
        titres,
        generer_historiques_feu,
        titres_feu,
        afficher_courbe=tracer_transition_densite,
    )


def comparer_probabilites_propagation(graine=0, taille=150, densite=0.7):
    """Compare les feux finaux pour p_base égal à 0,3, 0,6 et 1."""
    grille_initiale = creer_foret(
        taille, taille, densite, np.random.default_rng(graine)
    )
    probabilites = (0.3, 0.6, 1.0)
    figure, axes = plt.subplots(1, len(probabilites), figsize=(12, 4))
    historiques = {}

    for axe, p_base in zip(axes, probabilites):
        grille = grille_initiale.copy()
        allumer_bord_gauche(grille)
        etat = creer_etat(grille)
        historique = simuler(
            etat, np.random.default_rng(graine + 1), p_base=p_base
        )
        historiques[p_base] = historique
        axe.imshow(historique[-1], cmap=COULEURS_ETATS, vmin=0, vmax=3)
        axe.set_title("p_base = {}".format(p_base))
        axe.axis("off")

    figure.tight_layout()
    plt.show()
    return historiques, figure, axes


if __name__ == "__main__":
    lancer_interface()
