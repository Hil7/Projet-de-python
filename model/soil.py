"""Définition du terrain : terre."""

from model.terrain import Terrain

class Soil(Terrain):
    """Terrain de type terre avec ses propriétés physiques."""

    def __init__(self) -> None:
        """
        Initialise le terrain de terre avec ses propriétés spécifiques.
        """
        super().__init__(grip=0.75, friction=0.25, traction=0.85, image_path="terrains/Soil_Tile.png")
