
import pygame
import math

from constants import (
    CAR_ACCELERATION,
    CAR_WIDTH,
    CAR_HEIGHT,
    TILE_SIZE,
    CAR_FREINAGE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    DRIFT_GRIP_FACTOR,
    DRIFT_MIN_SPEED,
    DRIFT_STEER_BOOST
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

        # --- Drift ---
        # self.speed        : vitesse LONGITUDINALE (dans l'axe du capot)
        # self.lateral_speed: vitesse LATERALE (perpendiculaire au capot,
        #                     > 0 = la voiture glisse vers sa droite)
        # Le vecteur vitesse reel = speed * avant + lateral_speed * droite.
        self.lateral_speed: float = 0.0
        self._drift_input: bool = False  # le joueur tire le frein a main
        self.drifting: bool = False      # la voiture derape reellement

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
            self._steer(-self.spec.handling)

    def turn_right(self) -> None:
        """
        Fait tourner la voiture vers la droite.
        """

        if self.speed != 0:
            self._steer(self.spec.handling)

    def _steer(self, delta_deg: float) -> None:
        """
        Tourne le capot de delta_deg degres (> 0 = vers la droite).

        Idee cle du drift : braquer change l'ORIENTATION de la voiture,
        mais pas la direction dans laquelle elle se deplace (inertie).
        Vu depuis la voiture, le vecteur vitesse tourne donc de -delta :
        une partie de la vitesse "avant" se transforme en vitesse laterale.
        C'est une simple rotation 2D du couple (speed, lateral_speed).
        """

        if self.drifting:
            delta_deg *= DRIFT_STEER_BOOST

        d = math.radians(delta_deg)
        v_f, v_r = self.speed, self.lateral_speed

        self.speed = v_f * math.cos(d) + v_r * math.sin(d)
        self.lateral_speed = -v_f * math.sin(d) + v_r * math.cos(d)
        self.angle += delta_deg

    def drift(self) -> None:
        """
        Frein a main : demande a la voiture de deraper pendant cette frame.
        L'effet est applique dans update_position().
        """

        self._drift_input = True

    def slip_angle(self) -> float:
        """
        Angle de derapage en degres : ecart entre la direction du capot
        et la direction reelle du deplacement (0 = la voiture roule droit).
        """

        if self.speed == 0 and self.lateral_speed == 0:
            return 0.0

        return math.degrees(math.atan2(self.lateral_speed, abs(self.speed)))

    def update_position(self, grip: float = 1.0) -> None:
        """
        Met a jour la position de la voiture en fonction
        de sa vitesse, de son angle et de l'adherence du terrain.

        grip : adherence du terrain sous la voiture
               (0 = aucune adherence comme la glace, 1 = adherence parfaite).
        """

        # Etat de drift pour cette frame (il faut aller assez vite)
        self.drifting = self._drift_input and self.speed > DRIFT_MIN_SPEED
        self._drift_input = False

        # Frottements de l'air (aerodynamisme du modele), dans toutes les directions
        self.speed *= 1.0 - self.spec.drag
        self.lateral_speed *= 1.0 - self.spec.drag

        # Adherence laterale : les pneus "annulent" une fraction de la vitesse
        # laterale a chaque frame. Forte adherence -> la voiture suit son capot.
        # Faible adherence (glace, frein a main) -> elle glisse.
        lateral_grip = max(0.0, min(1.0, grip))
        if self.drifting:
            lateral_grip *= DRIFT_GRIP_FACTOR
        self.lateral_speed *= 1.0 - lateral_grip

        if abs(self.speed) < 0.01:
            self.speed = 0.0

        if abs(self.lateral_speed) < 0.01:
            self.lateral_speed = 0.0

        # Repere de la voiture (ecran : y vers le bas) :
        #   avant = (sin a, -cos a)     droite = (cos a, sin a)
        rad = math.radians(self.angle)

        self.x += self.speed * math.sin(rad) + self.lateral_speed * math.cos(rad)
        self.y += -self.speed * math.cos(rad) + self.lateral_speed * math.sin(rad)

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
        self.lateral_speed *= 0.5
        self.slow_timer = duration

    def apply_stop(self, duration):
        """
        Arrete la voiture temporairement.
        """

        if self.invulnerable_timer > 0:
            return

        self.speed = 0.0
        self.lateral_speed = 0.0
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
                self.lateral_speed = 0.0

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
