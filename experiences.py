import time

import matplotlib.pyplot as plt
import numpy as np

from foret import (
    ARBRE,
    CENDRE,
    FEU,
    allumer_bord_gauche,
    compter,
    creer_etat,
    creer_foret,
    humidite_riviere,
    simuler,
)


def bilan(historique):
    """Résume la proportion brûlée, la durée et le pic de feu."""
    if not historique:
        raise ValueError("L'historique doit contenir au moins une grille.")

    initiale = historique[0]
    finale = historique[-1]
    arbres_initiaux = initiale == ARBRE
    nombre_arbres = int(np.count_nonzero(arbres_initiaux))
    nombre_brule = int(np.count_nonzero(arbres_initiaux & (finale == CENDRE)))
    proportion_brulee = nombre_brule / nombre_arbres if nombre_arbres else 0.0
    feu_maximal = max(int(np.count_nonzero(grille == FEU)) for grille in historique)

    return {
        "proportion_brulee": proportion_brulee,
        "duree_tours": len(historique) - 1,
        "feu_maximal": feu_maximal,
    }


def experience(
    densite,
    n_repetitions,
    graine,
    hauteur=100,
    largeur=100,
):
    """Renvoie la moyenne et l'écart-type des proportions brûlées."""
    if n_repetitions < 1:
        raise ValueError("n_repetitions doit être supérieur ou égal à 1.")

    graines = np.random.SeedSequence(graine).spawn(n_repetitions)
    proportions = []
    for repetition in graines:
        graine_foret, graine_feu = repetition.spawn(2)
        grille = creer_foret(
            hauteur,
            largeur,
            densite,
            np.random.default_rng(graine_foret),
        )
        allumer_bord_gauche(grille)
        etat = creer_etat(grille)
        historique = simuler(
            etat,
            np.random.default_rng(graine_feu),
            p_base=1,
        )
        proportions.append(bilan(historique)["proportion_brulee"])

    return float(np.mean(proportions)), float(np.std(proportions))


def tracer_transition_densite(
    densites=None,
    n_repetitions=30,
    graine=0,
    taille=100,
):
    """Trace la proportion moyenne d'arbres brûlés avec barres d'erreur."""
    if n_repetitions < 30:
        raise ValueError("Il faut au moins 30 répétitions par densité.")
    if densites is None:
        densites = np.linspace(0, 1, 51)
    densites = np.asarray(densites, dtype=float)
    if np.any((densites < 0) | (densites > 1)):
        raise ValueError("Chaque densité doit être comprise entre 0 et 1.")

    figure, axe = plt.subplots()
    progression = axe.text(
        0.5,
        0.5,
        "Calcul de la courbe : 0 / {}".format(len(densites)),
        ha="center",
        va="center",
        transform=axe.transAxes,
    )
    axe.set_axis_off()
    figure.canvas.draw_idle()
    plt.show(block=False)

    moyennes = []
    ecarts_types = []
    for indice, densite in enumerate(densites, start=1):
        moyenne, ecart_type = experience(
            float(densite),
            n_repetitions,
            graine,
            hauteur=taille,
            largeur=taille,
        )
        moyennes.append(moyenne)
        ecarts_types.append(ecart_type)
        progression.set_text(
            "Calcul de la courbe : {} / {}".format(indice, len(densites))
        )
        figure.canvas.draw_idle()
        figure.canvas.flush_events()

    axe.clear()
    axe.errorbar(densites, moyennes, yerr=ecarts_types, fmt="o-")
    axe.set_xlabel("Densité initiale")
    axe.set_ylabel("Proportion moyenne brûlée")
    axe.set_title("Propagation du feu selon la densité")
    axe.set_xlim(0, 1)
    axe.set_ylim(0, 1)
    axe.grid(True)
    figure.tight_layout()
    figure.canvas.draw_idle()
    return densites, np.asarray(moyennes), np.asarray(ecarts_types), figure, axe


