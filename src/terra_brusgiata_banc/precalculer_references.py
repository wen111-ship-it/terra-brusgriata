"""Calcule une fois pour toutes les parties de référence (sans intervention).

Lancé pendant la construction de l'image Docker : python precalculer_references.py
Écrit references.json (les scores) et references_parties.json (les parties enregistrées,
avec le titre et la carte de chaque scénario, publiés à la fin du tournoi).
"""
import copy
import glob
import json
import os
import sys

import numpy as np

DOSSIER = os.path.dirname(os.path.abspath(__file__))
MOTEUR = os.path.join(DOSSIER, "moteur")          # dans l'image Docker
if not os.path.isdir(MOTEUR):                     # sur l'ordinateur de l'enseignant
    MOTEUR = os.path.join(DOSSIER, "..", "moteur")
sys.path.insert(0, MOTEUR)

from jeu import jouer, ne_rien_faire, score                     # noqa: E402
from scenarios import charger_scenario                          # noqa: E402
from enregistrement import enregistrer_partie                  # noqa: E402
from evaluer_soumission import (DOSSIER_REFERENCES, DOSSIER_SCENARIOS,  # noqa: E402
                                GRAINE_DEPART, N_GRAINES)

references, parties, scenarios = {}, {}, {}
for chemin in sorted(glob.glob(os.path.join(DOSSIER_SCENARIOS, "*.json"))):
    nom = os.path.splitext(os.path.basename(chemin))[0]
    etat_depart, parametres = charger_scenario(chemin)
    with open(chemin, encoding="utf-8") as fichier:
        carte = os.path.splitext(json.load(fichier)["carte"])[0]
    scenarios[nom] = {"titre": parametres["titre"], "carte": carte}
    references[nom] = {}
    for k in range(N_GRAINES):
        graine = GRAINE_DEPART + k
        etat = copy.deepcopy(etat_depart)
        resultat = jouer(etat, ne_rien_faire, np.random.default_rng(graine),
                         parametres["budget"], parametres["p_base"], parametres["max_tours"])
        references[nom][str(graine)] = score(etat)
        parties[f"{nom}/{graine}"] = enregistrer_partie(resultat)
    print(nom, "ok")
os.makedirs(DOSSIER_REFERENCES, exist_ok=True)
with open(os.path.join(DOSSIER_REFERENCES, "references.json"), "w", encoding="utf-8") as fichier:
    json.dump(references, fichier)
with open(os.path.join(DOSSIER_REFERENCES, "references_parties.json"), "w",
          encoding="utf-8") as fichier:
    json.dump({"scenarios": scenarios, "parties": parties}, fichier, separators=(",", ":"))
