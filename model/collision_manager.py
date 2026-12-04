"""Détection et résolution des collisions avec les murs du circuit."""

import pygame

from constants import TILE_SIZE
from model.wall import Wall
import math

class CollisionManager:
    """Détecte les collisions entre les voitures et les cases mur X."""

    # Petite marge retiree autour du sprite pour eviter les collisions, plus la valeur est grand, plus le hitbox est petite
    CAR_HITBOX_MARGIN = 5

    def __init__(self, tile_size: int = TILE_SIZE):
        """Mémorise la taille des cases utilisées pour les collisions."""
        self.tile_size = tile_size

    def _car_sprite_and_rect(self, car):
        """Retourne le sprite orienté de la voiture et son rectangle."""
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

                wall_rect = pygame.Rect(col_idx * self.tile_size, row_idx * self.tile_size, self.tile_size, self.tile_size)
                offset = (wall_rect.left - car_rect.left, wall_rect.top - car_rect.top)
                wall_mask = pygame.mask.Mask((self.tile_size, self.tile_size), fill=True)

                if car_mask.overlap(wall_mask, offset):
                    return True

        return False

    def collides(self, car, circuit) -> bool:
        """Indique si la hitbox resserree de la voiture touche une case X."""
        car_sprite, car_rect = self._car_sprite_and_rect(car)
        car_mask = self._car_collision_mask(car_sprite)

        return self._collides_with_walls(car_rect, car_mask, circuit)


    

    def move_car(self, car, circuit) -> bool:
        """Gère les collisions et permet de glisser le long des murs."""

        old_x, old_y = car.x, car.y

        terrain = circuit.get_terrain_at_pixel(car.x, car.y)
        car.update_position(terrain)

        new_x, new_y = car.x, car.y
        dx = new_x - old_x
        dy = new_y - old_y

        car.x, car.y = old_x, old_y

        steps = max(1, math.ceil(max(abs(dx), abs(dy))))

        blocked_x = False
        blocked_y = False

        sprite, rect = self._car_sprite_and_rect(car)
        mask = self._car_collision_mask(sprite)

        current_area = self._wall_overlap_area(rect, mask, circuit)

        for i in range(1, steps + 1):

            # Test horizontal
            previous_x = car.x
            car.x = old_x + dx * i / steps

            sprite, rect = self._car_sprite_and_rect(car)
            mask = self._car_collision_mask(sprite)

            new_area = self._wall_overlap_area(rect, mask, circuit)

            if new_area <= current_area:
                current_area = new_area
            else:
                car.x = previous_x
                blocked_x = True

            # Test vertical
            previous_y = car.y
            car.y = old_y + dy * i / steps

            sprite, rect = self._car_sprite_and_rect(car)
            mask = self._car_collision_mask(sprite)

            new_area = self._wall_overlap_area(rect, mask, circuit)

            if new_area <= current_area:
                current_area = new_area
            else:
                car.y = previous_y
                blocked_y = True

        # Déplacement réellement effectué
        vx = car.x - old_x
        vy = car.y - old_y

        # Conversion dans le repère de la voiture
        angle = math.radians(car.angle)

        car.speed = vx * math.sin(angle) - vy * math.cos(angle)
        car.lateral_speed = vx * math.cos(angle) + vy * math.sin(angle)

        if vx != 0 or vy != 0:
            car.velocity_angle = math.degrees(
                math.atan2(vx, -vy)
            ) % 360

        return blocked_x or blocked_y



    def _wall_overlap_area(self, car_rect, car_mask, circuit):
        """Compte les pixels de collision communs entre la voiture et les murs."""
        rows = getattr(circuit, "grid", [])

        if not rows or not rows[0]:
            return 0

        first_col = max(0, car_rect.left // self.tile_size)
        last_col = min(
            len(rows[0]) - 1,
            (car_rect.right - 1) // self.tile_size
        )

        first_row = max(0, car_rect.top // self.tile_size)
        last_row = min(
            len(rows) - 1,
            (car_rect.bottom - 1) // self.tile_size
        )

        overlap_area = 0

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
                    (self.tile_size, self.tile_size),
                    fill=True
                )

                overlap_area += car_mask.overlap_area(
                    wall_mask, offset
                )

        return overlap_area


