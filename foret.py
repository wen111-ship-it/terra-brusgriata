import numpy as np

VIDE = 0
ARBRE = 1
FEU = 2
CENDRE = 3

EAU = 0
ROCHE = 1
ROUTE = 2
PRAIRIE = 3
MAQUIS = 4
FORET = 5
HABITATION = 6

NOMS_TYPES = {
    EAU: "Eau",
    ROCHE: "Roche",
    ROUTE: "Route",
    PRAIRIE: "Prairie",
    MAQUIS: "Maquis",
    FORET: "Forêt",
    HABITATION: "Habitation",
}
INFLAMMABILITE = {
    EAU: 0.0,
    ROCHE: 0.0,
    ROUTE: 0.0,
    PRAIRIE: 0.7,
    MAQUIS: 1.3,
    FORET: 1.0,
    HABITATION: 0.4,
}

HUMIDITE_RIVIERE_MAX = 0.8
COEF_PENTE = 0.078

def creer_foret(hauteur, largeur, densite, rng):
    """Renvoie une grille où chaque case est ARBRE avec une probabilité densite, VIDE sinon."""
    return (rng.random((hauteur, largeur)) < densite).astype(int)

def allumer(grille, ligne, colonne):
    """Met le feu à une case en modifiant la grille passée en paramètre."""
    grille[ligne, colonne] = FEU


def allumer_bord_gauche(grille):
    """Enflamme sur place tous les arbres de la première colonne."""
    for ligne in range(grille.shape[0]):
        if grille[ligne, 0] == ARBRE:
            allumer(grille, ligne, 0)


def compter(grille):
    """Renvoie le nombre de cases dans chacun des quatre états."""
    return {
        "vide": int(np.count_nonzero(grille == VIDE)),
        "arbre": int(np.count_nonzero(grille == ARBRE)),
        "feu": int(np.count_nonzero(grille == FEU)),
        "cendre": int(np.count_nonzero(grille == CENDRE)),
    }


def voisins(ligne, colonne, hauteur, largeur):
    """Renvoie les coordonnées des voisines existantes (haut, bas, gauche, droite)."""
    resultat = []
    if ligne > 0:
        resultat.append((ligne - 1, colonne))
    if ligne < hauteur - 1:
        resultat.append((ligne + 1, colonne))
    if colonne > 0:
        resultat.append((ligne, colonne - 1))
    if colonne < largeur - 1:
        resultat.append((ligne, colonne + 1))
    return resultat


def etape_deterministe(grille):
    """Renvoie une nouvelle grille après un tour de propagation déterministe.

    Une mise à jour en place de [FEU, ARBRE, ARBRE, ARBRE, ARBRE], parcourue
    de gauche à droite, ferait brûler toute la ligne en un tour : chaque arbre
    nouvellement en feu allumerait aussitôt le suivant. La copie évite cela.
    """
    hauteur, largeur = grille.shape
    nouvelle = grille.copy()

    for ligne in range(hauteur):
        for colonne in range(largeur):
            if grille[ligne, colonne] == FEU:
                nouvelle[ligne, colonne] = CENDRE
            elif grille[ligne, colonne] == ARBRE:
                for voisine in voisins(ligne, colonne, hauteur, largeur):
                    if grille[voisine] == FEU:
                        nouvelle[ligne, colonne] = FEU
                        break

    return nouvelle


def simuler_deterministe(grille):
    """Renvoie la grille finale et le nombre de tours avant extinction."""
    resultat = grille.copy()
    tours = 0
    while np.any(resultat == FEU):
        resultat = etape_deterministe(resultat)
        tours += 1
    return resultat, tours


def probabilite_inflammation(p_base, nombre_voisines_en_feu):
    """Probabilité qu'au moins une voisine en feu enflamme l'arbre.

    Les essais indépendants échouent tous avec une probabilité
    (1 - p_base) ** nombre_voisines_en_feu. Tirer un nombre par voisine
    réalise directement ces essais indépendants.
    """
    return 1 - (1 - p_base) ** nombre_voisines_en_feu


def facteur_pente(dz, taille_case):
    """Renvoie le facteur d'inflammation dû à la pente entre deux cases."""
    if taille_case <= 0:
        raise ValueError("taille_case doit être strictement positive.")
    angle_degres = np.degrees(np.arctan(dz / taille_case))
    return float(np.exp(COEF_PENTE * angle_degres))


def facteur_vent(direction, vent, force_vent):
    """Renvoie 1 + force_vent fois l'alignement entre direction et vent."""
    return 1 + force_vent * (
        direction[0] * vent[0] + direction[1] * vent[1]
    )


