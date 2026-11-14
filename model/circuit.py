from typing import Optional
from model.road_tile import RoadTile
from constants import TILE_SIZE

class Circuit:

    def __init__(self,  grid: list[list[RoadTile]]):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

    def get_tile(self, col: int, row: int) -> Optional[RoadTile]:
        """ récupère une case à partir de ses coordonnées """
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> Optional[RoadTile]:
        """ retrouver une case du circuit à partir d'une position en pixels."""
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def pixel_width(self) -> int:   # largeur du circuit en pixels
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:  # hauteur du circuit en pixels
        return self.rows * TILE_SIZE
