# Projet-de-python
 Implémentation d'un jeu de course de voitures en 2D, inspiré de Mario Kart et de Trackmania.

 ## Architecture: MVC
 - Modèle(M): Le modèle sait où sont les voitures, à quelle vitesse elles vont, à quoi ressemble le circuit, si un point de passage a été franchi, qui a gagné la course. Par contre, le modèle ne connaît ni le clavier ni l’écran : il ne dessine rien et ne lit aucune touche.
  
- Vue(V): Affichage. La vue lit l’état du modèle et le dessine à l’écran avec pygame. Attention, la vue ne modifie jamais le modèle, elle se contente de l’afficher.
 
- Contrôleur (C) : le lien entre l’utilisateur et le programme. Le contrôleur lit les événements du clavier, les traduit en actions sur le modèle et fait tourner la boucle principale du jeu.

## UML 

<img width="1536" height="1024" alt="Diagramme UML d’un jeu de course 2D" src="https://github.com/user-attachments/assets/9af3cb33-bd25-4bca-93d3-800d8f76f6fe" />


## Prérequis
- Python 3
- pip
- Pygame

## Installation


## Lancer


## Utilisation IA
- Explication d'utilisation de github sur VSCode 



## Tâches Hillary

## Tâches Janna

## Tâches Vanessa
- Dessiner les automates
- Gestion des commandes de déplacement des joueurs
- Faire en sorte que les voiture ne se roule pas dessus
- Mise en place du compte à rebours avant le départ (3,2,1,GO)
- Gestion du chronométrage de la course(afficher lorsqu'un joueur gagne)
- Afficher le vainqueur et le temps réalisé
- Pouvoir revenir sur le menu ou relancer une course lorsqu'une partie est terminée
- Gérer l'orientation des voitures lorsqu'il spawn au départ
- Poffinage des checpoints et des lignes d'arrivées, pour que ça soit sur une ligne plutôt qu'une case avec un drapeau



## Contributrices
- RANGASAMY Hillary 21306565
- BEKARI Janna 21305747
- WANG Vanessa 21301753
