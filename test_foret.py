import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pytest

from affichage import animer, afficher, afficher_humidite
from experiences import (
    bilan,
    comparer_tailles_grille,
    comparer_graines,
    experience,
    experience_riviere,
    mesurer_temps_experience,
    tracer_transition_densite,
)
from foret import (
    ARBRE,
    CENDRE,
    FEU,
    VIDE,
    allumer_bord_gauche,
    compter,
    creer_foret,
    creer_etat,
    etape_deterministe,
    etape,
    facteur_vent,
    probabilite_inflammation,
    humidite_aleatoire,
    humidite_riviere,
    humidite_uniforme,
    simuler,
    simuler_deterministe,
    simuler_vent_variable,
    vent_depuis_angle,
    voisins,
)
from main import (
    afficher_comparaison_densites,
    comparer_formes_feu_vent,
    comparer_probabilites_propagation,
)


def test_compter_renvoie_le_nombre_de_cases_par_etat():
    grille = np.array([[VIDE, ARBRE], [FEU, CENDRE], [ARBRE, VIDE]])

    assert compter(grille) == {
        "vide": 2,
        "arbre": 2,
        "feu": 1,
        "cendre": 1,
    }


def test_creer_foret_est_reproductible_et_respecte_la_forme():
    premiere = creer_foret(8, 5, 0.4, np.random.default_rng(42))
    seconde = creer_foret(8, 5, 0.4, np.random.default_rng(42))

    assert premiere.shape == (8, 5)
    assert np.array_equal(premiere, seconde)
    assert np.all((premiere == VIDE) | (premiere == ARBRE))


def test_creer_foret_gere_les_densites_extremes():
    vide = creer_foret(2, 3, 0, np.random.default_rng(0))
    pleine = creer_foret(2, 3, 1, np.random.default_rng(0))

    assert np.all(vide == VIDE)
    assert np.all(pleine == ARBRE)


def test_afficher_garde_la_meme_echelle_sans_arbre(monkeypatch):
    monkeypatch.setattr(plt, "show", lambda: None)
    grille = np.full((2, 2), VIDE)

    afficher(grille, "Sans arbres")

    image = plt.gca().images[-1]
    assert image.norm.vmin == 0
    assert image.norm.vmax == 3
    assert image.get_cmap().N == 4
    assert plt.gca().get_title() == "Sans arbres"
    assert [texte.get_text() for texte in plt.gca().get_legend().get_texts()] == [
        "Vide",
        "Arbre",
        "Feu",
        "Cendre",
    ]
    plt.close()


def test_animer_cree_une_animation_pour_chaque_grille(monkeypatch):
    monkeypatch.setattr(plt, "show", lambda: None)
    historique = [np.zeros((2, 2)), np.ones((2, 2))]

    animation = animer(historique)

    assert list(animation.new_frame_seq()) == [0, 1]
    plt.close("all")


def test_animer_refuse_un_historique_vide():
    with pytest.raises(ValueError, match="au moins une grille"):
        animer([])


def test_afficher_humidite_utilise_blues_et_une_barre_de_couleur(monkeypatch):
    monkeypatch.setattr(plt, "show", lambda: None)
    grille = np.array([[VIDE, ARBRE], [FEU, CENDRE]])
    humidite = np.array([[0.0, 0.25], [0.75, 1.0]])

    figure, axes = afficher_humidite(grille, humidite)

    image = axes[1].images[0]
    assert image.get_cmap().name == "Blues"
    assert image.norm.vmin == 0
    assert image.norm.vmax == 1
    assert len(figure.axes) == 3
    plt.close(figure)


def test_afficher_humidite_refuse_les_formes_differentes():
    with pytest.raises(ValueError, match="même forme"):
        afficher_humidite(np.zeros((2, 2)), np.zeros((3, 3)))


def test_afficher_comparaison_densites_utilise_trois_grilles_identiques_en_graine(
    monkeypatch,
):
    monkeypatch.setattr(plt, "show", lambda: None)

    figure, axes = afficher_comparaison_densites(graine=5)

    assert len(axes) == 3
    grilles = [axe.images[0].get_array() for axe in axes]
    assert all(grille.shape == (100, 100) for grille in grilles)
    assert np.all(grilles[0] <= grilles[1])
    assert np.all(grilles[1] <= grilles[2])
    plt.close(figure)


