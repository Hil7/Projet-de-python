"""Définition du terrain : eau."""

from model.terrain import Terrain

class Water(Terrain):
    """Terrain de type eau avec ses propriétés physiques."""

    def __init__(self) -> None:
        """
        Initialise le terrain d'eau avec ses propriétés spécifiques.
        """
        super().__init__(grip=0.0, friction=0.02, traction=0.15, image_path="terrains/Water_Tile.png")
