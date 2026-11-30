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


def test_animer_formes_feu_vent_compare_trois_foyers_centraux(monkeypatch):
    import main

    scenarios = []

    def simuler_factice(etat, rng, p_base):
        scenarios.append(
            (etat["grille"].copy(), etat["vent"], etat["force_vent"])
        )
        return [etat["grille"].copy()]

    def animer_factice(historiques, titres):
        return historiques, titres

    monkeypatch.setattr(main, "simuler", simuler_factice)
    monkeypatch.setattr(main, "animer_comparaison", animer_factice)

    historiques, titres = main.animer_formes_feu_vent(
        taille=5, densite=1, p_base=0.6
    )

    assert len(historiques) == 3
    assert titres == [
        "Force du vent : 0.0",
        "Force du vent : 0.5",
        "Force du vent : 1.0",
    ]
    assert [scenario[2] for scenario in scenarios] == [0.0, 0.5, 1.0]
    assert all(scenario[1] == (0.0, 1.0) for scenario in scenarios)
    assert all(scenario[0][2, 2] == FEU for scenario in scenarios)


def test_animer_comparaison_ne_recommence_pas_et_garde_les_tours_synchronises(
    monkeypatch,
):
    import affichage

    configuration = {}

    def creer_animation(figure, fonction, frames, interval, blit, repeat):
        configuration.update(
            frames=frames,
            interval=interval,
            blit=blit,
            repeat=repeat,
        )
        fonction(frames - 1)
        return object()

    monkeypatch.setattr(affichage, "FuncAnimation", creer_animation)
    monkeypatch.setattr(affichage.plt, "show", lambda: None)

    historique_court = [np.zeros((2, 2)), np.ones((2, 2))]
    historique_long = [
        np.zeros((2, 2)),
        np.ones((2, 2)),
        np.full((2, 2), 2),
    ]
    affichage.animer_comparaison(
        [historique_court, historique_long], ["Vent faible", "Vent fort"]
    )

    assert configuration == {
        "frames": 3,
        "interval": 250,
        "blit": True,
        "repeat": False,
    }


def test_controles_animation_proposent_trois_vitesses_et_pause(monkeypatch):
    import affichage

    class FauxBouton:
        def __init__(self, axe, etiquette):
            self.etiquette = etiquette
            self.label = self
            self.rappel = None

        def on_clicked(self, rappel):
            self.rappel = rappel

        def set_text(self, texte):
            self.etiquette = texte

        def cliquer(self):
            self.rappel(None)

    class FauxTimer:
        interval = 250
        arretes = 0
        demarrages = 0

        def stop(self):
            self.arretes += 1

        def start(self):
            self.demarrages += 1

    class FausseAnimation:
        event_source = FauxTimer()

    boutons = []

    def creer_bouton(axe, etiquette):
        bouton = FauxBouton(axe, etiquette)
        boutons.append(bouton)
        return bouton

    monkeypatch.setattr(affichage, "Button", creer_bouton)
    figure = affichage.plt.figure()
    animation = FausseAnimation()
    affichage._ajouter_controles_animation(figure, animation)

    bouton_pause, bouton_normale, bouton_vitesse_x2, bouton_vitesse_x4 = boutons
    assert bouton_normale.etiquette == "Normale"
    assert bouton_vitesse_x2.etiquette == "x2"
    assert bouton_vitesse_x4.etiquette == "x4"
    bouton_pause.cliquer()
    assert animation.event_source.arretes == 1
    assert bouton_pause.etiquette == "Reprendre"

    bouton_pause.cliquer()
    assert animation.event_source.demarrages == 1
    assert bouton_pause.etiquette == "Pause"

    bouton_normale.cliquer()
    assert animation.event_source.interval == 250
    bouton_vitesse_x2.cliquer()
    assert animation.event_source.interval == 125
    bouton_vitesse_x4.cliquer()
    assert animation.event_source.interval == 62
    affichage.plt.close(figure)


def test_afficher_modes_bascule_entre_densites_et_animation_feu(monkeypatch):
    import affichage

    class FauxBouton:
        def __init__(self, axe, etiquette):
            self.etiquette = etiquette
            self.label = self
            self.rappel = None

        def on_clicked(self, rappel):
            self.rappel = rappel

        def set_text(self, texte):
            self.etiquette = texte

        def cliquer(self):
            self.rappel(None)

    class FauxTimer:
        interval = 250
        arretes = 0

        def stop(self):
            self.arretes += 1

        def start(self):
            pass

    class FausseAnimation:
        def __init__(self, figure, fonction, frames, interval, blit, repeat):
            self.event_source = FauxTimer()
            fonction(0)

    boutons = []

    def creer_bouton(axe, etiquette):
        bouton = FauxBouton(axe, etiquette)
        boutons.append(bouton)
        return bouton

    monkeypatch.setattr(affichage, "Button", creer_bouton)
    monkeypatch.setattr(affichage, "FuncAnimation", FausseAnimation)
    monkeypatch.setattr(affichage.plt, "show", lambda: None)
    historiques_appeles = []

    def generer_historiques():
        historiques_appeles.append(True)
        grille_feu = np.array([[FEU, ARBRE], [ARBRE, ARBRE]])
        grille_cendre = np.array([[CENDRE, FEU], [ARBRE, ARBRE]])
        return [[grille_feu, grille_cendre] for _ in range(3)]

    grilles_normales = [np.zeros((2, 2)) for _ in range(3)]
    figure, axes = affichage.afficher_modes(
        grilles_normales,
        ["Densité : 0.3", "Densité : 0.6", "Densité : 0.9"],
        generer_historiques,
        ["Vent : 0", "Vent : 0.5", "Vent : 1"],
    )

    bouton_mode, _, _, _, _ = boutons
    assert bouton_mode.etiquette == "Mode feu"
    bouton_mode.cliquer()
    assert bouton_mode.etiquette == "Mode normal"
    assert len(historiques_appeles) == 1
    assert all(axes[indice].images[0].get_array()[0, 0] == FEU for indice in range(3))

    bouton_mode.cliquer()
    assert bouton_mode.etiquette == "Mode feu"
    assert all(np.all(axes[indice].images[0].get_array() == 0) for indice in range(3))
    affichage.plt.close(figure)
