import numpy as np
import pytest
import matplotlib.pyplot as plt

import affichage
from affichage import (
    COULEUR_CENDRE,
    COULEUR_FEU,
    COULEURS_TYPES,
    animer_terrain,
    dessiner_terrain,
    image_terrain,
    legende_terrain,
)
from foret import (
    ARBRE,
    CENDRE,
    EAU,
    FEU,
    FORET,
    HABITATION,
    MAQUIS,
    PRAIRIE,
    ROCHE,
    ROUTE,
    VIDE,
)
from terrain import creer_etat_terrain, grille_depuis_vegetation


def test_grille_depuis_vegetation_marque_les_types_combustibles():
    vegetation = np.array(
        [[EAU, ROCHE, ROUTE], [3, MAQUIS, FORET], [HABITATION, EAU, FORET]]
    )

    grille = grille_depuis_vegetation(vegetation)

    assert np.array_equal(
        grille,
        [
            [VIDE, VIDE, VIDE],
            [ARBRE, ARBRE, ARBRE],
            [ARBRE, VIDE, ARBRE],
        ],
    )


def test_creer_etat_terrain_remplace_les_valeurs_neutres():
    vegetation = np.array([[EAU, FORET], [MAQUIS, HABITATION]])
    altitude = np.array([[0.0, 10.0], [20.0, 30.0]])

    etat = creer_etat_terrain(vegetation, altitude, 100.0)

    assert np.array_equal(etat["grille"], [[VIDE, ARBRE], [ARBRE, ARBRE]])
    assert np.array_equal(etat["vegetation"], vegetation)
    assert np.array_equal(etat["altitude"], altitude)
    assert etat["taille_case"] == 100.0


def test_image_terrain_affiche_les_types_le_feu_et_les_cendres_sans_modifier_palette():
    vegetation = np.array([[EAU, PRAIRIE, MAQUIS, FORET, HABITATION]])
    grille = np.array([[VIDE, FEU, CENDRE, ARBRE, VIDE]])
    palette_attendue = np.array(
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
    palette_initiale = COULEURS_TYPES.copy()

    image = image_terrain(grille, vegetation)

    attendue = palette_attendue[vegetation].copy()
    attendue[grille == FEU] = COULEUR_FEU
    attendue[grille == CENDRE] = COULEUR_CENDRE
    assert np.array_equal(COULEURS_TYPES, palette_attendue)
    assert np.array_equal(image, attendue)
    assert image.shape == (1, 5, 3)
    image[0, 0] = [0, 0, 0]
    assert np.array_equal(COULEURS_TYPES, palette_initiale)


def test_image_terrain_refuse_des_formes_incompatibles():
    with pytest.raises(ValueError, match="même forme"):
        image_terrain(np.zeros((2, 2)), np.zeros((2, 3)))


def test_legende_terrain_place_les_neuf_etiquettes_a_droite():
    class FauxAxe:
        def legend(self, handles, bbox_to_anchor, loc):
            self.handles = handles
            self.bbox_to_anchor = bbox_to_anchor
            self.loc = loc
            return self

    axe = FauxAxe()
    legende_terrain(axe)

    assert [handle.get_label() for handle in axe.handles] == [
        "Eau",
        "Roche",
        "Route",
        "Prairie",
        "Maquis",
        "Forêt",
        "Habitation",
        "Feu",
        "Cendre",
    ]
    assert axe.bbox_to_anchor == (1.05, 1)
    assert axe.loc == "upper left"


def test_dessiner_terrain_renvoie_l_image_affichee():
    figure, axe = plt.subplots()
    grille = np.array([[FEU, CENDRE]])
    vegetation = np.array([[FORET, MAQUIS]])

    image = dessiner_terrain(axe, grille, vegetation, titre="Terrain")

    assert image is axe.images[0]
    assert np.array_equal(
        image.get_array(), image_terrain(grille, vegetation)
    )
    assert axe.get_title() == "Terrain"
    plt.close(figure)


def test_animer_terrain_recalcule_et_affiche_les_images_des_tours(monkeypatch):
    configuration = {}

    class FauxAnimation:
        pass

    animation_attendue = FauxAnimation()

    def creer_animation(figure, fonction, frames, interval, blit, repeat):
        configuration.update(
            frames=frames,
            interval=interval,
            blit=blit,
            repeat=repeat,
        )
        fonction(1)
        configuration["figure"] = figure
        return animation_attendue

    monkeypatch.setattr(affichage, "FuncAnimation", creer_animation)
    monkeypatch.setattr(affichage, "_ajouter_controles_animation", lambda *_: None)
    monkeypatch.setattr(affichage.plt, "show", lambda: None)
    vegetation = np.array([[FORET, MAQUIS]])
    historique = [np.array([[FEU, ARBRE]]), np.array([[CENDRE, FEU]])]

    animation = animer_terrain(historique, vegetation, intervalle=75)

    assert animation is animation_attendue
    assert configuration["frames"] == 2
    assert configuration["interval"] == 75
    assert configuration["blit"] is True
    assert configuration["repeat"] is False
    axe = configuration["figure"].axes[0]
    assert np.array_equal(
        axe.images[0].get_array(), image_terrain(historique[1], vegetation)
    )
    assert axe.get_title() == "Tour 1"
    plt.close(configuration["figure"])
