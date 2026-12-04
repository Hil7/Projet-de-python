"""Tuile de terrain occupant une case de la grille du circuit."""

from typing import Optional

from model.terrain import Terrain

class RoadTile:
    """Associe des coordonnées de grille à un terrain et à son image."""

    def __init__(self,col: int,row: int,terrain: Terrain,image_path: Optional[str] = None) -> None:
        self.col = col
        self.row = row
        self.terrain = terrain
        self.image_path = image_path if image_path is not None else terrain.image_path

    def get_terrain(self) -> Terrain:
        """Retourne le type de terrain associé à cette tuile."""
        return self.terrain

    def get_image_path(self) -> Optional[str]:
        """Retourne le chemin de l image utilisée pour afficher la tuile."""
        return self.image_path
