# Projet de Python

Implémentation d'un jeu de course de voitures en 2D avec **Pygame**, inspiré de *Mario Kart* et de *Trackmania*.


## Prérequis

- Python 3
- `pip`
- `pygame`


## Installation des outils externes

- **Tiled** : pour créer les différentes cartes de **16 × 12** tuiles (`Tile Size = 64`).
- **XnConvert** : pour redimensionner en **64 × 64** les groupes d'images de décors de tailles différentes.


## Architecture : MVC

- **Modèle (M)** : connaît la position des voitures, leur vitesse, la structure du circuit, l'état des checkpoints franchis et le vainqueur de la course. Il ne connaît ni le clavier ni l'écran : il ne dessine rien et ne lit aucune touche.
- **Vue (V)** : gère l'affichage avec `pygame`. Elle lit l'état du modèle et le dessine à l'écran sans jamais le modifier.
- **Contrôleur (C)** : fait le lien entre l'utilisateur et le programme. Il lit les événements du clavier, les traduit en actions sur le modèle et exécute la boucle principale du jeu.


## Déroulement du jeu

### Navigation et contrôles

Appuyez sur **Entrée** pour accéder à la liste des terrains disponibles, utilisez les **flèches** pour choisir un circuit, puis appuyez sur **Entrée** pour lancer la course. **Echap** pour sortir du map.

JOUEUR 1:                                                           JOUEUR 2:
Fleche haut : accelerer,                                            Z : accelerer
Fleche bas : reculer,                                               S : reculer
Fleches gauche/droite : tourner,                                    Q / D : tourner
Espace : freiner,                                                   Shift gauche : freiner
E : utiliser un boost,                                              F : utiliser un boost
R : débloquer                                                       Backspace : débloquer

### Règles de course et tours

- **Validation d'un tour** : le joueur doit franchir tous les checkpoints (drapeaux jaunes) **dans l'ordre**, puis passer la **case** d'arrivée.
- **Enchaînement des manches** : dès qu'un joueur termine un tour, la manche s'arrête, le gagnant du tour s'affiche à l'écran, puis la course se réinitialise pour le tour suivant.
- **Nombre de tours et départage** : chaque circuit se joue en **2 tours**, avec inversion des positions de départ au 2e tour pour garantir l'équité. En cas d'égalité (**1 point chacun**), un **3e tour** est lancé avec des positions de départ choisies aléatoirement entre les deux emplacements.


## Création et configuration des circuits

Chaque carte repose sur une grille de **16 colonnes × 12 lignes** (`64 px` par case). L'outil `grille.py` permet de superposer une grille numérotée sur une image et d'enregistrer le résultat dans `grille_map`, ce qui facilite le repérage des coordonnées exactes pour placer les blocs, obstacles et décors.

Une fois les fichiers JSON prêts, `game_view.py` assemble et affiche le circuit.

### 1. Créer la carte (terrains)

Deux méthodes sont possibles :

1. **Via Tiled** : créer le terrain dans Tiled, l'exporter en image, puis placer le fichier dans le dossier `fond_png`.
2. **Via un fichier `.json`** : définir une matrice `grid` de **16 colonnes × 12 lignes** à l'aide des codes du dictionnaire `terrain_map.py`.

> **Important :** même avec la méthode Tiled, la matrice `grid` reste nécessaire pour que la voiture détecte le type de sol et adapte sa physique (adhérence, dérapages, etc.).

Types de terrain (`terrain_map.py`) :

- `R` : Route (*Road*)
- `I` : Glace (*Ice*)
- `G` : Herbe (*Grass*)
- `W` : Eau (*Water*)
- `S` : Terre (*Soil*)
- `K` : Roche (*Rocky*)
- `V` : Vide (*Void*) — téléporte la voiture au dernier checkpoint franchi, ou au point de départ si aucun checkpoint n'a encore été validé.

Chaque type de terrain possède son image dans `terrains`, sauf `V` (case vide) qui utilise la couleur RGB définie par `void_color` dans le JSON du circuit :

```json
{
  "void_color": [0, 0, 0],
  "grid": [
    ["G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G"],
    ["G", "G", "G", "R", "R", "R", "R", "R", "R", "R", "R", "R", "R", "G", "G", "G"],
    ["G", "G", "G", "R", "R", "R", "R", "R", "R", "R", "R", "R", "R", "G", "G", "G"],
    ["G", "G", "G", "R", "R", "G", "G", "G", "G", "G", "G", "R", "R", "G", "G", "G"],
    ["G", "G", "G", "R", "R", "G", "G", "G", "G", "G", "G", "R", "R", "G", "G", "G"],
    ["G", "G", "G", "R", "R", "G", "G", "G", "G", "G", "G", "R", "R", "G", "G", "G"],
    ["G", "G", "G", "R", "R", "G", "G", "G", "G", "G", "G", "R", "R", "G", "G", "G"],
    ["G", "G", "G", "R", "R", "G", "G", "G", "G", "G", "G", "R", "R", "G", "G", "G"],
    ["G", "G", "G", "R", "R", "R", "R", "R", "R", "R", "R", "R", "R", "G", "G", "G"],
    ["G", "G", "G", "R", "R", "R", "R", "R", "R", "R", "R", "R", "R", "G", "G", "G"],
    ["G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G"],
    ["G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G", "G"]
  ]
}
```

### 2. Ajouter les blocs spéciaux

Dans la section `blocks` du JSON du circuit, renseignez :

- Les positions de départ des 2 joueurs (`starting_blocks`)
- Les checkpoints ordonnés (`checkpoints`)
- La ligne d'arrivée (`finish_line`)
- Les cases de boost (`item_blocks`)

