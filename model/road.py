"""Définition du terrain : route."""

from model.terrain import Terrain

class Road(Terrain):
    """Terrain de type route avec ses propriétés physiques."""

    def __init__(self) -> None:
        """
        Initialise le terrain de route avec ses propriétés spécifiques.
        """
        super().__init__(grip=1.0, friction=0.9, traction=1.0, image_path="terrains/Road.png")
