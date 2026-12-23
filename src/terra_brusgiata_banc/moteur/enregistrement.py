"""Enregistrement compact d'une partie, pour la rejouer dans un navigateur.

Pour chaque case qui a brûlé, on note le tour où elle a pris feu et celui où elle
est devenue cendre ; pour chaque pare-feu, le tour où il a été creusé ; et la liste
des actions avec leur résultat. Cela suffit à reconstruire n'importe quel tour.
"""
import numpy as np

from foret import CENDRE, FEU, PAREFEU


def premier_tour(pile, valeur):
    """Pour chaque case, premier indice k tel que pile[k] == valeur, ou -1."""
    egal = pile == valeur
    tours = egal.argmax(axis=0)
    return np.where(egal.any(axis=0), tours, -1)


def enregistrer_partie(resultat):
    """Résumé compact du résultat de jouer() : un dictionnaire sérialisable en JSON."""
    grilles = np.stack(resultat["historique"])
    vegetations = np.stack(resultat["vegetations"])
    feu = premier_tour(grilles, FEU).ravel()
    cendre = premier_tour(grilles, CENDRE).ravel()
    parefeu = premier_tour(vegetations, PAREFEU).ravel()
    touchees = np.flatnonzero((feu >= 0) | (cendre >= 0))
    creuses = np.flatnonzero(parefeu > 0)
    journal = []
    for tour, action, message in resultat["journal"]:
        journal.append([int(tour), list(action) if action else None, message])
    return {
        "tours": len(resultat["historique"]) - 1,
        "feu": np.column_stack([touchees, feu[touchees], cendre[touchees]]).ravel().tolist(),
        "parefeu": np.column_stack([creuses, parefeu[creuses]]).ravel().tolist(),
        "budgets": [int(b) for b in resultat["budgets"]],
        "journal": journal,
    }
