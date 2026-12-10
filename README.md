# terra-brusgriata
logicielle simulation incendie 

## Question 2.1 — Facteur de pente

`facteur_pente(dz, taille_case)` calcule `exp(COEF_PENTE × θ)`, avec
`θ = degrés(arctan(dz / taille_case))` et `COEF_PENTE = 0,078` par degré.
Pour les angles demandés, les facteurs valent environ 1,000 (0°), 2,181
(+10°), 0,458 (−10°) et 10,381 (+30°).

Pour une pente opposée, l'angle change de signe. Ainsi
`exp(COEF_PENTE × θ) × exp(−COEF_PENTE × θ) = 1` : le facteur qui favorise la
montée compense exactement celui qui réduit la propagation dans la descente
opposée.

## Questions 2.2 à 2.5 — Relief

La probabilité de propagation multiplie maintenant la valeur de base, l'humidité,
le vent, l'inflammabilité et `facteur_pente(dz, taille_case)`. Pour la descente,
`dz` est négatif; pour la montée, il est positif.

`terrain.py` fournit les reliefs `colline`, `relief_collines`, `plan_incline`,
`lisser` et `relief_aleatoire`. Les trois premiers utilisent NumPy et le
broadcasting. Les reliefs aléatoires sont lissés puis normalisés entre 0 et
l'amplitude demandée.

`afficher_relief` affiche l'altitude en mètres avec la palette `terrain`, des
courbes de niveau et une barre de couleur. `dessiner_terrain` et
`animer_terrain` acceptent aussi un `altitude=None`; sans altitude, ils gardent
le comportement précédent.

## Question 2.3 — Densité et massifs connectés

Sur les trois forêts de 100 × 100 générées avec la graine 0, la plus grande
composante d'arbres contient 18 cases à la densité 0,3, 3 307 à 0,6 et 9 020 à
0,9. Dans cet exemple, les grands massifs connectés apparaissent à partir de
0,6; le résultat dépend de la graine.

## Question 4.5 — Reproductibilité

Avec `comparer_graines()` (forêt 100 × 100, densité 0,7, graine forêt 0 et
graine de propagation 1), les cinq simulations brûlent respectivement 350, 204,
311, 305 et 263 arbres. Les résultats restent du même ordre de grandeur, mais
varient sensiblement avec le hasard de propagation. La répétition avec la même
graine donne exactement la même grille finale (`np.array_equal`).

## Question 5.3 — Largeur de la zone humide

Avec `experience_riviere([1, 2, 4, 6, 8, 10, 12, 15, 20, 25])` (grille
100 × 100, densité 0,9, `p_base=1`, graine 0, 30 répétitions), la première
largeur testée qui arrête le feu dans plus de la moitié des cas est 10 :
76,7 % des simulations s'arrêtent avant la rive opposée. Le profil de rivière
est plafonné à 0,8 pour qu'il reste une probabilité non nulle de propagation;
une colonne à humidité 1 rendrait le franchissement impossible quelle que soit
la largeur de la zone.

## Question 6.3 — Forme des incendies sous le vent

Avec `comparer_formes_feu_vent()` (forêt sèche de 150 × 150, densité 0,8,
`p_base=0,6`, graine 0), le feu sans vent reste compact autour du foyer
(40 cases brûlées). À force 0,5, il s'étire vers la droite; à force 1, la
propagation contre le vent est bloquée et la zone est fortement orientée vers
l'aval. La forme exacte dépend de la graine.

## Question 7.4 — Transition de percolation

Avec la courbe de la question 7.3 (grille de 100 × 100, 30 répétitions par
densité, graine 0), la pente la plus forte est entre les densités 0,60 et 0,62.
La proportion moyenne brûlée passe de 0,538 à 0,797; le milieu de cet intervalle
donne une estimation expérimentale de 0,61. Cette estimation finie et aléatoire
est proche du seuil théorique de percolation par sites sur le réseau carré à
voisinage de von Neumann, `p_c = 0,59274602(4)`.

## Question 7.5 — Effet de la taille

Sur 30 répétitions par point et les densités proches de la transition, les
proportions moyennes brûlées pour les tailles 50, 100 et 200 sont respectivement
`[0,436; 0,604; 0,792]`, `[0,293; 0,538; 0,797]` et
`[0,189; 0,582; 0,838]` aux densités 0,58, 0,60 et 0,62. La transition devient
plus marquée quand la grille grandit; les petites grilles lissent davantage
l'effet de taille finie.

Source : Robert M. Ziff, [Results for a critical threshold, the
correction-to-scaling exponent and susceptibility amplitude ratio for 2d
percolation](https://arxiv.org/abs/1103.3243), 2011.

## Question 7.6 — Temps de calcul

La mesure se lance avec `mesurer_temps_experience()` dans `experiences.py`.
Sur l'environnement de développement, une mesure de 30 répétitions sur une
grille de 100 × 100, de densité 0,7 et avec la graine 0 a pris environ 3,22 s.
Le temps varie selon la machine et la charge.