def comparer_tailles_grille(
    tailles=(50, 100, 200),
    densites=None,
    n_repetitions=30,
    graine=0,
):
    """Compare les transitions de percolation selon la taille de grille."""
    if n_repetitions < 30:
        raise ValueError("Il faut au moins 30 répétitions par densité.")
    if any(taille < 1 for taille in tailles):
        raise ValueError("Chaque taille de grille doit être positive.")
    if densites is None:
        densites = np.linspace(0, 1, 51)
    densites = np.asarray(densites, dtype=float)
    if np.any((densites < 0) | (densites > 1)):
        raise ValueError("Chaque densité doit être comprise entre 0 et 1.")

    resultats = {}
    figure, axe = plt.subplots()
    for taille in tailles:
        moyennes = []
        ecarts_types = []
        for densite in densites:
            moyenne, ecart_type = experience(
                float(densite),
                n_repetitions,
                graine,
                hauteur=taille,
                largeur=taille,
            )
            moyennes.append(moyenne)
            ecarts_types.append(ecart_type)
        moyennes = np.asarray(moyennes)
        ecarts_types = np.asarray(ecarts_types)
        resultats[taille] = {
            "moyennes": moyennes,
            "ecarts_types": ecarts_types,
        }
        axe.errorbar(
            densites,
            moyennes,
            yerr=ecarts_types,
            marker="o",
            label="{} × {}".format(taille, taille),
        )

    axe.set_xlabel("Densité initiale")
    axe.set_ylabel("Proportion moyenne brûlée")
    axe.set_title("Effet de la taille de la grille")
    axe.legend()
    axe.grid(True)
    figure.tight_layout()
    plt.show()
    return densites, resultats, figure, axe


def mesurer_temps_experience(
    densite=0.7,
    n_repetitions=30,
    graine=0,
    hauteur=100,
    largeur=100,
):
    """Mesure le temps écoulé pour une expérience statistique."""
    debut = time.perf_counter()
    moyenne, ecart_type = experience(
        densite,
        n_repetitions,
        graine,
        hauteur=hauteur,
        largeur=largeur,
    )
    duree = time.perf_counter() - debut
    return {
        "duree_secondes": duree,
        "moyenne": moyenne,
        "ecart_type": ecart_type,
    }


def comparer_graines(
    hauteur=100,
    largeur=100,
    densite=0.7,
    graine_foret=0,
    graine_propagation=1,
    n_simulations=5,
    p_base=0.6,
):
    """Compare plusieurs propagations sur la même forêt et vérifie la répétabilité."""
    if n_simulations < 1:
        raise ValueError("n_simulations doit être supérieur ou égal à 1.")

    foret = creer_foret(
        hauteur, largeur, densite, np.random.default_rng(graine_foret)
    )
    graines = np.random.SeedSequence(graine_propagation).spawn(n_simulations)
    historiques = []

    for enfant in graines:
        etat = creer_etat(foret.copy())
        allumer_bord_gauche(etat["grille"])
        rng = np.random.default_rng(enfant)
        historiques.append(simuler(etat, rng, p_base=p_base))

    repetition = creer_etat(foret.copy())
    allumer_bord_gauche(repetition["grille"])
    rng_repetition = np.random.default_rng(graines[0])
    historique_repetition = simuler(repetition, rng_repetition, p_base=p_base)
    reproductible = np.array_equal(
        historiques[0][-1], historique_repetition[-1]
    )

    return {
        "foret": foret,
        "historiques": historiques,
        "comptages_finaux": [compter(historique[-1]) for historique in historiques],
        "graines_propagation": [
            int(enfant.generate_state(1)[0]) for enfant in graines
        ],
        "reproductible": reproductible,
    }


def experience_riviere(
    largeurs_zone,
    n_repetitions=30,
    hauteur=100,
    largeur=100,
    densite=0.9,
    graine=0,
    p_base=1.0,
):
    """Mesure le taux d'arrêt avant la rive opposée pour plusieurs largeurs.

    Un feu est considéré arrêté s'il n'atteint aucune case à droite de la
    rivière; les graines des forêts et des propagations sont séparées.
    """
    if n_repetitions < 1:
        raise ValueError("n_repetitions doit être supérieur ou égal à 1.")
    if any(zone <= 0 for zone in largeurs_zone):
        raise ValueError("Toutes les largeurs de zone doivent être positives.")

    colonne_riviere = largeur // 2
    repetitions = np.random.SeedSequence(graine).spawn(n_repetitions)
    graines_repetitions = [repetition.spawn(2) for repetition in repetitions]
    taux_arret = {}

    for zone in largeurs_zone:
        arretes = 0
        for graine_foret, graine_feu in graines_repetitions:
            grille = creer_foret(
                hauteur,
                largeur,
                densite,
                np.random.default_rng(graine_foret),
            )
            etat = creer_etat(grille)
            etat["humidite"] = humidite_riviere(
                grille.shape, colonne_riviere, zone
            )
            allumer_bord_gauche(etat["grille"])
            historique = simuler(
                etat, np.random.default_rng(graine_feu), p_base=p_base
            )
            partie_droite = historique[-1][:, colonne_riviere + 1 :]
            a_traverse = np.any(
                (partie_droite == FEU) | (partie_droite == CENDRE)
            )
            arretes += not a_traverse
        taux_arret[zone] = arretes / n_repetitions

    return {
        "taux_arret": taux_arret,
        "largeurs_arret_majoritaire": [
            zone for zone, taux in taux_arret.items() if taux > 0.5
        ],
    }