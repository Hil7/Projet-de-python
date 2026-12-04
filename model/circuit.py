"""Représentation d un circuit et accès à ses cases."""

from typing import Optional

from model.road_tile import RoadTile
from constants import TILE_SIZE
from model.void import Void

class Circuit:
    """Grille de terrain et blocs spéciaux composant un circuit."""

    def __init__(self, grid: list[list[RoadTile]], blocks=None, void_color=(0, 0, 0), background_path=None):
        """
        Initialise un circuit à partir de sa grille et de ses blocs spéciaux

        Args: grid(list[list[RoadTile]]): Grille du circuit sous forme de liste de listes d'objets RoadTile
              blocks(dict): Dictionnaire contenant les listes de blocs de départ, checkpoints, arrivée et objets (None par défaut)
              void_color(tuple): Couleur RGB des cases vides (Noir par défaut)
              background_path(str): Chemin vers l'image de fond du circuit (None par défaut)

        """
        self.grid = grid

        # Dimensions de la grille
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

        # Terrain utilisé lorsque la voiture sort du circuit
        self.void_terrain = Void()

        # Couleur RGB des cases vides
        self.void_color = tuple(void_color)

        # Image de fond facultative
        self.background_path = background_path

        # Stockage des differents blocs du circuit
        blocks = blocks or {}

        self.starting_blocks = blocks.get("starting_blocks", [])
        self.checkpoints = blocks.get("checkpoints", [])
        self.finish_line = blocks.get("finish_line",[])
        self.item_blocks = blocks.get("item_blocks", [])

    def is_inside(self, col: int, row: int) -> bool:
        """
        Vérifie si une position (col, row) se trouve
        dans les limites de la grille.

        Args: col(int): Indice de la colonne à vérifier.
              row(int): Indice de la ligne à vérifier.

        Sortie: bool: True si la position est à l'intérieur de la grille, False sinon.
        """
        return 0 <= row < self.rows and 0 <= col < self.cols

    def get_tile(self, col: int, row: int) -> Optional[RoadTile]:
        """
        Récupère une case a partir de ses coordonnees.

        Args: col(int): Indice de la colonne de la case.
              row(int): Indice de la ligne de la case.  
              
        Sortie: Optional[RoadTile]: La case correspondante ou None si la position est en dehors de la grille.
        """
        if self.is_inside(col, row):
            return self.grid[row][col]

        return None

    def get_tile_at_pixel(self, px: float, py: float) -> Optional[RoadTile]:
        """
        Retrouve une case du circuit a partir d'une position en pixels.

        Args: px(float): Position en pixels sur l'axe horizontal.
              py(float): Position en pixels sur l'axe vertical.

        Sortie: Optional[RoadTile]: La case correspondante ou None si la position est en dehors de la grille.
        """
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)

        return self.get_tile(col, row)

    def get_terrain_at_pixel(self, px: float, py: float):
        """
        Récupère le terrain situe sous une position en pixels.

        Retourne Void si la position est en dehors du circuit
        ou si la case correspond a un terrain Void.

        Args: px(float): Position en pixels sur l'axe horizontal.
              py(float): Position en pixels sur l'axe vertical.

        Sortie: Terrain: Instance de la classe de terrain correspondante.
        """
        tile = self.get_tile_at_pixel(px, py)

        if tile is None:
            return self.void_terrain

        terrain = tile.get_terrain()

        if isinstance(terrain, Void):
            return self.void_terrain

        return terrain

    def pixel_width(self) -> int:
        """
        Retourne la largeur du circuit en pixels.
        """
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        """
        Retourne la hauteur du circuit en pixels.
        """
        return self.rows * TILE_SIZE
