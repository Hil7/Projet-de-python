
import pygame
import math
from pathlib import Path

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
        self.max_speed = 12.0

        # Caracteristiques du modele choisi
        self.spec = spec

        # Bonus d'acceleration temporaire
        self.boost_power = 0.0
        self.boost_timer = 0
        self.boost_source = None

        # Effets temporaires des objets
        self.slow_timer = 0
        self.stopped_timer = 0
        self.invulnerable_timer = 0
        self.star_duration = 0

        # Orientation de la voiture
        self.angle: float = 0.0
        # Direction reelle du mouvement : elle suit progressivement
        # l'orientation de la carrosserie selon l'adherence du terrain.
        self.velocity_angle: float = 0.0

        self.sprite = self.build_sprite()

    def accelerate(self, terrain=None) -> None:
        """Accelere en tenant compte de la traction du terrain."""
        if self.stopped_timer > 0:
            return

        traction = getattr(terrain, "traction", 1.0) if terrain is not None else 1.0
        traction = max(0.05, min(1.0, float(traction)))
        acceleration = (
            CAR_ACCELERATION * self.spec.acceleration + self.boost_power
        ) * traction

        if self.slow_timer > 0:
            acceleration *= 0.5

        self.speed = min(self.speed + acceleration, self.max_speed)

    def freinage(self, terrain=None) -> None:
        """Freine sans inverser le sens de deplacement."""
        if self.stopped_timer > 0:
            self.speed = 0.0
            return

        friction = getattr(terrain, "friction", 1.0) if terrain is not None else 1.0
        brake = CAR_FREINAGE * (0.5 + max(0.0, min(1.0, float(friction))))
        if self.speed > 0:
            self.speed = max(0.0, self.speed - brake)
        elif self.speed < 0:
            self.speed = min(0.0, self.speed + brake)

    def reculer(self, terrain=None) -> None:
        """Fait reculer la voiture en tenant compte de la traction."""
        if self.stopped_timer > 0:
            return
        traction = getattr(terrain, "traction", 1.0) if terrain is not None else 1.0
        self.speed = max(self.speed - CAR_ACCELERATION * max(0.05, min(1.0, float(traction))), -2.0)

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

    def update_position(self, terrain=None) -> None:
        """Met a jour la position avec une inertie laterale dependante du terrain.

        Sur une route adherente, la direction du mouvement suit rapidement
        la voiture. Sur la glace ou l'eau, elle met plus de temps a changer :
        la voiture conserve donc davantage son elan et derape dans les virages.
        """
        grip = getattr(terrain, "grip", 1.0) if terrain is not None else 1.0
        friction = getattr(terrain, "friction", 1.0) if terrain is not None else 1.0
        grip = max(0.0, min(1.0, float(grip)))
        friction = max(0.0, min(1.0, float(friction)))

        # La friction faible des terrains glissants conserve la vitesse.
        rolling_resistance = 0.002 + 0.008 * friction
        self.speed *= max(0.0, 1.0 - self.spec.drag - rolling_resistance)
        if abs(self.speed) < 0.01:
            self.speed = 0.0

        # L'angle de vitesse rattrape progressivement l'orientation du sprite.
        # Plus le grip est faible, plus le mouvement continue tout droit.
        angle_difference = (self.angle - self.velocity_angle + 180) % 360 - 180
        steering_blend = 0.03 + 0.55 * grip
        self.velocity_angle = (self.velocity_angle + angle_difference * steering_blend) % 360

        rad = math.radians(self.velocity_angle)
        self.x += self.speed * math.sin(rad)
        self.y -= self.speed * math.cos(rad)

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

        image_path = self.spec.image_path
        if not Path(image_path).is_absolute():
            image_path = Path(__file__).resolve().parent.parent / image_path
        car_image = pygame.image.load(str(image_path)).convert_alpha()

        car_image = pygame.transform.scale(
            car_image,
            (CAR_WIDTH, CAR_HEIGHT)
        )

        # Les sprites sont orientes vers le bas.
        # Le jeu considere l'angle 0 comme vers le haut.
        car_image = pygame.transform.rotate(car_image, 180)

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
        self.star_duration = duration

    def apply_slow(self, duration):
        """
        Ralentit la voiture temporairement.
        """

        if self.invulnerable_timer > 0:
            return False

        self.speed *= 0.5
        self.slow_timer = duration
        return True

    def apply_stop(self, duration):
        """
        Arrete la voiture temporairement.
        """

        if self.invulnerable_timer > 0:
            return False

        self.speed = 0.0
        self.velocity_angle = self.angle
        self.stopped_timer = duration
        return True

    def update_effects(self):
        """
        Met a jour la duree de tous les effets temporaires.
        """

        self.update_boost()

        if self.slow_timer > 0:
            self.slow_timer -= 1

        if self.stopped_timer > 0:
            self.stopped_timer -= 1

            if self.stopped_timer > 0:
                self.speed = 0.0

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
