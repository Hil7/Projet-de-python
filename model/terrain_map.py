"""Correspondance entre les codes de la grille JSON et les terrains."""

TILE_MAPPING = {
    "R": {
        "terrain": "road",
        "image": "terrains/Road.png"
    },
    "G": {
        "terrain": "grass",
        "image": "terrains/Grass_Tile.png"
    },
    "S": {
        "terrain": "soil",
        "image": "terrains/Soil_Tile.png"
    },
    "I": {
        "terrain": "ice",
        "image": "terrains/ice.png"
    },
    "W": {
        "terrain": "water",
        "image": "terrains/Water_Tile.png"
    },
    "V": {
        "terrain": "void",
        "image": None
    },
    "X": {
        "terrain": "wall",
        "image": None
    }
}