def test_comparer_formes_feu_vent_affiche_les_trois_forces(monkeypatch):
    monkeypatch.setattr(plt, "show", lambda: None)

    finales, figure, axes = comparer_formes_feu_vent(
        graine=5, taille=8, densite=0, p_base=0
    )

    assert len(finales) == 3
    assert len(axes) == 3
    assert [axe.get_title() for axe in axes] == [
        "Force du vent : 0.0",
        "Force du vent : 0.5",
        "Force du vent : 1.0",
    ]
    assert all(grille[4, 4] == CENDRE for grille in finales)
    plt.close(figure)


def test_comparer_probabilites_utilise_la_meme_foret(monkeypatch):
    monkeypatch.setattr(plt, "show", lambda: None)

    historiques, figure, axes = comparer_probabilites_propagation(
        graine=5, taille=8, densite=0.7
    )

    assert set(historiques) == {0.3, 0.6, 1.0}
    assert len(axes) == 3
    assert all(
        historique[0].shape == (8, 8)
        for historique in historiques.values()
    )
    assert all(
        np.array_equal(
            historiques[0.3][0],
            historiques[p_base][0],
        )
        for p_base in (0.6, 1.0)
    )
    plt.close(figure)


def test_voisins_retourne_uniquement_les_cases_dans_les_limites():
    assert voisins(0, 0, 3, 3) == [(1, 0), (0, 1)]
    assert voisins(1, 1, 3, 3) == [(0, 1), (2, 1), (1, 0), (1, 2)]


def test_etape_deterministe_met_a_jour_simultanement_et_ne_modifie_pas_source():
    grille = np.array([[FEU, ARBRE, ARBRE, VIDE]])

    nouvelle = etape_deterministe(grille)

    assert np.array_equal(nouvelle, [[CENDRE, FEU, ARBRE, VIDE]])
    assert np.array_equal(grille, [[FEU, ARBRE, ARBRE, VIDE]])
    assert nouvelle is not grille


def test_simuler_deterministe_brule_seulement_les_arbres_connectes():
    grille = np.array([[FEU, ARBRE, ARBRE, VIDE, ARBRE]])

    finale, tours = simuler_deterministe(grille)

    assert np.array_equal(finale, [[CENDRE, CENDRE, CENDRE, VIDE, ARBRE]])
    assert tours == 3
    assert np.array_equal(grille, [[FEU, ARBRE, ARBRE, VIDE, ARBRE]])


def test_probabilite_inflammation_combine_les_essais_independants():
    assert probabilite_inflammation(0.6, 0) == 0
    assert probabilite_inflammation(0.6, 2) == pytest.approx(0.84)


def test_facteur_vent_selon_l_alignement():
    vent = (0, 1)

    assert facteur_vent((0, 1), vent, 0.5) == pytest.approx(1.5)
    assert facteur_vent((1, 0), vent, 0.5) == pytest.approx(1.0)
    assert facteur_vent((0, -1), vent, 0.5) == pytest.approx(0.5)
    assert facteur_vent((0, -1), vent, 1) == pytest.approx(0.0)


def test_vent_depuis_angle_respecte_l_axe_vertical_inverse():
    assert vent_depuis_angle(0) == pytest.approx((0, 1))
    assert vent_depuis_angle(90) == pytest.approx((-1, 0))
    assert vent_depuis_angle(180) == pytest.approx((0, -1))
    assert vent_depuis_angle(270) == pytest.approx((1, 0))


def test_vent_maximal_empeche_le_feu_de_progresser_contre_le_vent():
    grille = np.array([[VIDE, VIDE, VIDE], [ARBRE, FEU, VIDE], [VIDE, VIDE, VIDE]])
    etat = creer_etat(grille)
    etat["vent"] = (0, 1)
    etat["force_vent"] = 1

    etape(etat, np.random.default_rng(0), p_base=1)

    assert etat["grille"][1, 0] == ARBRE
    assert etat["grille"][1, 1] == CENDRE


def test_creer_etat_utilise_les_valeurs_neutres():
    grille = np.array([[FEU, ARBRE]])

    etat = creer_etat(grille)

    assert etat["grille"] is grille
    assert np.array_equal(etat["humidite"], np.zeros((1, 2)))
    assert etat["vent"] == (0.0, 0.0)
    assert etat["force_vent"] == 0.0
    assert etat["tour"] == 0


def test_etape_probabiliste_met_a_jour_le_feu_sans_modifier_ancienne_grille():
    grille = np.array([[VIDE, ARBRE, VIDE], [ARBRE, FEU, ARBRE], [VIDE, ARBRE, VIDE]])
    ancienne = grille.copy()
    etat = creer_etat(grille)

    etape(etat, np.random.default_rng(0), p_base=1)

    assert np.array_equal(
        etat["grille"],
        [[VIDE, FEU, VIDE], [FEU, CENDRE, FEU], [VIDE, FEU, VIDE]],
    )
    assert np.array_equal(grille, ancienne)
    assert etat["tour"] == 1


