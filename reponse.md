# Exercice 1 : Architecture MVC

## 1. Organisation du code

**pygame :** permet de créer la fenêtre, de gérer les événements et de dessiner.

### `main.py` : initialise et lance l'application.

**`controller.run()`** de `main.py` :
- Récupère les événements.
- Met à jour les données.
- Dessine le résultat.
- Recommence continuellement.

### `game_controller.py` : contient la boucle principale (`run`).

**Classe `GameController` :** responsable du déroulement général du jeu.

- `self.model = GameModel()` : crée un objet modèle à l'intérieur du contrôleur.
- `self.clock.tick(FPS)` : évite que le jeu tourne beaucoup trop rapidement sur un ordinateur puissant.

### `handle_keydown()` 

Vérifie dans quel état se trouve le jeu (2 états : `MENU` ou `RACING`) et permet ainsi de changer le comportement des touches selon l'écran actuel.

### `input_handler.py` 

Transforme les touches du clavier en actions compréhensibles par le reste du programme. Mais ne déplace pas la voiture : il transmet simplement les actions au contrôleur.

```python
# Fleche haut = accelerer
# Fleche bas = reculer
# Barre espace = freinage
```

### `game_model.py`

Crée la voiture et le circuit, puis met à jour la position de la voiture.

#### `car.py` : représente physiquement la voiture dans le jeu.

On multiplie `(x, y)` par `TILE_SIZE` parce que le circuit est constitué d'une grille.

**`get_rotated_sprite()` :**
- Prend l'image de la voiture.
- La fait pivoter selon son angle.
- Calcule son rectangle de position.
- Retourne l'image transformée et son rectangle.

#### `circuit.py`

Représente le circuit sous la forme d'une grille de cases.

#### `road_tile.py`

Représente une case individuelle du circuit.

**`get_sprite()` :**

Vérifie si une image existe déjà et si sa largeur correspond à la taille demandée. Si oui, on retourne directement l'image existante.

Sinon, on crée une nouvelle surface, on lui donne une couleur grise, puis on dessine une bordure. Enfin, on sauvegarde cette image dans `self.sprite`.

L'image est créée une première fois, puis réutilisée lors des affichages suivants.

On évite ainsi de reconstruire inutilement les images à chaque frame.

#### `game_view.py`

Utilise Pygame pour dessiner les éléments du jeu.

#### `constants.py`

Est un fichier de configuration partagé par le reste du programme.

### Questions sur l'architecture

- **Quel fichier lance le jeu ?** `main.py`
- **Où se trouve la boucle principale ?** `run()` de `game_controller.py`
- **Quelle classe représente la voiture ?** `Car`
- **Où sont stockées les positions et les vitesses ?** Dans `car.py`, dans le modèle.
- **Où sont détectées les touches ?** `input_handler.py`
- **Où est réalisé le dessin ?** `game_view.py`
- **Comment les classes communiquent-elles ?** Le contrôleur constitue le lien principal entre les différentes parties du programme.

## 2. Où implémenter le freinage et la marche arrière ?

- **Modèle :** dans `car.py`, on ajoute les méthodes permettant de freiner et de reculer, car la voiture gère sa propre vitesse et son déplacement.
- **Contrôleur :** dans `game_controller.py`, on ajoute les lignes de code permettant d'effectuer les nouvelles actions du joueur.
- **Gestion des entrées :** dans `input_handler.py`, on associe les touches du clavier au freinage et à la marche arrière.
- **Configuration :** on ajoute également dans `constants.py` une constante de freinage.

---

# Exercice 2 : Suivre l'exécution d'une frame

Une frame correspond à une itération de la boucle principale du jeu (60 FPS).

Donc, toutes les 0,0167 secondes environ, le programme exécute une nouvelle itération de `run()`.

## 1. Tableau détaillé des appels

| Ordre | Appel | Fichier / classe | Partie MVC | Rôle |
|---|---|---|---|---|
| 1 | `run()` | `GameController` | Contrôleur | Lance et exécute la boucle principale du jeu. |
| 2 | `handle_events()` | `GameController` | Contrôleur | Récupère et traite les événements. |
| 3 | `pygame.event.get()` | Pygame | Entrées | Récupère les événements en attente. |
| 4 | `update()` | `GameController` | Contrôleur | Coordonne la mise à jour du jeu. |
| 5 | `get_inputs()` | `InputHandler` | Contrôleur | Récupère les touches actuellement maintenues. |
| 6 | `pygame.key.get_pressed()` | Pygame | Entrées | Lit l'état actuel du clavier. |
| 7 | `apply_input()` | `GameController` | Contrôleur | Applique les actions du joueur à la voiture. |
| 8 | `accelerate()` | `Car` | Modèle | Augmente la vitesse de la voiture. |
| 9 | `GameModel.update()` | `GameModel` | Modèle | Met à jour les données du jeu. |
| 10 | `Car.update_position()` | `Car` | Modèle | Met à jour la position de la voiture en fonction de sa vitesse. |
| 11 | `render()` | `GameController` | Contrôleur | Demande à la vue de dessiner l'écran. |
| 12 | `draw()` | `GameView` | Vue | Gère l'affichage de l'écran. |
| 13 | `screen.fill()` | Pygame | Vue | Efface l'écran avec la couleur de fond. |
| 14 | `_draw_racing()` | `GameView` | Vue | Dessine le circuit et la voiture. |
| 15 | `RoadTile.get_sprite()` | `RoadTile` | Modèle* | Récupère le sprite de chaque case du circuit. |
| 16 | `screen.blit()` | Pygame | Vue | Affiche chaque case à l'écran. |
| 17 | `Car.get_rotated_sprite()` | `Car` | Modèle* | Prépare le sprite de la voiture en tenant compte de son angle. |
| 18 | `screen.blit()` | Pygame | Vue | Affiche la voiture à l'écran. |
| 19 | `pygame.display.flip()` | Pygame | Vue | Actualise l'affichage de l'écran. |
| 20 | `clock.tick(FPS)` | Pygame | Contrôleur | Limite la fréquence de la boucle à 60 FPS. |

