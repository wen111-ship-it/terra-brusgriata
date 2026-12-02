# Bilan du Sujet 1 jusqu'a la question 8.2

Ce document compare les demandes du PDF avec le code actuellement present dans
le projet. Le PDF reste la reference; ce bilan n'ajoute pas de fonctionnalite
au programme.

## Fichier par fichier

- `foret.py` : etats de la grille et moteur de propagation.
- `affichage.py` : affichage, legende, animations, controles de lecture et
  visualisation de l'humidite.
- `main.py` : exemples visuels pour comparer des densites, des vents et des
  probabilites. Son lancement normal ouvre une fenetre avec les modes densites
  et feu.
- `experiences.py` : mesures statistiques demandees dans les parties 4, 5 et 7.
- `test_foret.py` : les tests demandes en 8.1 et deux cas limites pour 8.2.
- `README.md` : observations et valeurs mesurees; ce n'est pas du code du moteur.

## Lancer l'animation des trois vents

Lancer `main.py` depuis VS Code ou depuis le terminal PowerShell:

```powershell
python main.py
```

La fenetre commence en mode densites (0,3, 0,6 et 0,9). Le bouton « Mode feu »
bascule dans les trois simulations de vent, dont le foyer est au centre comme
en 6.3. « Mode normal » revient aux cartes de densite. Les boutons « Pause »,
et « Reprendre » pilotent l'animation, qui s'affiche a vitesse elevee et
s'arrete sur l'etat final au lieu de repartir au debut. Le bouton « Mode
normal » permet de revenir aux cartes d'origine meme apres la fin du feu.
« Courbe 7.3 / 7.4 » trace la proportion moyenne brulee et indique l'avancement
pendant les calculs.

## Comparaison question par question

