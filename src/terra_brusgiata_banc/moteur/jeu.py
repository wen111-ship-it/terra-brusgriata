"""Actions, budget, boucle de jeu et score (Terra Brusgiata, sujet 3)."""
import copy
from collections import Counter

import numpy as np

from foret import ARBRE, FEU, HABITATION, PAREFEU, VIDE, etape

REGLES = {
    "parefeu": {"cout": 1},
    "eau": {"cout": 6, "humidite": 0.9},          # zone de 3 × 3 cases
    "contre_feu": {"cout": 1},
    "protection": {"cout": 3, "duree": 15},
}
MAX_ACTIONS_PAR_TOUR = 5
DELAI_INTERVENTION = 5       # premier tour où l'on peut agir
DISTANCE_SECURITE = 3        # distance minimale au feu pour creuser un pare-feu
EVAPORATION = 0.1            # part de l'humidité ajoutée évaporée à chaque tour
POIDS_HABITATION = 20


def feu_a_proximite(grille, ligne, colonne, rayon):
    """Vrai s'il y a une case en feu à moins de rayon cases,
    diagonales comprises."""
    fenetre = grille[max(ligne - rayon + 1, 0):ligne + rayon,
                     max(colonne - rayon + 1, 0):colonne + rayon]
    return bool(np.any(fenetre == FEU))


def valider_action(etat, action, budget):
    """Renvoie None si l'action est permise, sinon un message expliquant
    la raison du refus."""
    if not (isinstance(action, tuple) and len(action) == 3):
        return f"action mal formée : {action!r}"
    nom, ligne, colonne = action
    if nom not in REGLES:
        return f"action inconnue : {nom!r}"
    grille, vegetation = etat["grille"], etat["vegetation"]
    hauteur, largeur = grille.shape
    if not (0 <= ligne < hauteur and 0 <= colonne < largeur):
        return f"case ({ligne}, {colonne}) hors de la carte"
    if etat["tour"] < DELAI_INTERVENTION:
        return f"aucune intervention avant le tour {DELAI_INTERVENTION}"
    cout = REGLES[nom]["cout"]
    if cout > budget:
        return f"budget insuffisant ({budget} restant, {cout} nécessaires)"
    if nom in ("parefeu", "contre_feu"):
        if grille[ligne, colonne] != ARBRE:
            return f"case ({ligne}, {colonne}) non combustible ou déjà touchée"
        if vegetation[ligne, colonne] == HABITATION:
            return f"case ({ligne}, {colonne}) : action interdite sur une habitation"
    if nom == "parefeu":
        if feu_a_proximite(grille, ligne, colonne, DISTANCE_SECURITE):
            return f"case ({ligne}, {colonne}) trop proche du feu"
    if nom == "protection":
        maison_intacte = (vegetation[ligne, colonne] == HABITATION
                          and grille[ligne, colonne] == ARBRE)
        if not maison_intacte:
            return f"case ({ligne}, {colonne}) : aucune habitation intacte"
    return None


def appliquer_action(etat, action):
    """Applique une action supposée valide. Modifie etat en place."""
    nom, ligne, colonne = action
    if nom == "parefeu":
        etat["vegetation"][ligne, colonne] = PAREFEU
        etat["grille"][ligne, colonne] = VIDE
    elif nom == "eau":
        l0, c0 = max(ligne - 1, 0), max(colonne - 1, 0)
        zone = etat["humidite"][l0:ligne + 2, c0:colonne + 2]
        zone[:] = np.maximum(zone, REGLES["eau"]["humidite"])
    elif nom == "contre_feu":
        etat["grille"][ligne, colonne] = FEU
    elif nom == "protection":
        etat["protection"][ligne, colonne] = REGLES["protection"]["duree"]


def ne_rien_faire(etat, budget, tour):
    """Stratégie de référence : aucune intervention."""
    return []


def jouer(etat, strategie, rng, budget, p_base=0.6, max_tours=1000):
    """Joue une partie complète. Modifie etat en place et renvoie le résultat."""
    humidite_base = etat["humidite"].copy()
    resultat = {"historique": [etat["grille"].copy()],
                "vegetations": [etat["vegetation"].copy()],
                "humidites": [etat["humidite"].copy()],
                "budgets": [budget], "journal": []}
    journal = resultat["journal"]
    while np.any(etat["grille"] == FEU) and etat["tour"] < max_tours:
        tour = etat["tour"]
        try:                                                              # NOUVEAU
            actions = list(strategie(copy.deepcopy(etat), budget, tour))  # NOUVEAU
        except Exception as erreur:                                       # NOUVEAU
            journal.append((tour, None, f"erreur de la stratégie : {erreur}"))
            actions = []                                                  # NOUVEAU
        for numero, action in enumerate(actions):
            if numero >= MAX_ACTIONS_PAR_TOUR:
                raison = f"plus de {MAX_ACTIONS_PAR_TOUR} actions dans le tour"
            else:
                raison = valider_action(etat, action, budget)
            if raison is None:
                appliquer_action(etat, action)
                budget -= REGLES[action[0]]["cout"]
                journal.append((tour, action, "ok"))
            else:
                journal.append((tour, action, raison))
        etape(etat, rng, p_base)
        ajoute = etat["humidite"] - humidite_base
        etat["humidite"] = humidite_base + ajoute * (1 - EVAPORATION)
        etat["protection"] = np.maximum(etat["protection"] - 1, 0)
        resultat["historique"].append(etat["grille"].copy())
        resultat["vegetations"].append(etat["vegetation"].copy())
        resultat["humidites"].append(etat["humidite"].copy())
        resultat["budgets"].append(budget)
    resultat["budget_restant"] = budget
    return resultat


def resumer_journal(resultat):
    """Affiche le nombre d'actions acceptées par type et de refus par raison."""
    acceptees = Counter(a[0] for _, a, m in resultat["journal"] if m == "ok")
    refus = Counter(m for _, a, m in resultat["journal"] if m != "ok")
    print("Actions acceptées :", dict(acceptees))
    for raison, nombre in refus.most_common():
        print(f"  {nombre:4} refus : {raison}")


def score(etat):
    """Points des cases encore intactes : 1 par case de végétation,
    POIDS_HABITATION par case d'habitation."""
    intact = etat["grille"] == ARBRE
    maisons = etat["vegetation"] == HABITATION
    return int(np.count_nonzero(intact & ~maisons)
               + POIDS_HABITATION * np.count_nonzero(intact & maisons))


def zone_autour_du_feu(grille, rayon):
    """Masque des cases situées à au plus rayon cases d'une case en feu,
    diagonales comprises."""
    zone = grille == FEU
    for _ in range(rayon):
        bord = np.pad(zone, 1)
        zone = (bord[1:-1, 1:-1] | bord[:-2, 1:-1] | bord[2:, 1:-1]
                | bord[1:-1, :-2] | bord[1:-1, 2:] | bord[:-2, :-2]
                | bord[:-2, 2:] | bord[2:, :-2] | bord[2:, 2:])
    return zone
