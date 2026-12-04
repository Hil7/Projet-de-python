"""Définition du terrain : glace."""

from model.terrain import Terrain

class Ice(Terrain):
    """Terrain de type glace avec ses propriétés physiques."""

    def __init__(self) -> None:
        """
        Initialise le terrain de glace avec ses propriétés spécifiques.
        """
        super().__init__(grip=0.05, friction=0.01, traction=0.3, image_path="terrains/ice.png")