| Question | Ce que demande le sujet | Ce qui a ete fait et son incidence |
|---|---|---|
| 1.1 | Creer une foret rectangulaire aleatoire, avec une densite d'arbres donnee et un generateur aleatoire fourni. | `creer_foret` genere une grille NumPy sans boucle Python. La graine vient de l'appelant, ce qui rend les essais reproductibles. |
| 1.2 | Allumer une case et allumer les arbres du bord gauche; preciser si les fonctions modifient la grille ou en renvoient une nouvelle. | `allumer` et `allumer_bord_gauche` modifient la grille recue. Leur docstring le precise. |
| 1.3 | Compter les cases dans chacun des quatre etats et renvoyer un dictionnaire. | `compter` renvoie les comptes `vide`, `arbre`, `feu` et `cendre`. |
| 2.1 | Afficher la grille avec une couleur par etat et conserver la meme echelle meme si certains etats sont absents. | `afficher` utilise une colormap et fixe les bornes de couleur de 0 a 3. |
| 2.2 | Ajouter une legende reliant chaque couleur a son etat. | `afficher` construit la legende avec un element par etat. |
| 2.3 | Comparer trois forets de densites 0,3, 0,6 et 0,9 generees avec la meme graine, puis observer les massifs connectes. | `afficher_comparaison_densites` presente les trois grilles cote a cote. Le README ajoute des tailles de composantes connexes; ces nombres sont une analyse supplementaire, pas necessaire a l'affichage demande. |
| 3.1 | Renvoyer les voisines existantes selon le voisinage de von Neumann, sans sortir des limites de la grille. | `voisins` renvoie haut, bas, gauche et droite lorsqu'elles existent. |
| 3.2 | Calculer une etape deterministe: le feu devient cendre et enflamme les arbres voisins. | `etape_deterministe` lit l'ancienne grille et ecrit dans une copie. La propagation se fait donc simultanement sur un tour. |
| 3.3 | Expliquer pourquoi modifier directement la grille pendant le parcours propage le feu trop vite. | La docstring de `etape_deterministe` explique le probleme avec une ligne d'arbres. |
| 3.4 | Repeter les etapes deterministes jusqu'a extinction et renvoyer la grille finale et le nombre de tours. | `simuler_deterministe` boucle tant qu'il reste du feu et compte les tours. |
| 4.1 | Montrer la probabilite d'inflammation avec plusieurs voisines en feu et pourquoi un seul tirage avec cette probabilite combinee est possible. | `probabilite_inflammation` calcule `1 - (1 - p_base) ** k`, mais `etape` ne l'appelle pas: le moteur tire un nombre aleatoire par voisine en feu. C'est equivalent pour la probabilite d'au moins une inflammation lorsque les essais ont la meme probabilite, mais ce n'est pas la methode a un seul tirage suggeree par le sujet; la sequence aleatoire obtenue peut donc differer. La fonction reste redondante dans le moteur actuel. |
| 4.2 | Regrouper grille, humidite, vent, force du vent et numero de tour dans `etat`; coder une etape probabiliste qui modifie cet etat. | `creer_etat` initialise les champs neutres et `etape` met a jour la grille et le tour. L'humidite et le vent sont ensuite pris en compte. |
| 4.3 | Simuler jusqu'a extinction ou jusqu'a `max_tours`, en conservant une copie de la grille a chaque tour. | `simuler` conserve l'etat initial et chaque grille suivante; la limite par defaut est 1000 tours. |
| 4.4 | Animer un historique et comparer l'effet de `p_base` egal a 0,3, 0,6 et 1 sur une meme foret. | `animer` rejoue un historique. `comparer_probabilites_propagation` compare les grilles finales pour ces probabilites; cette comparaison est presente en images statiques, pas en trois animations. |
| 4.5 | Lancer cinq simulations sur la meme foret, en faisant varier la graine de propagation, puis verifier qu'une meme graine reproduit le meme resultat. | `comparer_graines` separe les graines de foret et de propagation, conserve les historiques et compare une repetition. Les resultats sont rapportes dans le README. |
| 5.1 | Reduire la probabilite d'inflammation selon l'humidite de l'arbre cible et verifier que l'humidite nulle reproduit la partie 4. | `etape` applique `p_base * (1 - humidite)` avant les facteurs de vent. |
| 5.2 | Generer une carte d'humidite uniforme, aleatoire et en bande autour d'une riviere. | `humidite_uniforme`, `humidite_aleatoire` et `humidite_riviere` produisent ces cartes. |
| 5.3 | Mesurer, pour plusieurs largeurs de riviere, quand le feu s'arrete dans plus de la moitie des simulations. | `experience_riviere` mesure le taux d'arret; le README rapporte 76,7 % pour une largeur testee de 10 avec les parametres indiques. |
| 5.4 | Afficher la foret a cote de sa carte d'humidite avec une echelle continue. | `afficher_humidite` affiche les deux cartes et une barre de couleur. |
| 6.1 | Calculer l'effet du vent selon l'alignement entre sa direction et celle de la propagation. | `facteur_vent` utilise le produit scalaire entre direction et vent. |
| 6.2 | Integrer le vent dans la probabilite de propagation. | `etape` combine probabilite de base, humidite et facteur de vent, puis borne la probabilite entre 0 et 1. |
| 6.3 | Comparer la forme d'un feu dans une foret dense et seche sans vent, puis avec des forces de vent 0,5 et 1. Le foyer unique est au centre. | `comparer_formes_feu_vent` affiche les grilles finales. L'interface ajoutee a la demande permet de basculer entre les cartes de densite et l'animation simultanee des trois evolutions depuis le foyer central. Une observation est ajoutee au README. |
| 6.4 | Simuler un vent qui change a chaque tour a partir d'une fonction `vent_au_tour`. | `simuler_vent_variable` appelle cette fonction avant chaque etape. |
| 7.1 | Resumer un historique: proportion d'arbres brules, duree et maximum de cases en feu simultanement. | `bilan` renvoie ces trois mesures. |
| 7.2 | Faire plusieurs simulations independantes et reproductibles, puis calculer moyenne et ecart-type de la proportion brulee. | `experience` genere des graines derivees distinctes et renvoie la moyenne et l'ecart-type. |
| 7.3 | Dans le cas simple (`p_base=1`, sans humidite ni vent, bord gauche allume), tracer la proportion brulee de 0 a 1 par pas de 0,02, avec au moins 30 repetitions et des barres d'erreur. | `tracer_transition_densite` utilise 51 densites entre 0 et 1, impose au moins 30 repetitions et trace les barres d'erreur. `experience` utilise `p_base=1` et allume le bord gauche; les cartes d'humidite et le vent restent a leurs valeurs neutres. |
| 7.4 | Reperer la transition critique et comparer l'estimation experimentale a la valeur theorique de percolation. | Le README estime la transition vers 0,61 et la compare a la valeur theorique indiquee. C'est une interpretation de la courbe, pas une nouvelle fonctionnalite du moteur. |
| 7.5 | Refaire la courbe avec des grilles de tailles 50, 100 et 200 pour examiner l'effet de la taille. | `comparer_tailles_grille` trace une courbe par taille; le README consigne quelques valeurs observees. |
| 7.6 | Mesurer le temps de calcul d'une experience. | `mesurer_temps_experience` mesure la duree avec `time.perf_counter`; le README donne un resultat indicatif, dependant de la machine. |
| 8.1 | Ajouter les huit tests enumeres: voisines d'un coin, cendre irreversible, propagation avec `p_base=1`, absence de propagation avec `p_base=0`, humidite maximale, vent maximal, reproductibilite et conservation du nombre de cases. | `test_foret.py` contient un test pour chacun de ces huit comportements. |
| 8.2 | Ajouter au moins deux tests de cas limites choisis pendant le developpement. | Deux cas sont testes: une foret sans feu ne fait aucun tour; une grille d'une case s'eteint correctement. |

## Choix et ajouts a distinguer des exigences

- La constante `HUMIDITE_RIVIERE_MAX = 0.8` est un choix de modelisation. Le
  sujet demande une bande humide decroissante, mais ne fixe pas cette valeur.
  Elle influe sur les resultats de la question 5.3 et merite donc d'etre
  validee avec l'enseignant si l'on veut coller strictement au modele attendu.
- Le README chiffre la taille des composantes connexes pour la question 2.3.
  Le PDF demande d'abord une observation visuelle; cette quantification va
  plus loin que cette consigne seule.
- Plusieurs fonctions valident les entrees et declenchent `ValueError` pour
  des parametres invalides. Ces protections n'ajoutent pas de fonctionnalite au
  modele, mais ne sont pas explicitement listees comme exigences.
- L'historique Git contient des commits numerotes 7.4 a 7.6 apres le commit
  8.2. Dans le PDF, ces questions font partie de la partie 7, avant les tests
  de la partie 8; leur position dans l'historique vient de leur ajout tardif.
- La section « Aller plus loin (facultatif) » commence apres 8.2. Le code
  facultatif d'acceleration par `numpy.roll` et d'interface interactive n'a pas
  ete ajoute.

## Verification

La suite contient les dix tests du sujet (huit pour 8.1 et deux pour 8.2), ainsi
que quatre tests ciblant l'animation comparative, ses controles et le changement
de mode. Ce bilan decrit le code actuel: il ne modifie pas le PDF. Aucun commit
ni push n'est demande.
