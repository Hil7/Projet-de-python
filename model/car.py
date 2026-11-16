import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE, CAR_FREINAGE
)


class Car:
    """
    Represente la voiture du joueur.

    Gere sa position, sa vitesse, son orientation,
    ses effets temporaires et son sprite.
    """

    def __init__(self, start_col: int, start_row: int):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2

        self.speed: float = 0.0

        # Bonus d'acceleration temporaire
        self.boost_power = 0.0
        self.boost_timer = 0

        # Effets temporaires des objets ROB
        self.slow_timer = 0
        self.stopped_timer = 0
        self.invulnerable_timer = 0

        self.angle: float = 0.0
        self.sprite = self.build_sprite()

    def accelerate(self) -> None:
        """
        Accelere la voiture en tenant compte des effets actifs.
        """

        # Impossible d'accelerer pendant un arret force
        if self.stopped_timer > 0:
            return

        acceleration = CAR_ACCELERATION + self.boost_power

        # La banane reduit l'acceleration
        if self.slow_timer > 0:
            acceleration *= 0.5

        self.speed += acceleration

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

        self.speed = max(self.speed - CAR_ACCELERATION, -2.0)

    def update_position(self) -> None:
        """
        Met a jour la position de la voiture en fonction
        de sa vitesse et de son angle.
        """

        self.x += self.speed * math.sin(math.radians(self.angle))
        self.y -= self.speed * math.cos(math.radians(self.angle))

    def build_sprite(self) -> pygame.Surface:
        """
        Construit l'image de la voiture.
        """

        surf = pygame.Surface(
            (CAR_WIDTH, CAR_HEIGHT),
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            surf,
            (255, 0, 0),
            (0, 0, CAR_WIDTH, CAR_HEIGHT),
            border_radius=5
        )

        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """
        Prepare le sprite de la voiture pour son affichage.
        """

        rotated = pygame.transform.rotate(self.sprite, -self.angle)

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

    def activate_star(self, duration):
        """
        Active l'invulnerabilite temporaire.
        """

        self.invulnerable_timer = duration

    def apply_slow(self, duration):
        """
        Ralentit la voiture temporairement.
        """

        # Une voiture invulnerable ne subit pas cet effet
        if self.invulnerable_timer > 0:
            return

        self.speed *= 0.5
        self.slow_timer = duration

    def apply_stop(self, duration):
        """
        Arrete la voiture temporairement.
        """

        # Une voiture invulnerable ne subit pas cet effet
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