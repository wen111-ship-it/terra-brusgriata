import numpy as np

from foret import allumer_bord_gauche, compter, creer_etat, creer_foret, simuler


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