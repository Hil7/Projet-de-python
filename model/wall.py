"""Définition du terrain : mur invisible."""

from model.terrain import Terrain

class Wall(Terrain):
    """Terrain de type mur invisible avec ses propriétés physiques."""

    def __init__(self) -> None:
        """
        Initialise le terrain de mur invisible avec ses propriétés spécifiques."""
        super().__init__(grip=0, friction=0, traction=0, image_path=None)
