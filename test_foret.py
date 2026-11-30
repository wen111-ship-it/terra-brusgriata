import numpy as np

from foret import (
    ARBRE,
    CENDRE,
    FEU,
    VIDE,
    allumer_bord_gauche,
    compter,
    creer_etat,
    simuler,
    voisins,
)


def test_coin_a_exactement_deux_voisines():
    assert len(voisins(0, 0, 3, 3)) == 2


def test_une_cendre_ne_redevient_jamais_feu_ni_arbre():
    etat = creer_etat(np.array([[CENDRE, ARBRE, FEU]]))

    historique = simuler(etat, np.random.default_rng(1), p_base=0)

    assert np.array_equal(historique[-1], [[CENDRE, ARBRE, CENDRE]])


def test_p_base_un_brule_tous_les_arbres_connectes_et_seulement_eux():
    etat = creer_etat(np.array([[FEU, ARBRE, ARBRE, VIDE, ARBRE]]))

    historique = simuler(etat, np.random.default_rng(2), p_base=1)

    assert np.array_equal(
        historique[-1],
        [[CENDRE, CENDRE, CENDRE, VIDE, ARBRE]],
    )


def test_p_base_zero_n_enflamme_aucun_arbre():
    etat = creer_etat(np.array([[FEU, ARBRE, ARBRE]]))

    historique = simuler(etat, np.random.default_rng(3), p_base=0)

    assert np.array_equal(historique[-1], [[CENDRE, ARBRE, ARBRE]])


def test_humidite_maximale_empeche_l_inflammation():
    grille = np.array(
        [[ARBRE, ARBRE, ARBRE], [ARBRE, FEU, ARBRE], [ARBRE, ARBRE, ARBRE]]
    )
    etat = creer_etat(grille)
    etat["humidite"][:] = 1

    simuler(etat, np.random.default_rng(0), p_base=1)

    assert np.count_nonzero(etat["grille"] == FEU) == 0
    assert np.count_nonzero(etat["grille"] == ARBRE) == 8


def test_vent_maximal_bloque_la_propagation_contre_le_vent():
    grille = np.array([[VIDE, VIDE, VIDE], [ARBRE, FEU, VIDE], [VIDE, VIDE, VIDE]])
    etat = creer_etat(grille)
    etat["vent"] = (0, 1)
    etat["force_vent"] = 1

    simuler(etat, np.random.default_rng(0), p_base=1)

    assert etat["grille"][1, 0] == ARBRE


def test_meme_graine_produit_le_meme_historique():
    grille = np.array([[FEU, ARBRE, ARBRE], [ARBRE, ARBRE, VIDE]])
    premier = simuler(
        creer_etat(grille.copy()), np.random.default_rng(123), p_base=0.6
    )
    second = simuler(
        creer_etat(grille.copy()), np.random.default_rng(123), p_base=0.6
    )

    assert len(premier) == len(second)
    assert all(
        np.array_equal(grille_a, grille_b)
        for grille_a, grille_b in zip(premier, second)
    )


def test_nombre_de_cases_reste_constant_a_chaque_tour():
    etat = creer_etat(np.array([[FEU, ARBRE, ARBRE], [ARBRE, VIDE, ARBRE]]))
    historique = simuler(etat, np.random.default_rng(4), p_base=0.7)
    nombre_cases = historique[0].size

    assert all(
        sum(compter(grille).values()) == nombre_cases for grille in historique
    )


def test_foret_sans_feu_ne_fait_aucun_tour():
    etat = creer_etat(np.full((3, 4), VIDE))

    historique = simuler(etat, np.random.default_rng(5))

    assert len(historique) == 1
    assert etat["tour"] == 0
    assert np.all(historique[0] == VIDE)


def test_grille_d_une_case_allumee_s_eteint_correctement():
    grille = np.array([[ARBRE]])
    allumer_bord_gauche(grille)
    etat = creer_etat(grille)

    historique = simuler(etat, np.random.default_rng(6), p_base=1)

    assert len(historique) == 2
    assert historique[-1][0, 0] == CENDRE
    assert compter(historique[-1])["feu"] == 0
