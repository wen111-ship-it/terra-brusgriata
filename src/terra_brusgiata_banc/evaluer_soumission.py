"""Évalue une stratégie soumise au banc d'essai en ligne Terra Brusgiata.

Utilisation locale :
  python -m projet_recupere.evaluer_soumission chemin/vers/strategie.py
  (résultats écrits dans resultats.json ; ajouter --help pour les options)

Variables d'environnement (mode banc d'essai en ligne) :
  SOUMISSION_ID   identifiant de la soumission
  GROUPE          nom du groupe
  URL_FICHIER     lien (ou chemin local) du fichier de stratégie à télécharger
  URL_RESULTAT    lien (ou chemin local) où déposer les résultats (JSON)
  URL_PARTIES     lien (ou chemin local) où déposer l'enregistrement des parties (JSON compressé)
  URL_REFERENCES  (tournoi, facultatif) lien où publier les parties sans intervention
Les scénarios et les graines sont fixés par DOSSIER_SCENARIOS, GRAINE_DEPART et N_GRAINES.
Ce programme ne détient aucune clé d'accès : il ne connaît que ces deux liens temporaires.
"""
import argparse  # noqa: I001
import copy
import glob
import gzip
import importlib.util
import json
import math
import os
import signal
import sys
import tempfile
import time
import traceback
import urllib.request

import numpy as np # type: ignore


DOSSIER = os.path.dirname(os.path.abspath(__file__))
MOTEUR = os.path.join(DOSSIER, "moteur")          # dans l'image Docker
if not os.path.isdir(MOTEUR):                     # sur l'ordinateur de l'enseignant
    MOTEUR = os.path.join(DOSSIER, "..", "moteur")
sys.path.insert(0, MOTEUR)

from enregistrement import enregistrer_partie  # type: ignore # noqa: I001
from jeu import jouer, score                   # type: ignore
from scenarios import charger_scenario         # type: ignore

LIMITE_PAR_TOUR = 0.010      # secondes de réflexion par tour, en moyenne sur la partie
LIMITE_PAR_APPEL = 1.0       # au-delà, l'appel est interrompu
N_GRAINES = int(os.environ.get("N_GRAINES", "15"))
GRAINE_DEPART = int(os.environ.get("GRAINE_DEPART", "5000"))   # inconnues des élèves
DOSSIER_SCENARIOS = os.environ.get("DOSSIER_SCENARIOS", os.path.join(MOTEUR, "scenarios"))
DOSSIER_REFERENCES = os.environ.get("DOSSIER_REFERENCES", DOSSIER)  # références précalculées


# ---------------------------------------------------------------- transferts
def telecharger(source):
    if source.startswith("http"):
        with urllib.request.urlopen(source, timeout=60) as reponse:
            return reponse.read()
    with open(source, "rb") as fichier:
        return fichier.read()


def deposer(destination, donnees, compresser=False):
    contenu = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    type_contenu = "application/json"
    if compresser:
        contenu, type_contenu = gzip.compress(contenu), "application/gzip"
    if destination.startswith("http"):
        requete = urllib.request.Request(destination, data=contenu, method="PUT",
                                         headers={"Content-Type": type_contenu})
        urllib.request.urlopen(requete, timeout=60).read()
    else:
        with open(destination, "wb") as fichier:
            fichier.write(contenu)


# ---------------------------------------------------------------- stratégie
def charger_strategie(chemin):
    specification = importlib.util.spec_from_file_location("strategie_soumise", chemin)
    if specification is None or specification.loader is None:
        raise ImportError(f"impossible de charger la stratégie depuis {chemin!r}")
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    if not hasattr(module, "STRATEGIE"):
        raise ValueError("le fichier ne définit pas de variable STRATEGIE")
    if not callable(module.STRATEGIE):
        raise ValueError("STRATEGIE n'est pas une fonction")  # noqa: TRY004
    return module.STRATEGIE


class AppelTropLong(Exception):
    pass


def _interrompre(signum, frame):
    raise AppelTropLong(f"appel interrompu après {LIMITE_PAR_APPEL} s")


def encadrer(strategie, compteurs):
    """Applique les règles de temps ; Windows ne permet pas d'interrompre un appel bloqué."""
    setitimer = getattr(signal, "setitimer", None)
    signal_alarme = getattr(signal, "SIGALRM", None)
    timer_reel = getattr(signal, "ITIMER_REAL", None)

    def strategie_encadree(etat, budget, tour):
        if compteurs["depasse"]:
            return []
        if setitimer is not None and signal_alarme is not None and timer_reel is not None:
            signal.signal(signal_alarme, _interrompre)
            setitimer(timer_reel, LIMITE_PAR_APPEL)
        debut = time.perf_counter()
        try:
            actions = list(strategie(etat, budget, tour))
        finally:
            if setitimer is not None and signal_alarme is not None and timer_reel is not None:
                setitimer(timer_reel, 0)
            compteurs["temps"] += time.perf_counter() - debut
            compteurs["tours"] += 1
        if compteurs["temps"] > LIMITE_PAR_TOUR * compteurs["tours"] + 0.05:
            compteurs["depasse"] = True
            return []
        return actions

    return strategie_encadree


# ---------------------------------------------------------------- statistiques
def statistiques(valeurs):
    valeurs = np.asarray(valeurs, dtype=float)
    n = len(valeurs)
    moyenne = float(valeurs.mean())
    erreur = float(valeurs.std(ddof=1)) / math.sqrt(n) if n > 1 else 0.0
    return {"moyenne": round(moyenne, 1), "ic_bas": round(moyenne - 1.96 * erreur, 1),
            "ic_haut": round(moyenne + 1.96 * erreur, 1), "n": n}