Exemple :

```json
"blocks": {
  "starting_blocks": [
    { "player": 1, "col": 4, "row": 2 },
    { "player": 2, "col": 3, "row": 2 }
  ],
  "checkpoints": [
    { "id": 1, "col": 12, "row": 5 },
    { "id": 2, "col": 2, "row": 8 }
  ],
  "finish_line": { "col": 3, "row": 1 },
  "item_blocks": [
    { "col": 6, "row": 1 },
    { "col": 8, "row": 8 }
  ]
}
```

### 3. Ajouter les obstacles

Le fichier `decor_map.py` regroupe environ une centaine d'entrées réparties entre **obstacles** (avec collision) et **décors visuels** (`_visual`, sans collision).

Exemples dans `decor_map.py` :

```python
"R": _visual("Rockycrack", "Rockycrack.png"),
"R01R": _obstacle("Rock_01_result", "Rock_01_result.png", collision_width=45, collision_height=35),
```

- `width` et `height` correspondent aux dimensions de la hitbox (et non à la taille du sprite).
- Trois formes de collision existent : rectangulaire, circulaire et carrée.
- Les décalages (`offset_x`, `offset_y`) sont exprimés en pixels par rapport au centre de la case :
  - `offset_x` : positif vers la droite (`5`), négatif vers la gauche (`-5`).
  - `offset_y` : positif vers le bas (`3`), négatif vers le haut (`-3`).

Exemple dans le fichier JSON des obstacles :

```json
{
  {"code": "WHR", "col": 3, "row": 0, "collision": {"width": 40, "height": 10, "offset_x": 0, "offset_y": 6}},
        
}
```

### 4. Ajouter les décors (méthode JSON)

Si vous construisez le circuit via JSON, utilisez les éléments de type `visual` de `decor_map.py` dans un fichier JSON dédié aux décors. Ces éléments n'ont aucune collision. Si `width` et `height` sont précisés, ils définissent la taille d'affichage du décor :

```json
"decorations": [
  { "code": "B1", "col": 0, "row": 1 },
  { "code": "B1", "col": 0, "row": 2 },
  { "code": "B1", "col": 1, "row": 1 },
  { "code": "B1", "col": 1, "row": 2 },
  { "code": "F1", "col": 2, "row": 3, "width": 48, "height": 48 },
  { "code": "F1", "col": 0, "row": 7, "width": 48, "height": 48 },
  { "code": "F2", "col": 5, "row": 11 }
]
```


## Collisions et débogage

`model/collision_manager.py` vérifie l'intersection entre la hitbox de chaque voiture et les hitboxes des obstacles (formes rectangulaires et circulaires). En cas de contact, la voiture est replacée à sa position précédente et sa vitesse est annulée.

- **Touche `F3`** : affiche ou masque les hitboxes pendant la course (**rouge** pour les obstacles, **vert** pour les voitures), pratique pour vérifier l'alignement et la taille des zones de collision.


## Boosts et objets

1. **Banane** : déposée derrière la voiture selon son orientation, avec un délai de sécurité de **25 frames** pour éviter que le lanceur ne la touche immédiatement. Lorsqu'une voiture glisse dessus, elle est ralentie, entourée d'un **cercle orange**, et un message s'affiche dans le terminal.
2. **Bombe** : affiche un compte à rebours au-dessus d'elle. Lorsqu'une voiture est immobilisée par l'explosion, un **contour rouge** entoure la bombe et la voiture.
3. **Carapace bleue** : part de la voiture qui l'active et envoie une bombe vers la voiture adverse. À l'impact, elle immobilise la cible et l'entoure d'un **contour rouge**.
4. **Étoile** : protège contre les effets des objets et entoure la voiture d'un contour **jaune**.
5. **Champignon** : augmente la vitesse de la voiture et l'entoure d'un contour **bleu**.



## Utilisation de l'IA

L'IA a été utilisée pour :

1. Structurer et comprendre les étapes de développement du jeu.
2. Générer du code répétitif (notamment certaines entrées de `decor_map.py`), tout en vérifiant et testant manuellement chaque portion de code.
3. Aider au débogage.
4. Vérification de grammaires



## Contributrices

- RANGASAMY Hillary (21306565)
- BEKARI Janna (21305747)
- WANG Vanessa (21301753)
















## Deroulement du jeu

On utilise Enter pour acceder au liste des differents terrains disponible.

Les fleches pour choisir le terrain et cliquer sur enter pour acceder au map.

Chaque joueur a ses propres touche specifique pour jouer:



Chaque map a droit a 2 tours, pour le deuxieme les deux voitures changent de positions de depart pour etre equitable. Si les 2 ont 1 points, un troisime tours est generer est la position des voiture est choisit aleatoire entre les 2 points de depart.

Pour completer un tour, le jouer doit rouler sur tout les cases checkpoints(les drapeaux jaune) **en ordre** puis se diriger vers la case du drapeau fin.

Des qu'un voiture a completer tout ca, le tour s'arrete est lecran affiche le joueur qui a remporter le tour avant de se reinitialiser pour le deuxieme tour comme prevue.


## Utilisation de IA

1. Pour comprendre les etapes a realiser pour faire le jeu
2. Pour les codes redondant, specialement pour le dictionaire de decor_map. Tous les codes recus de l'IA ont ete revus est teste pour s'assurer que ca fonctionaient correctement.
3. Pour debugger.

## Contributrices
- RANGASAMY Hillary 21306565
- BEKARI Janna 21305747
- WANG Vanessa 21301753

