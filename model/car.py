
import pygame
import math

from constants import (
    CAR_ACCELERATION,
    CAR_WIDTH,
    CAR_HEIGHT,
    TILE_SIZE,
    CAR_FREINAGE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT
)
from model.car_spec import CarSpec


class Car:
    """
    Represente la voiture du joueur.

    Gere sa position, sa vitesse, son orientation,
    ses effets temporaires et son sprite.
    """

    def __init__(self, start_col: int, start_row: int, spec: CarSpec):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2

        self.speed: float = 0.0

        # Bonus d'acceleration temporaire
        self.boost_power = 0.0
        self.boost_timer = 0
        self.boost_source = None

        # Effets temporaires des objets
        self.slow_timer = 0
        self.stopped_timer = 0
        self.invulnerable_timer = 0

        # Orientation de la voiture
        self.angle: float = 0.0

        # Caracteristiques du modele choisi (acceleration, maniabilite...)
        self.spec = spec
        self.sprite = self.build_sprite()

    def accelerate(self) -> None:
        """
        Accelere la voiture en tenant compte des effets actifs.
        """
        max_acceleration = 10
        if self.stopped_timer > 0:
            return

        acceleration = (CAR_ACCELERATION * self.spec.acceleration + self.boost_power)

        # La banane reduit l'acceleration
        if self.slow_timer > 0:
            acceleration *= 0.5

        self.speed += acceleration
        if self.speed == max_acceleration :
            self.speed = max_acceleration

    def freinage(self) -> None:
        """
        Freine la voiture sans lui faire changer de sens.
        """

        if self.stopped_timer > 0:
            self.speed = 0.0
            return

        if self.speed > 0:
            self.speed = max(0, self.speed - CAR_FREINAGE)

        elif self.speed < 0:
            self.speed = min(0, self.speed + CAR_FREINAGE)

    def reculer(self) -> None:
        """
        Fait reculer la voiture.
        """

        if self.stopped_timer > 0:
            return

        self.speed = max(
            self.speed - CAR_ACCELERATION,
            -2.0
        )

    def turn_left(self) -> None:
        """
        Fait tourner la voiture vers la gauche.
        """

        if self.speed != 0:
            self.angle -= self.spec.handling

    def turn_right(self) -> None:
        """
        Fait tourner la voiture vers la droite.
        """

        if self.speed != 0:
            self.angle += self.spec.handling

    def update_position(self) -> None:
        """
        Met a jour la position de la voiture en fonction
        de sa vitesse et de son angle.
        """

        # Frottements de l'air (aerodynamisme du modele)
        self.speed *= 1.0 - self.spec.drag

        if abs(self.speed) < 0.01:
            self.speed = 0.0

        rad = math.radians(self.angle)

        self.x += self.speed * math.sin(rad)
        self.y -= self.speed * math.cos(rad)

        # Eviter que la voiture sorte completement de l'ecran
        margin = max(CAR_WIDTH, CAR_HEIGHT) // 2

        self.x = max(
            margin,
            min(WINDOW_WIDTH - margin, self.x)
        )

        self.y = max(
            margin,
            min(WINDOW_HEIGHT - margin, self.y)
        )

    def build_sprite(self) -> pygame.Surface:
        """
        Charge et redimensionne l'image de la voiture.
        """

        car_image = pygame.image.load(
            self.spec.image_path
        ).convert_alpha()

        car_image = pygame.transform.scale(
            car_image,
            (CAR_WIDTH, CAR_HEIGHT)
        )

        return car_image

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """
        Prepare le sprite de la voiture pour son affichage.
        """

        rotated = pygame.transform.rotate(
            self.sprite,
            -self.angle
        )

        rect = rotated.get_rect(
            center=(int(self.x), int(self.y))
        )

        return rotated, rect

    def activate_boost(self, power, duration, source="boost"):
        """
        Active un bonus d'acceleration temporaire.
        """

        self.boost_power = power
        self.boost_timer = duration
        self.boost_source = source

    def update_boost(self):
        """
        Diminue la duree du boost.
        Desactive le bonus lorsqu'il est termine.
        """

        if self.boost_timer > 0:
            self.boost_timer -= 1

            if self.boost_timer == 0:
                self.boost_power = 0.0
                self.boost_source = None

    def activate_star(self, duration):
        """
        Active l'invulnerabilite temporaire.
        """

        self.invulnerable_timer = duration

    def apply_slow(self, duration):
        """
        Ralentit la voiture temporairement.
        """

        if self.invulnerable_timer > 0:
            return

        self.speed *= 0.5
        self.slow_timer = duration

    def apply_stop(self, duration):
        """
        Arrete la voiture temporairement.
        """

        if self.invulnerable_timer > 0:
            return

        self.speed = 0.0
        self.stopped_timer = duration

    def update_effects(self):
        """
        Met a jour la duree de tous les effets temporaires.
        """

        # Mise a jour du boost
        self.update_boost()

        # Mise a jour du ralentissement
        if self.slow_timer > 0:
            self.slow_timer -= 1

        # Mise a jour de l'arret force
        if self.stopped_timer > 0:
            self.stopped_timer -= 1

            if self.stopped_timer > 0:
                self.speed = 0.0

        # Mise a jour de l'invulnerabilite
        if self.invulnerable_timer > 0:
            self.invulnerable_timer -= 1

    def get_active_effects(self):
        """
        Retourne les effets actifs et leur duree restante.
        """

        effects = []

        if self.boost_timer > 0:
            effects.append({
                "name": "champignon",
                "timer": self.boost_timer,
                "duration": 90,
                "image": "champignon"
            })

        if self.slow_timer > 0:
            effects.append({
                "name": "banane",
                "timer": self.slow_timer,
                "duration": 120,
                "image": "banane"
            })

        if self.stopped_timer > 0:
            effects.append({
                "name": "bombe",
                "timer": self.stopped_timer,
                "duration": 90,
                "image": "bombe"
            })

        if self.invulnerable_timer > 0:
            effects.append({
                "name": "etoile",
                "timer": self.invulnerable_timer,
                "duration": 600,
                "image": "etoile"
            })

        return effects
