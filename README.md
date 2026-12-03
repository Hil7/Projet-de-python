# Jeu de course automobile 2D

Jeu de course automobile à deux joueurs développé en Python avec **Pygame**, inspiré de *Mario Kart* et de *Trackmania*. Le projet propose plusieurs circuits, différents types de terrains ayant leurs propres propriétés physiques, des objets utilisables pendant les courses et un système de manches avec classement cumulatif.

Le projet suit une architecture **MVC (Modèle, Vue, Contrôleur)** afin de séparer la logique du jeu, son affichage et la gestion des interactions.

---

## Installation et lancement

### Prérequis

- Python 3.9 ou une version ultérieure
- `pip`
- Pygame
- Pillow (uniquement pour l'outil facultatif `grille.py`)

### Installation des dépendances

Depuis le dossier du projet, exécutez :

```bash
python -m pip install -r requirements.txt
```

### Lancement du jeu

```bash
python main.py
```

### Outils externes

- **Tiled** : utilisé pour créer les différentes cartes de 16 × 12 tuiles (`Tile Size = 64`).
- **XnConvert** : utilisé pour redimensionner en 64 × 64 pixels les groupes d'images de décors ayant des dimensions différentes.

---

## Déroulement du jeu

### Navigation et sélection

1. Dans le menu principal, appuyez sur **Entrée** pour accéder à la sélection des circuits.
2. Utilisez les **flèches gauche et droite** pour choisir un circuit, puis validez avec **Entrée**.
3. Chaque joueur saisit son nom : le joueur 1 en premier, puis le joueur 2. La touche **Tab** permet de changer de champ et **Retour arrière** d'effacer.
4. Les joueurs choisissent ensuite leur voiture :
   - Joueur 1 : flèches gauche et droite.
   - Joueur 2 : Q et D.
5. Appuyez sur **Entrée** pour lancer le compte à rebours (3, 2, 1, GO).

Les noms des joueurs et leurs scores cumulés sont conservés pendant toute la session, même lorsqu'ils changent de circuit ou relancent une partie.

La touche **Échap** permet de revenir à l'écran précédent ou au menu selon l'écran affiché.

### Commandes pendant la course

| Action | Joueur 1 | Joueur 2 |
|---|---|---|
| Accélérer | Flèche haut | Z |
| Reculer | Flèche bas | S |
| Tourner à gauche | Flèche gauche | Q |
| Tourner à droite | Flèche droite | D |
| Freiner | Ctrl droit | Ctrl gauche |
| Utiliser un objet | M | F |
| Se débloquer | Retour arrière | R |
| Afficher/masquer les hitboxes | F3 | F3 |

Le dérapage est généré automatiquement lorsque la voiture prend un virage à vitesse suffisante. Il dépend notamment de la vitesse et des propriétés physiques du terrain.

### Règles des manches

- **Validation d'un tour** : chaque joueur doit franchir tous les checkpoints (drapeaux jaunes) dans l'ordre, puis traverser la ligne d'arrivée.
- **Première manche** : les joueurs commencent sur leurs positions de départ habituelles.
- **Deuxième manche** : les positions de départ des deux joueurs sont inversées.
- **Troisième manche** : si chaque joueur remporte une manche (score de 1-1), une troisième manche décisive est lancée avec une attribution aléatoire des positions de départ.
- **Victoire du match** : le premier joueur à remporter deux manches gagne le match.

Chaque manche correspond à un seul tour sur tous les circuits (`"laps": 1` dans les fichiers JSON). Un compte à rebours est affiché avant le début de chaque manche.

Après les deux ou trois manches :
- **Entrée** : rejouer le circuit.
- **Échap** : revenir au menu principal.

Chaque manche gagnée ajoute une victoire au score général du joueur. Les scores sont conservés pendant toute la session, même lorsque les joueurs changent de circuit ou relancent une partie.

Depuis le menu principal, appuyez sur **Échap** pour afficher le classement cumulé de la session ainsi que le vainqueur. Appuyez ensuite sur **Entrée** ou **Échap** pour fermer le jeu.

---

## Architecture du projet : MVC

Le projet repose sur une architecture Modèle-Vue-Contrôleur.

- **Modèle (M)** : gère les données et la logique du jeu. Il connaît notamment la position et la vitesse des voitures, les circuits, les terrains, les checkpoints, les collisions, les objets et l'état de la course. Il ne connaît ni le clavier ni l'écran.
- **Vue (V)** : gère l'affichage avec Pygame. Elle affiche les menus, les circuits, les voitures, les informations de course et les résultats à partir des données du modèle, sans modifier directement son état.
- **Contrôleur (C)** : fait le lien entre le joueur et le programme. Il récupère les événements du clavier, les traduit en actions et orchestre la boucle principale du jeu.

### Organisation des fichiers

```text
.
├── boost/                  # Images des objets et des boosts
├── cars/                   # Images des voitures
├── circuit/                # Fichiers JSON des circuits
├── controller/             # Contrôleur et boucle de jeu
├── fond_png/               # Images de fond des circuits
├── grille_map/             # Images des circuits avec grille de coordonnées
├── model/                  # Logique et données du jeu
│   ├── blocks/             # Départs, checkpoints et arrivée
│   └── items/              # Objets utilisables et objets déposés
├── terrains/               # Textures des différents terrains
├── view/                   # Interfaces et affichage Pygame
├── constants.py            # Dimensions, couleurs et paramètres communs
├── grille.py               # Outil facultatif de génération de grille
├── requirements.txt        # Dépendances Python
└── main.py                 # Point d'entrée du programme
```

---

## Création et configuration des circuits

Les circuits sont définis dans des fichiers JSON situés dans le dossier `circuit/`.

Chaque fichier contient notamment :

- `name` : nom du circuit.
- `level` : niveau du circuit.
- `difficulty` : difficulté affichée dans la sélection.
- `laps` : nombre de tours nécessaires pour terminer une manche.
- `background` : chemin de l'image de fond du circuit.
- `void_color` : couleur RGB utilisée pour les cases vides.
- `grid` : matrice représentant les différents types de terrain.
- `blocks` : positions des départs, checkpoints, ligne d'arrivée et blocs d'objets.

### 1. Créer la carte

1. **Avec Tiled** : créer le terrain dans Tiled, puis exporter la carte en image et placer le fichier dans `fond_png/`.
2. **Avec un fichier JSON** : définir la matrice `grid` en utilisant les codes de `terrain_map.py`.

La grille utilisée par le jeu comporte quant à elle **32 colonnes × 24 lignes**, avec des cases de **32 × 32 pixels**. Les deux représentations correspondent donc aux mêmes dimensions globales.

### 2. Les différents types de terrain

Les codes sont définis dans `model/terrain_map.py`.

| Code | Terrain | Comportement |
|---|---|---|
| `R` | Route (Road) | Bonne adhérence et bonne traction |
| `G` | Herbe (Grass) | Adhérence et traction réduites |
| `S` | Terre (Soil) | Comportement intermédiaire |
| `I` | Glace (Ice) | Faible adhérence et dérapage important |
| `W` | Eau (Water) | Très faible adhérence et traction |
| `X` | Mur invisible (Wall) | Bloque les voitures |
| `V` | Vide (Void) | Replace la voiture au dernier checkpoint valide |

Chaque type de terrain possède sa propre image dans le dossier `terrains/`, à l'exception de `V` et `X`.

- `V` utilise la couleur RGB définie par `void_color` dans le JSON du circuit.
- `X` est invisible à l'écran et sert uniquement à gérer les collisions.

### 3. Ajouter les blocs spéciaux

Dans la section `blocks` du JSON, il est possible de définir :

- `starting_blocks` : positions de départ des deux joueurs.
- `checkpoints` : positions des checkpoints à franchir dans l'ordre.
- `finish_line` : position de la ligne d'arrivée.
- `item_blocks` : positions des blocs permettant d'obtenir des objets.

Exemple :

```json
"blocks": {
  "starting_blocks": [
    {"player": 1, "col": 3, "row": 7,"angle":180},
    {"player": 2, "col": 4, "row": 7,"angle":180}
  ],
  "checkpoints": [
    { "id": 1, "col": 12, "row": 5 },
    { "id": 2, "col": 2, "row": 8 }
  ],
  "finish_line": {
    "col": 3,
    "row": 1
  },
  "item_blocks": [
    { "col": 6, "row": 1 },
    { "col": 8, "row": 8 }
  ]
}
```

Les coordonnées `col` et `row` correspondent respectivement à la colonne et à la ligne de la grille logique.

L'angle dans `starting_blocks` permet de changer l'orientation de la voiture par rapport au point de départ.

### 4. Ajouter les cases de collision

Le code `X` représente un mur invisible qui empêche les voitures de traverser certaines zones du circuit.

- Les cases `X` sont directement inscrites dans la matrice `grid` du circuit.
- Leur définition se trouve dans `model/terrain_map.py`.
- Leur gestion est assurée par `model/collision_manager.py`.

La collision est vérifiée à partir de la hitbox de chaque voiture. Lorsqu'une collision est détectée, la voiture est replacée à sa position précédente et sa vitesse est amortie.

### 5. Outil de génération de grille

Le fichier `grille.py` permet de superposer une grille numérotée sur une image de circuit afin de faciliter le repérage des coordonnées exactes des cases.

Pour l'utiliser :

1. Modifier si nécessaire les chemins des images dans le bloc `if __name__ == "__main__":`.
2. Exécuter :

```bash
python grille.py
```

3. L'image générée est enregistrée dans `grille_map/`.

Cet outil utilise Pillow et permet notamment de repérer les positions des checkpoints, des départs, des blocs d'objets et des cases de collision.

---

## Physique des terrains

Chaque terrain possède trois propriétés physiques définies dans les classes correspondantes du dossier `model/` :

- **Grip (adhérence)** : détermine à quelle vitesse la direction du mouvement suit l'orientation de la voiture. Plus la valeur est élevée, moins la voiture glisse latéralement.
- **Friction (frottement)** : influence le ralentissement naturel de la voiture et l'efficacité du freinage.
- **Traction (motricité)** : détermine l'efficacité de l'accélération et de la marche arrière.

Ces propriétés sont définies par des valeurs comprises entre 0 et 1.

Elles permettent de différencier le comportement des voitures selon les surfaces parcourues :

- Sur la route, la voiture bénéficie d'une conduite plus précise et d'une meilleure maîtrise.
- Sur l'herbe et la terre, les performances et l'adhérence sont réduites.
- Sur la glace, la voiture conserve davantage son élan et peut fortement déraper dans les virages.
- Sur l'eau, la très faible adhérence et la traction réduite donnent une sensation de glissement et de flottement.

Le comportement physique dépend donc directement du terrain sur lequel se trouve la voiture.

---

## Objets disponibles

Plusieurs objets peuvent être utilisés pendant les courses.

1. **Banane** : déposée derrière la voiture selon son orientation. Un délai de sécurité de 25 frames évite que le joueur qui la dépose ne la touche immédiatement. Lorsqu'une autre voiture glisse dessus, elle est ralentie et un effet visuel orange apparaît.

2. **Bombe** : affiche un compte à rebours avant son explosion. Les voitures touchées par l'explosion peuvent être immobilisées. Un contour rouge permet de visualiser l'effet.

3. **Carapace bleue** : est lancée depuis la voiture du joueur qui l'utilise et poursuit la voiture adverse. À l'impact, elle immobilise la cible et déclenche un effet visuel rouge.

4. **Étoile** : protège temporairement la voiture contre les effets des autres objets. Un contour jaune indique que la protection est active.

5. **Champignon** : augmente temporairement la vitesse de la voiture. Un contour bleu indique l'activation du boost.

---

## Débogage

Pendant une course, appuyez sur **F3** pour afficher ou masquer les hitboxes.

Cet affichage permet notamment de vérifier :

- La taille et la position des hitboxes des voitures.
- L'alignement des voitures avec les cases du circuit.
- Les collisions avec les cases `X`.
- Le comportement des zones de collision.

Les hitboxes des voitures et leurs zones de collision sont affichées en vert.

---

## Tâches réalisées

### Janna

- Création des différentes maps et circuits.
- Ajout de plusieurs modèles de voitures et intégration de la deuxième voiture.
- Mise en place du dérapage et ajustement du comportement physique des voitures.
- Amélioration de l'esthétique des menus et des écrans du jeu.

### Hillary

- Développement et gestion des circuits et des différents terrains.
- Gestion des checkpoints et des blocs spéciaux.
- Mise en place des collisions avec les cases de mur `X`.
- Développement et intégration des objets et des boosts.
- Participation à la gestion des commandes, du contrôleur et aux tests.
- Participation à l'intégration et à l'organisation du projet.

### Vanessa

- Conception des automates.
- Gestion des commandes de déplacement des joueurs.
- Mise en place du compte à rebours avant le départ (3, 2, 1, GO).
- Gestion de l'orientation des voitures au départ.
- Gestion des collisions entre les voitures.
- Gestion de l'affichage des vainqueurs
- Amélioration des checkpoints et de la lignes d'arrivée

---

## Utilisation de l'IA

L'intelligence artificielle a été utilisée comme outil d'assistance au développement du projet pour :

1. Structurer et comprendre les différentes étapes de développement du jeu.
2. Générer du code répétitif, notamment certaines entrées de `decor_map.py`, avec vérification et tests manuels du code généré.
3. Aider au débogage et à la recherche d'erreurs.
4. Vérifier et corriger la grammaire et l'orthographe de la documentation.

---

## Ressources utilisées

### Tuiles pour les circuits

- https://craftpix.net/freebies/free-race-track-2d-game-tile-set/
- https://hyptosis.itch.io/all-extreme-rpg-grass
- https://beast-pixels.itch.io/overworld-tileset-grass-biome

### Tuiles et éléments graphiques pour les menus

- https://glintapps.itch.io/cozy-ui-kit-lite-free

### Polices d'écriture

- https://www.dafont.com/fr/pixelta.font
- https://www.dafont.com/fr/dogica.font

---

## Contributrices

- **RANGASAMY Hillary** (21306565)
- **BEKARI Janna** (21305747)
- **WANG Vanessa** (21301753)
