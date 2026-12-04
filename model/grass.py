"""Définition du terrain : herbe."""

from model.terrain import Terrain

class Grass(Terrain):
    """Terrain de type herbe avec ses propriétés physiques."""

    def __init__(self) -> None:
        """
        Initialise le terrain d'herbe avec ses propriétés spécifiques.
        
        """
        super().__init__(grip=0.55, friction=0.15, traction=0.65, image_path="terrains/Grass_Tile.png")
