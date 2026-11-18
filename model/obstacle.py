import pygame

from model.decor import Decor


class Obstacle(Decor):
    """Decor solide avec une zone de collision independante du sprite."""

    def __init__(
        self, col: int, row: int, image_path: str,
        name: str = "obstacle", width: int = 64, height: int = 64,
        collision_width: int = None, collision_height: int = None,
        collision_type: str = "rect", collision_radius: int = None,
        offset_x: int = 0, offset_y: int = 0
    ):
        super().__init__(col, row, image_path, name, width, height)
        self.blocking = True
        self.collision_type = collision_type
        self.collision_width = collision_width or width
        self.collision_height = collision_height or height
        self.collision_radius = collision_radius or min(
            self.collision_width, self.collision_height
        ) // 2
        self.offset_x = offset_x
        self.offset_y = offset_y

    def get_collision_rect(self, tile_size: int = 64) -> pygame.Rect:
        """Retourne la hitbox rectangulaire en coordonnees pixels."""
        x = self.col * tile_size + (tile_size - self.collision_width) // 2
        y = self.row * tile_size + (tile_size - self.collision_height) // 2
        return pygame.Rect(
            x + self.offset_x, y + self.offset_y,
            self.collision_width, self.collision_height
        )

    def get_collision_circle(self, tile_size: int = 64):
        """Retourne le centre et le rayon d'une hitbox circulaire."""
        center_x = self.col * tile_size + tile_size // 2 + self.offset_x
        center_y = self.row * tile_size + tile_size // 2 + self.offset_y
        return center_x, center_y, self.collision_radius
