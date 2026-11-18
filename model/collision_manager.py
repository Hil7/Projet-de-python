import math
import pygame

from constants import CAR_WIDTH, CAR_HEIGHT, TILE_SIZE


class CollisionManager:
    """Detecte les contacts entre les voitures et les obstacles solides."""

    def __init__(self, tile_size: int = TILE_SIZE):
        self.tile_size = tile_size

    def _car_rect(self, car) -> pygame.Rect:
        # Utilise l'encombrement reel du sprite apres rotation.
        _, rect = car.get_rotated_sprite()
        return rect

    @staticmethod
    def _circle_rect_collision(center_x, center_y, radius, rect):
        closest_x = max(rect.left, min(center_x, rect.right))
        closest_y = max(rect.top, min(center_y, rect.bottom))
        dx = center_x - closest_x
        dy = center_y - closest_y
        return dx * dx + dy * dy <= radius * radius

    def collides(self, car, circuit) -> bool:
        """Indique si la hitbox de la voiture touche un obstacle du circuit."""
        car_rect = self._car_rect(car)

        for obstacle in circuit.obstacles:
            if obstacle.collision_type == "circle":
                cx, cy, radius = obstacle.get_collision_circle(self.tile_size)
                if self._circle_rect_collision(cx, cy, radius, car_rect):
                    return True
            else:
                if car_rect.colliderect(obstacle.get_collision_rect(self.tile_size)):
                    return True

        return False

    def move_car(self, car, circuit) -> bool:
        """Deplace la voiture puis annule son mouvement s'il y a collision.

        La position precedente est restauree et la vitesse annulee :
        la voiture ne peut donc ni traverser ni rester coincee dans l'obstacle.
        """
        old_x, old_y = car.x, car.y
        car.update_position()

        if self.collides(car, circuit):
            car.x, car.y = old_x, old_y
            car.speed = 0.0
            return True

        return False
