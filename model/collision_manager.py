import pygame

from constants import TILE_SIZE
from model.wall import Wall
import math


class CollisionManager:
    """Detecte les collisions entre les voitures et les cases mur X."""

    # Petite marge retiree autour du sprite pour eviter les collisions
    # provoquees uniquement par les extremites du rectangle englobant.
    CAR_HITBOX_MARGIN = 10

    def __init__(self, tile_size: int = TILE_SIZE):
        self.tile_size = tile_size

    def _car_sprite_and_rect(self, car):
        return car.get_rotated_sprite()

    def _car_collision_mask(self, car_sprite):
        """Construit une hitbox legerement resserree a partir de l'alpha du sprite."""
        source_mask = pygame.mask.from_surface(car_sprite)
        width, height = source_mask.get_size()
        margin = self.CAR_HITBOX_MARGIN
        mask = pygame.mask.Mask((width, height))

        for y in range(margin, max(margin, height - margin)):
            for x in range(margin, max(margin, width - margin)):
                if source_mask.get_at((x, y)):
                    mask.set_at((x, y), 1)

        return mask

    def _collides_with_walls(self, car_rect, car_mask, circuit):
        """Teste uniquement les cases X, avec la silhouette reduite de la voiture."""
        rows = getattr(circuit, "grid", [])
        if not rows:
            return False

        first_col = max(0, car_rect.left // self.tile_size)
        last_col = min(len(rows[0]) - 1, car_rect.right // self.tile_size)
        first_row = max(0, car_rect.top // self.tile_size)
        last_row = min(len(rows) - 1, car_rect.bottom // self.tile_size)

        for row_idx in range(first_row, last_row + 1):
            for col_idx in range(first_col, last_col + 1):
                tile = rows[row_idx][col_idx]
                if not isinstance(tile.get_terrain(), Wall):
                    continue

                wall_rect = pygame.Rect(
                    col_idx * self.tile_size,
                    row_idx * self.tile_size,
                    self.tile_size,
                    self.tile_size
                )

                offset = (
                    wall_rect.left - car_rect.left,
                    wall_rect.top - car_rect.top
                )

                wall_mask = pygame.mask.Mask(
                    (self.tile_size, self.tile_size), fill=True
                )

                if car_mask.overlap(wall_mask, offset):
                    return True

        return False

    def collides(self, car, circuit) -> bool:
        """Indique si la hitbox resserree de la voiture touche une case X."""
        car_sprite, car_rect = self._car_sprite_and_rect(car)
        car_mask = self._car_collision_mask(car_sprite)

        return self._collides_with_walls(
            car_rect, car_mask, circuit
        )

    def move_car(self, car, circuit) -> bool:
        """Gère les collisions en permettant de glisser le long des murs."""

        old_x, old_y = car.x, car.y

        terrain = circuit.get_terrain_at_pixel(car.x, car.y)
        car.update_position(terrain)

        # Position souhaitée
        new_x, new_y = car.x, car.y

        dx = new_x - old_x
        dy = new_y - old_y

        # Test du déplacement horizontal
        car.x = new_x
        car.y = old_y

        blocked_x = self.collides(car, circuit)

        if blocked_x:
            car.x = old_x

        # Test du déplacement vertical
        car.y = new_y

        blocked_y = self.collides(car, circuit)

        if blocked_y:
            car.y = old_y

        # Conversion de la vitesse dans le repère de la voiture
        angle = math.radians(car.angle)

        vx = 0.0 if blocked_x else dx
        vy = 0.0 if blocked_y else dy

        car.speed = vx * math.sin(angle) - vy * math.cos(angle)

        car.lateral_speed = (
            vx * math.cos(angle) + vy * math.sin(angle)
        )

        # Actualisation de la direction réelle
        if vx != 0 or vy != 0:
            car.velocity_angle = (
                math.degrees(math.atan2(vx, -vy)) % 360
            )

        return blocked_x or blocked_y