def evaluer(chemin_strategie):
    with open(os.path.join(DOSSIER_REFERENCES, "references.json"), encoding="utf-8") as fichier:
        references = json.load(fichier)
    strategie = charger_strategie(chemin_strategie)
    gains, par_scenario, erreurs = [], {}, []
    parties, enregistrements = [], {}
    temps_par_tour, depassements = [], 0
    for chemin in sorted(glob.glob(os.path.join(DOSSIER_SCENARIOS, "*.json"))):
        nom = os.path.splitext(os.path.basename(chemin))[0]
        etat_depart, parametres = charger_scenario(chemin)
        gains_scenario = []
        for k in range(N_GRAINES):
            graine = GRAINE_DEPART + k
            compteurs = {"temps": 0.0, "tours": 0, "depasse": False}
            etat = copy.deepcopy(etat_depart)
            resultat = jouer(etat, encadrer(strategie, compteurs), np.random.default_rng(graine),
                             parametres["budget"], parametres["p_base"], parametres["max_tours"])
            reference = references[nom][str(graine)]
            gain = score(etat) - reference
            gains_scenario.append(gain)
            enregistrement = enregistrer_partie(resultat)
            enregistrements[f"{nom}/{graine}"] = enregistrement
            parties.append([nom, graine, gain, score(etat), reference, enregistrement["tours"]])
            if compteurs["tours"]:
                temps_par_tour.append(compteurs["temps"] / compteurs["tours"])
            depassements += compteurs["depasse"]
            for tour, _, message in resultat["journal"]:
                if message.startswith("erreur") and len(erreurs) < 10:
                    erreurs.append(f"{nom}, graine {graine}, tour {tour} : {message}")
        gains += gains_scenario
        par_scenario[nom] = statistiques(gains_scenario)
    return enregistrements, {"gain": statistiques(gains), "par_scenario": par_scenario,
            "parties": parties,
            "reflexion_ms_par_tour": round(1000 * float(np.mean(temps_par_tour)), 3)
            if temps_par_tour else 0.0,
            "parties_hors_delai": depassements, "erreurs": erreurs}


def main():
    parser = argparse.ArgumentParser(
        description="Évalue une stratégie localement ou pour le banc en ligne."
    )
    parser.add_argument("strategie", nargs="?", help="chemin du fichier Python définissant STRATEGIE")
    parser.add_argument("-o", "--sortie", default="resultats.json",
                        help="fichier JSON de résultats en mode local (défaut : resultats.json)")
    parser.add_argument("--parties", help="fichier où enregistrer les parties (JSON compressé)")
    arguments = parser.parse_args()

    if arguments.strategie:
        debut = time.time()
        enregistrements, mesures = evaluer(arguments.strategie)
        resultats: dict[str, object] = {
            "soumission": os.path.splitext(os.path.basename(arguments.strategie))[0],
            "groupe": "local",
            "statut": "terminé",
            **mesures,
            "duree_s": round(time.time() - debut, 1),
        }
        deposer(arguments.sortie, resultats)
        if arguments.parties:
            deposer(arguments.parties, enregistrements, compresser=True)
        print(json.dumps({
            "gain": resultats.get("gain"),
            "reflexion_ms_par_tour": resultats.get("reflexion_ms_par_tour"),
            "parties_hors_delai": resultats.get("parties_hors_delai"),
        }))
        return

    if "SOUMISSION_ID" not in os.environ or "URL_FICHIER" not in os.environ \
            or "URL_RESULTAT" not in os.environ:
        parser.error("indiquez le fichier de stratégie à évaluer, ou configurez les variables du banc en ligne")

    soumission = os.environ["SOUMISSION_ID"]
    groupe = os.environ.get("GROUPE", "")
    url_fichier = os.environ["URL_FICHIER"]
    url_resultat = os.environ["URL_RESULTAT"]
    url_parties = os.environ.get("URL_PARTIES")
    url_references = os.environ.get("URL_REFERENCES")
    for cle in ("URL_FICHIER", "URL_RESULTAT", "URL_PARTIES", "URL_REFERENCES"):
        os.environ.pop(cle, "")
    debut = time.time()
    resultats: dict[str, object] = {
        "soumission": soumission,
        "groupe": groupe,
        "statut": "terminé",
    }
    try:
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "strategie_soumise.py")
            with open(chemin, "wb") as fichier:
                fichier.write(telecharger(url_fichier))
            enregistrements, mesures = evaluer(chemin)
            resultats.update(mesures)
        if url_parties:
            deposer(url_parties, enregistrements, compresser=True)
        if url_references:
            with open(os.path.join(DOSSIER_REFERENCES, "references_parties.json"),
                      encoding="utf-8") as f:
                deposer(url_references, json.load(f), compresser=True)
    except Exception as erreur:  # noqa: BLE001
        resultats["statut"] = "échec"
        resultats["message"] = f"{type(erreur).__name__} : {erreur}"
        resultats["detail"] = traceback.format_exc(limit=3)[-2000:]
    resultats["duree_s"] = round(time.time() - debut, 1)
    deposer(url_resultat, resultats)
    print(json.dumps({k: v for k, v in resultats.items() if k not in ("detail", "parties")}, ensure_ascii=False))

if __name__ == "__main__":
    main()
