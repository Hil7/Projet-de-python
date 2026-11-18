# Systeme de decors

Les decors sont declares dans la cle optionnelle `decor` d'un fichier JSON de circuit.

```json
"decor": [
  {"code": "BR1", "col": 2, "row": 3},
  {"code": "B2", "col": 5, "row": 4},
  {"code": "F2", "col": 8, "row": 6, "width": 48, "height": 60}
]
```

- `code` : code present dans `model/decor_map.py`.
- `col` et `row` : case de la grille ou placer le decor.
- `width` et `height` : taille affichee en pixels (taille native du PNG par defaut).
- Pour un obstacle, `collision_width` et `collision_height` permettent d'ajuster la hitbox.

## Categories

- `obstacle` : gros rochers, arbres, cactus, troncs, murs et gros reliefs. Ces objets sont crees comme `Obstacle` et exposes dans `circuit.obstacles`.
- `visual` : fleurs, herbes, petits buissons, petits cailloux, fissures, trous, eau, feu, recoltes et autres details. Ces objets sont crees comme `Decor`.

Les obstacles disposent de `get_collision_rect()` qui renvoie `(x, y, largeur, hauteur)`. La detection de collision avec les voitures reste a brancher dans la physique du jeu.

## Codes disponibles

| Code | Image | Type |
|---|---|---|
| `B01R` | `Bush_01_result.png` | Visuel |
| `B02R` | `Bush_02_result.png` | Visuel |
| `B1` | `bush1.png` | Visuel |
| `B2` | `Bush2.png` | Visuel |
| `B3` | `Bush3.png` | Visuel |
| `B3R` | `Bush3_result.png` | Visuel |
| `B4` | `Bush4.png` | Visuel |
| `BR1` | `BigRock1.png` | Obstacle |
| `BR2` | `BigRock2.png` | Obstacle |
| `C` | `carrot.png` | Visuel |
| `C1` | `Cactus1.png` | Obstacle |
| `C12` | `Crack1.png` | Visuel |
| `C2` | `Chest.png` | Visuel |
| `C3` | `Corn.png` | Visuel |
| `CI` | `CrackIce.png` | Visuel |
| `DR` | `DarkRock.png` | Obstacle |
| `F` | `flower.png` | Visuel |
| `F1` | `Flowers1.png` | Visuel |
| `F1R` | `Forest1_result.png` | Visuel |
| `F2` | `Flower2.png` | Visuel |
| `F2R` | `Forest2_result.png` | Visuel |
| `F3` | `Flowers3.png` | Visuel |
| `F5` | `Flowers5.png` | Visuel |
| `F6` | `Flowers6.png` | Visuel |
| `FL` | `FireL.png` | Visuel |
| `FM` | `FireM.png` | Visuel |
| `FR` | `FireR.png` | Visuel |
| `FR2` | `Flowers_result.png` | Visuel |
| `G` | `Grass.png` | Visuel |
| `G1` | `Grass1.png` | Visuel |
| `G2` | `Grass2.png` | Visuel |
| `G3` | `Grass3.png` | Visuel |
| `G4` | `Grass4.png` | Visuel |
| `G5` | `Grass5.png` | Visuel |
| `G6` | `Ground.png` | Visuel |
| `GF` | `Grass_flower.png` | Visuel |
| `GH` | `GrassH.png` | Visuel |
| `H1` | `Hole1.png` | Visuel |
| `H2` | `Hole2.png` | Visuel |
| `H3` | `Hole3.png` | Visuel |
| `IC` | `Ice crack.png` | Visuel |
| `ILR` | `Ice_lake_result.png` | Visuel |
| `IR` | `Island_result.png` | Visuel |
| `IR2R` | `Ice_rock2_result.png` | Obstacle |
| `IR2R2` | `Ice_rocks2_result.png` | Obstacle |
| `IRR` | `Ice_rock_result.png` | Obstacle |
| `IRR2` | `Ice_rocks_result.png` | Obstacle |
| `IT2R` | `Ice_tree2_result.png` | Obstacle |
| `ITR` | `Ice_tree_result.png` | Obstacle |
| `L` | `Lava.png` | Visuel |
| `L1` | `Lake1.png` | Visuel |
| `L12` | `Leaves1.png` | Visuel |
| `L2` | `Lake2.png` | Visuel |
| `LGR` | `Lake_grass_result.png` | Visuel |
| `LR` | `LavaRock.png` | Obstacle |
| `LR2` | `Long_rock.png` | Obstacle |
| `M` | `Mushroom.png` | Visuel |
| `M2` | `Mushroom2.png` | Visuel |
| `P1` | `Pebbles1.png` | Visuel |
| `P2` | `Pebbles2.png` | Visuel |
| `P3` | `Pebbles3.png` | Visuel |
| `P4` | `Pebbles4.png` | Visuel |
| `P5` | `Pebbles5.png` | Visuel |
| `R` | `Rockycrack.png` | Visuel |
| `R01R` | `Rock_01_result.png` | Visuel |
| `R02R` | `Rock_02_result.png` | Visuel |
| `R3` | `Rock3.png` | Obstacle |
| `R4` | `Rock4.png` | Obstacle |
| `S1` | `Soilcrack1.png` | Visuel |
| `S2` | `Soilcrack2.png` | Visuel |
| `S6R` | `stone_6_result.png` | Obstacle |
| `SB1R` | `Soil_bush1_result.png` | Visuel |
| `SBR` | `Soil_bush_result.png` | Visuel |
| `SG` | `Soil_grass.png` | Visuel |
| `SR1` | `SingleRock1.png` | Visuel |
| `SR2` | `SingleRock2.png` | Visuel |
| `SR3` | `SingleRock3.png` | Obstacle |
| `T` | `Tinyplant.png` | Visuel |
| `T01R` | `Tree_01_result.png` | Obstacle |
| `T02R` | `Tree_02_result.png` | Obstacle |
| `T1` | `Tinywall1.png` | Obstacle |
| `T12` | `Trunk1.png` | Obstacle |
| `T1R` | `Tree1_result.png` | Obstacle |
| `T2` | `Tinyplant2.png` | Visuel |
| `T22` | `Tinytree2.png` | Obstacle |
| `T23` | `Trunk2.png` | Obstacle |
| `T2R` | `Tree2_result.png` | Obstacle |
| `T3` | `Tinytree3.png` | Obstacle |
| `T32` | `Trunk3.png` | Obstacle |
| `T3R` | `Tree3_result.png` | Obstacle |
| `T4` | `Tomato.png` | Visuel |
| `TH1` | `TinyHill1.png` | Obstacle |
| `TH2` | `TinyHill2.png` | Obstacle |
| `TH3` | `TinyHill3.png` | Obstacle |
| `TT` | `TinyTree.png` | Obstacle |
| `WH2R` | `WallH2_result.png` | Obstacle |
| `WHR` | `Wall_h_result.png` | Obstacle |
| `WHR2` | `WallH_result.png` | Obstacle |
| `WLVR` | `Wall_long_V_result.png` | Obstacle |
| `WR` | `Water_rock.png` | Obstacle |
| `WVR` | `Wall_V_result.png` | Obstacle |
