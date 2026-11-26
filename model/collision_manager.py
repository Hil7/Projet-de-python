import math
import pygame

from constants import CAR_WIDTH, CAR_HEIGHT, TILE_SIZE


class CollisionManager:
    """Detecte les contacts entre les voitures et les obstacles solides."""

    def __init__(self, tile_size: int = TILE_SIZE):
        self.tile_size = tile_size

    def _car_sprite_and_rect(self, car):
        # Recupere le sprite tourne pour utiliser sa silhouette reelle.
        return car.get_rotated_sprite()

    @staticmethod
    def _circle_rect_collision(center_x, center_y, radius, rect):
        closest_x = max(rect.left, min(center_x, rect.right))
        closest_y = max(rect.top, min(center_y, rect.bottom))
        dx = center_x - closest_x
        dy = center_y - closest_y
        return dx * dx + dy * dy <= radius * radius

    def collides(self, car, circuit) -> bool:
        """Indique si la hitbox de la voiture touche un obstacle du circuit."""
        car_sprite, car_rect = self._car_sprite_and_rect(car)
        car_mask = pygame.mask.from_surface(car_sprite)

        for obstacle in circuit.obstacles:
            if obstacle.collision_type == "circle":
                cx, cy, radius = obstacle.get_collision_circle(self.tile_size)
                if self._circle_rect_collision(cx, cy, radius, car_rect):
                    return True
            else:
                obstacle_rect = obstacle.get_collision_rect(self.tile_size)
                if not car_rect.colliderect(obstacle_rect):
                    continue

                # Le masque evite les faux positifs dus au rectangle englobant
                # le sprite lorsque la voiture est tournee.
                obstacle_mask = pygame.mask.Mask(
                    (obstacle_rect.width, obstacle_rect.height), fill=True
                )
                offset = (
                    obstacle_rect.left - car_rect.left,
                    obstacle_rect.top - car_rect.top
                )
                if car_mask.overlap(obstacle_mask, offset):
                    return True

        return False

    def move_car(self, car, circuit) -> bool:
        """Deplace la voiture puis annule son mouvement s'il y a collision.

        La position precedente est restauree et la vitesse annulee en cas
        de contact. Le joueur peut ensuite tourner a l'arret ou utiliser
        la commande de recuperation.
        """
        old_x, old_y = car.x, car.y
        terrain = circuit.get_terrain_at_pixel(car.x, car.y)
        car.update_position(terrain)

        if self.collides(car, circuit):
            car.x, car.y = old_x, old_y
            car.speed = 0.0
            car.lateral_speed = 0.0
            car.velocity_angle = car.angle
            return True

        return False
