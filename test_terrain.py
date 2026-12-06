import numpy as np

from foret import ARBRE, EAU, FORET, HABITATION, MAQUIS, ROCHE, ROUTE, VIDE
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