## 2. Arbre des appels

```text
GameController.run()
|
|-- GameController.handle_events()
|   |
|   |-- pygame.event.get()
|
|-- GameController.update()
|   |
|   |-- InputHandler.get_inputs()
|   |   |
|   |   |-- pygame.key.get_pressed()
|   |
|   |-- GameController.apply_input()
|   |   |
|   |   |-- Car.accelerate()
|   |
|   |-- GameModel.update()
|       |
|       |-- Car.update_position()
|
|-- GameController.render()
|   |
|   |-- GameView.draw()
|       |
|       |-- screen.fill()
|       |
|       |-- GameView._draw_racing()
|           |
|           |-- Pour chaque case de la grille (192 cases) :
|           |   |
|           |   |-- RoadTile.get_sprite()
|           |   |
|           |   |-- screen.blit()
|           |
|           |-- Car.get_rotated_sprite()
|           |
|           |-- screen.blit()
|       |
|       |-- pygame.display.flip()
|
|-- clock.tick(FPS)
```

---

# Exercice 3 : Machines à états

## 1. Où est stocké l'état du jeu ?

L'état du jeu est stocké dans l'attribut `state` de la classe `GameModel`, dans le fichier `game_model.py`.

Les différents états sont définis dans le fichier `constants.py`, dans la classe `GameState`.

Il existe donc deux états dans le code de départ :

- `MENU` : le menu principal.
- `RACING` : l'écran de course.

## 2. Où l'état est-il modifié ?

Dans la classe `GameController`, dans le fichier `game_controller.py`.

La méthode `handle_keydown()` vérifie d'abord l'état actuel du jeu. Lorsque le jeu est dans le menu, la méthode `handle_menu_key()` traite les touches.


<img width="1536" height="1024" alt="French State Machine Diagrams for Game Menus" src="https://github.com/user-attachments/assets/b21aa4c8-ad47-4ecb-a4a9-93bef8fcfd8e" />


## 3. Implémenter la sélection du circuit

- Ajouter un attribut permettant de mémoriser le circuit sélectionné :

  `self.selected_track = 0` dans `game_model.py`.

Avec deux circuits, nous pouvons utiliser :

- `0` pour le circuit 1.
- `1` pour le circuit 2.

Les flèches gauche et droite permettront de modifier cette valeur :

- **Flèche droite :** passer au circuit suivant.
- **Flèche gauche :** revenir au circuit précédent.

Il faut également gérer les limites de la sélection pour éviter de sélectionner un circuit inexistant.

Lorsque le joueur appuie sur Entrée dans l'écran de sélection, le programme devra charger le circuit correspondant à `selected_track`, puis passer à l'état `RACING`.

---

# Exercice 4 : Concevoir les classes de votre programme

## 1. Les relations entre les classes

- **Composition :** représente une relation forte. Un objet est constitué d'autres objets qui dépendent de lui.
- **Agrégation :** représente une relation plus faible. Un objet regroupe ou utilise d'autres objets qui peuvent exister indépendamment.
- **Association :** représente simplement une relation entre deux classes.

## 2. Tableau des relations (existant et futur)

| Classe 1 | Relation | Classe 2 | Explication |
|---|---|---|---|
| `Circuit` | Composition | `RoadTile` | Un circuit est composé de plusieurs cases (`RoadTile`) organisées dans une grille. |
| `GameModel` | Agrégation | `Circuit` | Le modèle contient une référence vers le circuit actuellement chargé. |
| `GameModel` | Agrégation | `Car` | Le modèle contient une référence vers la voiture utilisée pendant la course. |
| `GameController` | Association | `GameModel` | Le contrôleur communique avec le modèle pour gérer les données et les états du jeu. |
| `GameController` | Association | `GameView` | Le contrôleur demande à la vue de dessiner l'écran. |
| `GameController` | Association | `InputHandler` | Le contrôleur utilise le gestionnaire d'entrées pour récupérer les commandes du joueur. |
| `GameView` | Association | `GameModel` | La vue lit les données du modèle pour afficher le menu, la sélection du circuit et la course. |
| `Car` | Héritage | `Vehicle` | La classe `Car` hérite des attributs et méthodes communs aux véhicules. |
| `RoadTile` | Héritage | `TrackElement` | La classe `RoadTile` hérite des caractéristiques communes aux éléments du circuit. |
| `AICar` | Héritage | `Vehicle` | Une future classe `AICar` pourra représenter une voiture contrôlée par l'intelligence artificielle. |
| `Checkpoint` | Héritage | `TrackElement` | Une future classe `Checkpoint` pourra représenter un point de passage du circuit. |
| `FinishLine` | Héritage | `TrackElement` | Une future classe `FinishLine` pourra représenter la ligne d'arrivée. |

**Remarque :** `Vehicle` et `TrackElement` sont des classes abstraites proposées. `AICar`, `Checkpoint` et `FinishLine` sont des extensions possibles qui ne sont pas encore implémentées.
