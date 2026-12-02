"""Définition du terrain : vide."""

from model.terrain import Terrain

class Void(Terrain):
    """Terrain de type vide avec ses propriétés physiques."""

    def __init__(self) -> None:
        super().__init__(
            grip=0,
            friction=0,
            traction=0,
            image_path=None
        )
