# terra-brusgriata
logicielle simulation incendie 

## Question 7.4 — Transition de percolation

Avec la courbe de la question 7.3 (grille de 100 × 100, 30 répétitions par
densité, graine 0), la pente la plus forte est entre les densités 0,60 et 0,62.
La proportion moyenne brûlée passe de 0,538 à 0,797; le milieu de cet intervalle
donne une estimation expérimentale de 0,61. Cette estimation finie et aléatoire
est proche du seuil théorique de percolation par sites sur le réseau carré à
voisinage de von Neumann, `p_c = 0,59274602(4)`.

Source : Robert M. Ziff, [Results for a critical threshold, the
correction-to-scaling exponent and susceptibility amplitude ratio for 2d
percolation](https://arxiv.org/abs/1103.3243), 2011.

## Question 7.6 — Temps de calcul

La mesure se lance avec `mesurer_temps_experience()` dans `experiences.py`.
Sur l'environnement de développement, une mesure de 30 répétitions sur une
grille de 100 × 100, de densité 0,7 et avec la graine 0 a pris environ 3,22 s.
Le temps varie selon la machine et la charge.