def test_humidite_nulle_garde_la_propagation_du_modele_precedent():
    grille = np.array([[VIDE, ARBRE, VIDE], [ARBRE, FEU, ARBRE], [VIDE, ARBRE, VIDE]])
    etat = creer_etat(grille)

    etape(etat, np.random.default_rng(0), p_base=1)

    assert np.array_equal(
        etat["grille"],
        [[VIDE, FEU, VIDE], [FEU, CENDRE, FEU], [VIDE, FEU, VIDE]],
    )


def test_humidite_maximale_empeche_l_inflammation():
    grille = np.array([[ARBRE, ARBRE, ARBRE], [ARBRE, FEU, ARBRE], [ARBRE, ARBRE, ARBRE]])
    etat = creer_etat(grille)
    etat["humidite"][:] = 1

    etape(etat, np.random.default_rng(0), p_base=1)

    assert np.count_nonzero(etat["grille"] == FEU) == 0
    assert np.count_nonzero(etat["grille"] == ARBRE) == 8
    assert etat["grille"][1, 1] == CENDRE


def test_generateurs_humidite_creent_des_cartes_valides():
    uniforme = humidite_uniforme((2, 3), 0.4)
    aleatoire = humidite_aleatoire((2, 3), 0.7, np.random.default_rng(12))
    riviere = humidite_riviere((2, 5), colonne=2, largeur_zone=2)

    assert uniforme.shape == (2, 3)
    assert np.all(uniforme == 0.4)
    assert aleatoire.shape == (2, 3)
    assert np.all((aleatoire >= 0) & (aleatoire <= 0.7))
    assert np.allclose(
        riviere, [[0, 0.4, 0.8, 0.4, 0], [0, 0.4, 0.8, 0.4, 0]]
    )


def test_generateurs_humidite_refusent_des_parametres_invalides():
    with pytest.raises(ValueError):
        humidite_uniforme((2, 2), 1.1)
    with pytest.raises(ValueError):
        humidite_aleatoire((2, 2), -0.1, np.random.default_rng(0))
    with pytest.raises(ValueError):
        humidite_riviere((2, 2), colonne=2, largeur_zone=1)


def test_simuler_conserve_une_copie_de_chaque_tour_et_respecte_la_limite():
    grille = np.array([[FEU, ARBRE, ARBRE]])
    etat = creer_etat(grille)

    historique = simuler(etat, np.random.default_rng(0), p_base=1, max_tours=1)

    assert len(historique) == 2
    assert np.array_equal(historique[0], [[FEU, ARBRE, ARBRE]])
    assert np.array_equal(historique[1], [[CENDRE, FEU, ARBRE]])
    assert not np.shares_memory(historique[0], historique[1])


def test_simuler_vent_variable_met_a_jour_le_vent_a_chaque_tour():
    etat = creer_etat(np.array([[FEU, ARBRE, ARBRE]]))
    etat["force_vent"] = 1
    tours_appeles = []

    def vent_au_tour(tour):
        tours_appeles.append(tour)
        return (0, 1) if tour == 0 else (0, -1)

    historique = simuler_vent_variable(
        etat, np.random.default_rng(0), vent_au_tour, p_base=1
    )

    assert tours_appeles == [0, 1]
    assert etat["vent"] == (0, -1)
    assert np.array_equal(historique[-1], [[CENDRE, CENDRE, ARBRE]])


def test_comparer_graines_reutilise_la_foret_et_est_reproductible():
    resultat = comparer_graines(
        hauteur=6,
        largeur=5,
        densite=0.8,
        graine_foret=17,
        graine_propagation=29,
        n_simulations=3,
        p_base=0.7,
    )

    assert resultat["foret"].shape == (6, 5)
    assert len(resultat["historiques"]) == 3
    assert len(set(resultat["graines_propagation"])) == 3
    assert resultat["reproductible"]
    assert len(resultat["comptages_finaux"]) == 3


def test_comparer_graines_refuse_zero_simulation():
    with pytest.raises(ValueError, match="n_simulations"):
        comparer_graines(n_simulations=0)


