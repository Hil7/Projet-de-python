# Jeu de course automobile 2D

Jeu de course à deux joueurs développé en Python avec **Pygame**. Le projet suit une architecture MVC (modèle, vue, contrôleur) et propose plusieurs circuits, des terrains aux propriétés physiques différentes, des objets et un système de manches.

## Installation et lancement

Prérequis : **Python 3.9 ou une version ultérieure**.

Depuis le dossier du projet :

```bash
python -m pip install -r requirements.txt
python main.py
```

`Pillow` est utilisé uniquement par l outil facultatif `grille.py`, qui permet de générer une grille de coordonnées sur une image de circuit.

## Déroulement d une partie

1. Dans le menu, appuyez sur **Entrée**.
2. Choisissez un circuit avec les flèches directionnelles, puis validez avec **Entrée**.
3. Saisissez le nom du joueur 1, validez, puis saisissez celui du joueur 2. La touche **Tab** permet de changer de champ et **Retour arrière** d effacer.
4. Choisissez les voitures : flèches gauche/droite pour le joueur 1, **Q/D** pour le joueur 2.
5. Appuyez sur **Entrée** pour lancer le compte à rebours.

Les noms et les scores cumulés sont conservés pendant la session.

## Commandes pendant la course

| Action | Joueur 1 | Joueur 2 |
|---|---|---|
| Accélérer | Flèche haut | Z |
| Reculer | Flèche bas | S |
| Tourner | Flèches gauche/droite | Q / D |
| Freiner | Ctrl droit | Ctrl gauche |
| Utiliser l objet | M | F |
| Se débloquer | Retour arrière | R |
| Déraper (frein à main) | Maj droite | Maj gauche |
| Afficher/masquer les hitboxes | F3 | F3 |

**Échap** permet de revenir à l écran précédent ou au menu selon l écran affiché.

## Règles des manches

- Chaque circuit définit son nombre de tours dans son fichier JSON (`laps`). Les circuits livrés sont configurés pour un tour par manche.
- Une partie se joue en deux manches. Les positions de départ sont inversées pour la deuxième manche.
- Si chaque joueur remporte une manche, une troisième manche décisive est lancée avec un ordre de départ choisi aléatoirement.
- Le vainqueur de chaque manche gagne un point au score du match.
- Après le match, **Entrée** permet de rejouer le circuit et **Échap** de revenir au menu.
- Depuis le menu, **Échap** affiche le classement cumulé de la session. Appuyez ensuite sur **Entrée** ou **Échap** pour fermer le jeu.

Pour valider un tour, chaque joueur doit franchir tous les points de contrôle dans l ordre, puis traverser la ligne d arrivée.

## Architecture du projet

```text
.
├── boost/                 # Images des objets
├── cars/                  # Images des voitures
├── circuit/               # Définition JSON des circuits
├── controller/            # Boucle de jeu et commandes clavier
├── fond_png/              # Images de fond des circuits
├── grille_map/            # Images avec grille de coordonnées
├── model/                 # Physique, circuits, collisions et règles
│   ├── blocks/            # Départ, points de contrôle et arrivée
│   └── items/              # Objets utilisables et objets déposés
├── terrains/              # Textures des terrains
├── view/                  # Affichage Pygame
├── constants.py           # Dimensions, couleurs et paramètres communs
├── grille.py              # Outil facultatif de génération de grille
└── main.py                # Point d entrée
```

- **Modèle** : conserve l état de la partie, les voitures, les circuits, les terrains, les collisions et les objets.
- **Vue** : affiche les menus, les circuits, les voitures, les informations de course et les résultats.
- **Contrôleur** : traite les événements, traduit les commandes et orchestre les mises à jour.

## Ajouter ou modifier un circuit

Les circuits sont définis dans `circuit/*.json`. Chaque fichier contient notamment :

- `name`, `level`, `difficulty` et `laps` : informations affichées dans la sélection ;
- `background` : chemin de l image de fond ;
- `void_color` : couleur RGB utilisée pour les cases vides ;
- `grid` : matrice des types de terrain ;
- `blocks` : positions de départ, points de contrôle, ligne d arrivée et blocs d objets.

La grille des circuits fournis comporte **32 colonnes et 24 lignes**, avec des cases de **32 × 32 pixels**.

Codes de terrain :

| Code | Terrain | Comportement |
|---|---|---|
| `R` | Route | Adhérence et traction élevées |
| `G` | Herbe | Adhérence et traction réduites |
| `S` | Terre | Comportement intermédiaire |
| `I` | Glace | Faible adhérence, dérapage important |
| `W` | Eau | Très faible adhérence et traction |
| `X` | Mur invisible | Bloque les voitures |
| `V` | Vide | Replace la voiture au dernier point de contrôle valide |

Les valeurs physiques (`grip`, `friction`, `traction`) sont définies dans les classes de terrain du dossier `model/`.

### Outil de grille

Pour générer une image quadrillée, modifiez si nécessaire les chemins dans le bloc `if __name__ == "__main__":` de `grille.py`, puis exécutez :

```bash
python grille.py
```

L image générée est enregistrée dans `grille_map/`.

## Objets disponibles

- **Champignon** : augmente temporairement la vitesse.
- **Banane** : ralentit une voiture qui la touche.
- **Bombe** : explose après un compte à rebours et peut immobiliser les voitures proches.
- **Étoile** : rend temporairement la voiture invulnérable aux effets des objets.
- **Carapace bleue** : poursuit la voiture adverse et l immobilise en cas d impact.

## Débogage

Pendant une course, appuyez sur **F3** pour afficher ou masquer les hitboxes des voitures. Cet affichage permet de vérifier les collisions avec les cases `X`.

## Contributrices

- Hillary Rangasamy
- Janna Bekari
- Vanessa Wang
