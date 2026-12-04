"""Tuile de terrain occupant une case de la grille du circuit."""

from typing import Optional

from model.terrain import Terrain

class RoadTile:
    """Associe des coordonnées de grille à un terrain et à son image."""

    def __init__(self,col: int,row: int,terrain: Terrain,image_path: Optional[str] = None) -> None:
        """
        Initialise une tuile de terrain à une position donnée sur la grille.

        Args: col(int): Indice de la colonne de la tuile.
              row(int): Indice de la ligne de la tuile.
              terrain(Terrain): Type de terrain associé à cette tuile.
              image_path(Optional[str]): Chemin de l'image utilisée pour afficher la tuile. Si
        
        """
        self.col = col
        self.row = row
        self.terrain = terrain
        self.image_path = image_path if image_path is not None else terrain.image_path

    def get_terrain(self) -> Terrain:
        """Retourne le type de terrain associé à cette tuile.
        
        Sortie: Terrain: Instance du type de terrain associé à cette tuile.
        """
        return self.terrain

    def get_image_path(self) -> Optional[str]:
        """Retourne le chemin de l image utilisée pour afficher la tuile.
        
        Sortie: Optional[str]: Chemin de l'image ou None si aucune image n'est associée.
        """
        return self.image_path
