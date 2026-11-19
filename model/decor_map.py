
# Codes courts et memorisables pour les decors des circuits.
# Chaque code pointe vers une image, sa taille native, une categorie et une collision.

def _visual(name, image, width=64, height=64):
    return {
        "name": name,
        "type": "visual",
        "image": f"decor/{image}",
        "width": width,
        "height": height,
        "collision": {
            "type": "none"
        }
    }


def _obstacle(name, image, width=64, height=64,
              collision_type="rect", collision_width=40,
              collision_height=35):
    return {
        "name": name,
        "type": "obstacle",
        "image": f"decor/{image}",
        "width": width,
        "height": height,
        "collision": {
            "type": collision_type,
            "width": collision_width,
            "height": collision_height
        } if collision_type == "rect" else {
            "type": collision_type,
            "radius": collision_width
        } if collision_type == "circle" else {
            "type": "none"
        }
    }


DECOR_MAPPING = {

    # Buissons
    "B01R": _visual("Bush_01_result", "Bush_01_result.png", 64, 57),
    "B02R": _visual("Bush_02_result", "Bush_02_result.png", 64, 55),
    "B1": _visual("bush1", "bush1.png"),
    "B2": _visual("Bush2", "Bush2.png"),
    "B3": _visual("Bush3", "Bush3.png"),
    "B3R": _visual("Bush3_result", "Bush3_result.png", 64, 62),
    "B4": _visual("Bush4", "Bush4.png"),

    # Rochers
    "BR1": _obstacle("BigRock1", "BigRock1.png", collision_width=48, collision_height=38),
    "BR2": _obstacle("BigRock2", "BigRock2.png", collision_width=48, collision_height=38),

    # Vegetation et objets
    "C": _visual("carrot", "carrot.png"),
    "C1": _obstacle("Cactus1", "Cactus1.png", collision_width=25, collision_height=35),
    "C12": _visual("Crack1", "Crack1.png"),
    "C2": _visual("Chest", "Chest.png"),
    "C3": _visual("Corn", "Corn.png"),
    "T4": _visual("Tomato", "Tomato.png"),

    # Fleurs
    "F": _visual("flower", "flower.png"),
    "F1": _visual("Flowers1", "Flowers1.png"),
    "F1R": _obstacle("Forest1_result", "Forest1_result.png", 64, 51),
    "F2": _visual("Flower2", "Flower2.png"),
    "F2R": _visual("Forest2_result", "Forest2_result.png", 64, 55),
    "F3": _visual("Flowers3", "Flowers3.png"),
    "F5": _visual("Flowers5", "Flowers5.png"),
    "F6": _visual("Flowers6", "Flowers6.png"),

    # Feu
    "FL": _visual("FireL", "FireL.png"),
    "FM": _visual("FireM", "FireM.png"),
    "FR": _visual("FireR", "FireR.png"),
    "FR2": _visual("Flowers_result", "Flowers_result.png"),

    # Herbe et sol
    "G": _visual("Grass", "Grass.png"),
    "G1": _visual("Grass1", "Grass1.png"),
    "G2": _visual("Grass2", "Grass2.png"),
    "G3": _visual("Grass3", "Grass3.png"),
    "G4": _visual("Grass4", "Grass4.png"),
    "G5": _obstacle("Grass5", "Grass5.png"),
    "G6": _visual("Ground", "Ground.png"),
    "GF": _visual("Grass_flower", "Grass_flower.png"),
    "GH": _visual("GrassH", "GrassH.png"),
    "GC": _visual("Groundcrack", "Groundcrack.png"),

    # Trous
    "H1": _obstacle("Hole1", "Hole1.png"),
    "H2": _visual("Hole2", "Hole2.png"),
    "H3": _visual("Hole3", "Hole3.png"),

    # Glace
    "IC": _obstacle("ice_crack", "ice_crack.png"),
    "ILR": _visual("Ice_lake_result", "Ice_lake_result.png", 68, 49),
    "IR": _visual("Island_result", "Island_result.png", 80, 64),

    # Rochers et arbres de glace
    "IR2R": _obstacle("Ice_rock2_result", "Ice_rock2_result.png", 64,80, collision_width=45, collision_height=35),
    "IR2R2": _obstacle("Ice_rocks2_result", "Ice_rocks2_result.png",81,67, collision_width=48, collision_height=38),
    "IRR": _obstacle("Ice_rock_result", "Ice_rock_result.png", 94, 53, collision_width=45, collision_height=32),
    "IRR2": _obstacle("Ice_rocks_result", "Ice_rocks_result.png", 79, 64, collision_width=45, collision_height=40),
    "IT2R": _obstacle("Ice_tree2_result", "Ice_tree2_result.png", 77, 94, collision_width=18, collision_height=24),
    "ITR": _obstacle("Ice_tree_result", "Ice_tree_result.png", 86, 94, collision_width=18, collision_height=24),

    # Lave et lac
    "L": _obstacle("Lava", "Lava.png"),
    "L1": _obstacle("Lake1", "Lake1.png", collision_width=45),
    "L12": _visual("Leaves1", "Leaves1.png"),
    "L2": _visual("Lake2", "Lake2.png"),
    "LGR": _visual("Lake_grass_result", "Lake_grass_result.png"),
    "LR": _obstacle("LavaRock", "LavaRock.png", collision_width=45, collision_height=35),
    "LR2": _obstacle("Long_rock", "Long_rock.png", collision_width=50, collision_height=25),
    "CI": _visual("CrackIce", "CrackIce.png"),

    # Champignons
    "M": _visual("Mushroom", "Mushroom.png"),
    "M2": _visual("Mushroom2", "Mushroom2.png"),

    # Cailloux
    "P1": _visual("Pebbles1", "Pebbles1.png"),
    "P2": _visual("Pebbles2", "Pebbles2.png"),
    "P3": _visual("Pebbles3", "Pebbles3.png"),
    "P4": _visual("Pebbles4", "Pebbles4.png"),
    "P5": _obstacle("Pebbles5", "Pebbles5.png"),

    # Rochers
    "R": _visual("Rockycrack", "Rockycrack.png"),
    "R01R": _obstacle("Rock_01_result", "Rock_01_result.png", collision_width=45, collision_height=35),
    "R02R": _obstacle("Rock_02_result", "Rock_02_result.png",collision_width=45, collision_height=35),
    "R3": _obstacle("Rock3", "Rock3.png", collision_width=45, collision_height=38),
    "R4": _obstacle("Rock4", "Rock4.png", collision_width=45, collision_height=38),
    "S6R": _obstacle("stone_6_result", "stone_6_result.png", 64, 52, collision_width=45, collision_height=32),
    "DR": _obstacle("DarkRock", "DarkRock.png", collision_width=45, collision_height=35),

    # Terre et sol
    "S1": _visual("Soilcrack1", "Soilcrack1.png"),
    "S2": _visual("Soilcrack2", "Soilcrack2.png"),
    "SB1R": _visual("Soil_bush1_result", "Soil_bush1_result.png", 64, 52),
    "SBR": _visual("Soil_bush_result", "Soil_bush_result.png", 64, 54),
    "SG": _visual("Soil_grass", "Soil_grass.png"),

    # Rochers individuels
    "SR1": _visual("SingleRock1", "SingleRock1.png"),
    "SR2": _visual("SingleRock2", "SingleRock2.png"),
    "SR3": _obstacle("SingleRock3", "SingleRock3.png", collision_width=35, collision_height=30),

    # Petites plantes
    "T": _visual("Tinyplant", "Tinyplant.png"),
    "T2": _visual("Tinyplant2", "Tinyplant2.png"),

    # Arbres
    "T01R": _visual("Tree_01_result", "Tree_01_result.png", 64, 55),
    "T02R": _visual("Tree_02_result", "Tree_02_result.png"),
    "T1R": _obstacle("Tree1_result", "Tree1_result.png", 52, 64, collision_width=18, collision_height=24),
    "T2R": _obstacle("Tree2_result", "Tree2_result.png", 64, 57, collision_width=18, collision_height=24),
    "T3R": _obstacle("Tree3_result", "Tree3_result.png", collision_width=18, collision_height=24),
    "T22": _obstacle("Tinytree2", "Tinytree2.png", collision_width=18, collision_height=20),
    "T3": _obstacle("Tinytree3", "Tinytree3.png", collision_width=18, collision_height=20),
    "TT": _obstacle("TinyTree", "TinyTree.png", collision_width=18, collision_height=20),

    # Murs et troncs
    "T1": _obstacle("Tinywall1", "Tinywall1.png", collision_width=55, collision_height=45),
    "T12": _obstacle("Trunk1", "Trunk1.png", collision_width=55, collision_height=30),
    "T23": _obstacle("Trunk2", "Trunk2.png", collision_width=55, collision_height=30),
    "T32": _obstacle("Trunk3", "Trunk3.png", collision_width=55, collision_height=30),

    # Collines
    "TH1": _obstacle("TinyHill1", "TinyHill1.png", collision_width=48, collision_height=35),
    "TH2": _obstacle("TinyHill2", "TinyHill2.png", collision_width=48, collision_height=35),
    "TH3": _obstacle("TinyHill3", "TinyHill3.png", collision_width=48, collision_height=35),

    # Murs horizontaux et verticaux
    "WH2R": _obstacle("WallH2_result", "WallH2_result.png", 62, 64, collision_width=58, collision_height=50),
    "WHR": _obstacle("Wall_h_result", "Wall_h_result.png", 64, 47, collision_width=58, collision_height=30),
    "WHR2": _obstacle("WallH_result", "WallH_result.png", 62, 64, collision_width=58, collision_height=50),
    "WLVR": _obstacle("Wall_long_V_result", "Wall_long_V_result.png", 62, 64, collision_width=30, collision_height=58),
    "WR": _obstacle("Water_rock", "Water_rock.png", collision_width=45, collision_height=35),
    "WVR": _obstacle("Wall_V_result", "Wall_V_result.png", 18, 64, collision_width=16, collision_height=60),

    # Nouveaux elements specifiques au decor de glace (Circuit 04)
    "IB1": _obstacle("IceBerg1", "IceBerg1.png", 74, 64),
    "IB2": _obstacle("IceBerg2", "IceBerg2.png", 84, 64),
    "IB3": _obstacle("iceberg3", "iceberg3.png",90, 64),
    "IBLK": _visual("ice_block3", "ice_block3.png", 64, 46),
    "IBLK1": _obstacle("Block1", "Block1.png", 74, 46),
    "IBLK2": _obstacle("Block2", "Block2.png", 84, 46),
    "ICU1": _obstacle("Ice_cube1", "Ice_cube1.png", 64, 64),
    "ICU2": _obstacle("Ice_cube2", "Ice_cube2.png", 64, 64),

    # Murs et structures de glace bloquants
    "IWH": _obstacle("Ice_WallH", "Ice_WallH.png", 64, 58,collision_width=58, collision_height=30),
    "IWH2": _obstacle("Ice_WallH2", "Ice_WallH2.png", 64, 52,collision_width=116, collision_height=24),
    "IWV": _obstacle("Ice_WallV", "Ice_WallV.png", 17, 64, collision_width=20, collision_height=64),
    "ITK2": _obstacle("Ice_Trunck2", "Ice_Trunck2.png", 58, 64,collision_width=30, collision_height=46),
    "IRK3": _obstacle("ice_rock3", "ice_rock3.png", 64, 56,collision_width=105, collision_height=30),
    "IBUILD": _obstacle("ice_build", "ice_build.png", 88, 76,collision_width=108, collision_height=42),

}