def test_experience_riviere_renvoie_les_taux_d_arret():
    resultat = experience_riviere(
        [1, 2],
        n_repetitions=2,
        hauteur=8,
        largeur=8,
        densite=0.8,
        graine=9,
    )

    assert set(resultat["taux_arret"]) == {1, 2}
    assert all(0 <= taux <= 1 for taux in resultat["taux_arret"].values())
    assert resultat["largeurs_arret_majoritaire"] == [
        zone for zone, taux in resultat["taux_arret"].items() if taux > 0.5
    ]


def test_bilan_mesure_proportion_duree_et_pic_de_feu():
    historique = [
        np.array([[FEU, ARBRE, ARBRE, VIDE]]),
        np.array([[CENDRE, FEU, ARBRE, VIDE]]),
        np.array([[CENDRE, CENDRE, FEU, VIDE]]),
        np.array([[CENDRE, CENDRE, CENDRE, VIDE]]),
    ]

    resultat = bilan(historique)

    assert resultat == {
        "proportion_brulee": 1.0,
        "duree_tours": 3,
        "feu_maximal": 1,
    }


def test_bilan_retourne_zero_si_la_foret_initiale_est_vide():
    assert bilan([np.full((2, 2), VIDE)]) == {
        "proportion_brulee": 0.0,
        "duree_tours": 0,
        "feu_maximal": 0,
    }


def test_bilan_refuse_un_historique_vide():
    with pytest.raises(ValueError, match="au moins une grille"):
        bilan([])


def test_cendre_ne_redevient_jamais_feu_ni_arbre():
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


def test_historique_est_identique_pour_la_meme_graine():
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


def test_nombre_total_de_cases_reste_constant_a_chaque_tour():
    etat = creer_etat(np.array([[FEU, ARBRE, ARBRE], [ARBRE, VIDE, ARBRE]]))
    historique = simuler(etat, np.random.default_rng(4), p_base=0.7)
    nombre_cases = historique[0].size

    assert all(grille.size == nombre_cases for grille in historique)
    assert all(
        sum(compter(grille).values()) == nombre_cases for grille in historique
    )


def test_foret_vide_sans_feu_ne_fait_aucun_tour():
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


def test_experience_est_reproductible_et_renvoie_moyenne_et_ecart_type():
    resultat = experience(
        densite=0.6,
        n_repetitions=3,
        graine=23,
        hauteur=8,
        largeur=8,
    )
    resultat_repetee = experience(
        densite=0.6,
        n_repetitions=3,
        graine=23,
        hauteur=8,
        largeur=8,
    )

    assert resultat == resultat_repetee
    assert 0 <= resultat[0] <= 1
    assert resultat[1] >= 0


def test_experience_refuse_zero_repetitions():
    with pytest.raises(ValueError, match="n_repetitions"):
        experience(0.6, 0, 0)


def test_transition_densite_trace_les_donnees_avec_erreurs(monkeypatch):
    monkeypatch.setattr(plt, "show", lambda: None)

    densites, moyennes, ecarts, figure, axe = tracer_transition_densite(
        densites=[0, 0.5, 1],
        n_repetitions=30,
        graine=12,
        taille=6,
    )

    assert np.array_equal(densites, [0, 0.5, 1])
    assert len(moyennes) == len(ecarts) == 3
    assert np.all((moyennes >= 0) & (moyennes <= 1))
    assert len(axe.containers) == 1
    plt.close(figure)


def test_transition_densite_impose_trente_repetitions():
    with pytest.raises(ValueError, match="au moins 30"):
        tracer_transition_densite(densites=[0.5], n_repetitions=29)


def test_comparer_tailles_grille_trace_une_courbe_par_taille(monkeypatch):
    monkeypatch.setattr(plt, "show", lambda: None)

    densites, resultats, figure, axe = comparer_tailles_grille(
        tailles=(3, 4),
        densites=[0, 1],
        n_repetitions=30,
        graine=7,
    )

    assert np.array_equal(densites, [0, 1])
    assert set(resultats) == {3, 4}
    assert all(len(valeurs["moyennes"]) == 2 for valeurs in resultats.values())
    assert len(axe.containers) == 2
    plt.close(figure)


def test_mesurer_temps_experience_renvoie_duree_et_statistiques(monkeypatch):
    horodatages = iter((10.0, 10.25))
    monkeypatch.setattr("experiences.time.perf_counter", lambda: next(horodatages))

    resultat = mesurer_temps_experience(
        densite=0.5,
        n_repetitions=1,
        graine=4,
        hauteur=4,
        largeur=4,
    )

    assert resultat["duree_secondes"] == pytest.approx(0.25)
    assert 0 <= resultat["moyenne"] <= 1
    assert resultat["ecart_type"] >= 0