def vent_depuis_angle(angle_degres):
    """Convertit un angle mathématique en vecteur unitaire (dy, dx) de grille."""
    angle = np.deg2rad(angle_degres)
    dy = -np.sin(angle)
    dx = np.cos(angle)
    dy = 0.0 if np.isclose(dy, 0) else dy
    dx = 0.0 if np.isclose(dx, 0) else dx
    return float(dy), float(dx)


def creer_etat(grille):
    """Construit l'état de simulation avec des valeurs neutres."""
    return {
        "grille": grille,
        "humidite": np.zeros(grille.shape, dtype=float),
        "vent": (0.0, 0.0),
        "force_vent": 0.0,
        "tour": 0,
        "vegetation": np.full(grille.shape, FORET, dtype=int),
        "altitude": np.zeros(grille.shape, dtype=float),
        "taille_case": 1.0,
    }


def humidite_uniforme(forme, valeur):
    """Renvoie une carte d'humidité constante, avec une valeur entre 0 et 1."""
    if not 0 <= valeur <= 1:
        raise ValueError("valeur doit être comprise entre 0 et 1.")
    return np.full(forme, valeur, dtype=float)


def humidite_aleatoire(forme, maxi, rng):
    """Renvoie une humidité aléatoire entre 0 et maxi pour chaque case."""
    if not 0 <= maxi <= 1:
        raise ValueError("maxi doit être compris entre 0 et 1.")
    return rng.random(forme) * maxi


def humidite_riviere(forme, colonne, largeur_zone):
    """Renvoie une bande humide décroissant de 0,8 à 0 sur largeur_zone.

    Garder le maximum sous 1 évite de transformer la colonne de la rivière en
    barrière absolument infranchissable dans le modèle probabiliste.
    """
    if largeur_zone <= 0:
        raise ValueError("largeur_zone doit être strictement positive.")
    hauteur, largeur = forme
    if not 0 <= colonne < largeur:
        raise ValueError("colonne doit désigner une colonne de la grille.")

    distances = np.abs(np.arange(largeur) - colonne)
    profil = HUMIDITE_RIVIERE_MAX * np.clip(
        1 - distances / largeur_zone, 0, 1
    )
    return np.broadcast_to(profil, (hauteur, largeur)).copy()


def etape(etat, rng, p_base=0.6):
    """Fait avancer l'état d'un tour en tenant compte du terrain, de l'humidité et du vent."""
    grille = etat["grille"]
    humidite = etat["humidite"]
    vent = etat["vent"]
    force_vent = etat["force_vent"]
    altitude = etat["altitude"]
    taille_case = etat["taille_case"]
    nouvelle = grille.copy()
    hauteur, largeur = grille.shape

    for ligne, colonne in np.argwhere(grille == FEU):
        nouvelle[ligne, colonne] = CENDRE
        for voisine in voisins(int(ligne), int(colonne), hauteur, largeur):
            if grille[voisine] == ARBRE and nouvelle[voisine] != FEU:
                direction = (
                    int(voisine[0]) - int(ligne),
                    int(voisine[1]) - int(colonne),
                )
                probabilite = (
                    p_base
                    * (1 - humidite[voisine])
                    * facteur_vent(direction, vent, force_vent)
                    * INFLAMMABILITE[int(etat["vegetation"][voisine])]
                    * facteur_pente(
                        float(altitude[voisine] - altitude[ligne, colonne]),
                        taille_case,
                    )
                )
                probabilite = np.clip(probabilite, 0, 1)
                if rng.random() < probabilite:
                    nouvelle[voisine] = FEU

    etat["grille"] = nouvelle
    etat["tour"] += 1


def simuler(etat, rng, p_base=0.6, max_tours=1000):
    """Renvoie une copie de la grille initiale puis une copie à chaque tour."""
    historique = [etat["grille"].copy()]
    while np.any(etat["grille"] == FEU) and etat["tour"] < max_tours:
        etape(etat, rng, p_base)
        historique.append(etat["grille"].copy())
    return historique


def simuler_vent_variable(
    etat, rng, vent_au_tour, p_base=0.6, max_tours=1000
):
    """Simule en choisissant le vent à partir du numéro du tour courant."""
    historique = [etat["grille"].copy()]
    while np.any(etat["grille"] == FEU) and etat["tour"] < max_tours:
        etat["vent"] = vent_au_tour(etat["tour"])
        etape(etat, rng, p_base)
        historique.append(etat["grille"].copy())
    return historique