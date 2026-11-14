import pygame
from constants import TILE_SIZE
from typing import Optional

class RoadTile:
    """
    Represente une case individuelle du circuit.

    Stocke sa position dans la grille et son sprite.
    """

    def __init__(self, col: int, row: int, tile_type: str = "grass"):
        self.col = col
        self.row = row
        self.tile_type = tile_type
        self.sprite: Optional[pygame.Surface] = None

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        """
        Retourne le sprite de la case.

        Cree et sauvegarde la surface graphique si elle
        n'existe pas deja ou si sa taille est differente.
        """
        if self.sprite and self.sprite.get_width() == tile_size: 
            return self.sprite 
        
        surface = pygame.Surface((tile_size, tile_size))    

        # Herbe
        if self.tile_type == "grass":
            surface.fill((45, 110, 55))

        # Route
        elif self.tile_type == "road":
            surface.fill((80, 80, 90))

        # Bord de route
        elif self.tile_type == "edge":
            surface.fill((180, 180, 180))
            pygame.draw.rect(
                surface,
                (60, 60, 70),
                surface.get_rect(),
                4
            )

        # Ligne centrale discontinue
        elif self.tile_type == "road_line":
            surface.fill((80, 80, 90))
            pygame.draw.rect(
                surface,
                (255, 220, 80),
                (tile_size // 2 - 2, 10, 4, tile_size - 20)
            )

        self.sprite = surface
        return self.sprite
