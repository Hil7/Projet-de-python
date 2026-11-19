
from typing import Optional

from model.road_tile import RoadTile
from constants import TILE_SIZE
from model.void import Void


class Circuit:

    def __init__(
        self,
        grid: list[list[RoadTile]],
        blocks=None,
        decorations=None,
        void_color=(0, 0, 0),
        background_path=None
    ):
        self.grid = grid
        self.decorations = decorations or []
        self.obstacles = [
            decor for decor in self.decorations if decor.blocking
        ]

        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

        # Terrain utilise lorsque la voiture sort du circuit.
        self.void_terrain = Void()

        # Couleur RGB des cases vides.
        self.void_color = tuple(void_color)

        # Image de fond facultative : la grille reste utilisee pour la logique.
        self.background_path = background_path

        # Stocke les differents blocs du circuit.
        blocks = blocks or {}

        self.starting_blocks = blocks.get("starting_blocks", [])
        self.checkpoints = blocks.get("checkpoints", [])
        self.finish_line = blocks.get("finish_line")
        self.boosts = blocks.get("boosts", [])
        self.item_blocks = blocks.get("item_blocks", [])

    def is_inside(self, col: int, row: int) -> bool:
        """
        Verifie si une position (col, row) se trouve
        dans les limites de la grille.
        """
        return 0 <= row < self.rows and 0 <= col < self.cols

    def get_tile(self, col: int, row: int) -> Optional[RoadTile]:
        """Recupere une case a partir de ses coordonnees."""
        if self.is_inside(col, row):
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> Optional[RoadTile]:
        """Retrouve une case du circuit a partir d'une position en pixels."""
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def get_terrain_at_pixel(self, px: float, py: float):
        """
        Recupere le terrain situe sous une position en pixels.

        Retourne Void si la position est en dehors du circuit.
        """
        tile = self.get_tile_at_pixel(px, py)

        if tile is None:
            return self.void_terrain

        terrain = tile.get_terrain()

        if isinstance(terrain, Void):
            return self.void_terrain

        return terrain

    def pixel_width(self) -> int:
        """Retourne la largeur du circuit en pixels."""
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        """Retourne la hauteur du circuit en pixels."""
        return self.rows * TILE_SIZE
