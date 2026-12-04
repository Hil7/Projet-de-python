"""Physique, déplacements et effets temporaires des voitures."""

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
    WINDOW_HEIGHT,
    DRIFT_GRIP_FACTOR,
    DRIFT_MIN_SPEED,
    DRIFT_STEER_BOOST
)

from model.car_spec import CarSpec

class Car:
    """
    Représente la voiture du joueur.

    Gère sa position, sa vitesse, son orientation,
    ses effets temporaires et son sprite.
    """

    def __init__(self, start_col: int, start_row: int, spec: CarSpec):
        """
        Initialise la voiture à une position donnée sur la grille.

        Args: start_col(int): Indice de la colonne de départ de la voiture.
              start_row(int): Indice de la ligne de départ de la voiture.
              spec(CarSpec): Caractéristiques du modèle de voiture choisi.

        """



        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2

        self.speed: float = 0.0
        self.max_speed = 12.0

        # Caractéristiques du modèle choisi
        self.spec = spec

        # Bonus d'accélération temporaire
        self.boost_power = 0.0
        self.boost_timer = 0
        self.boost_source = None

        # Effets temporaires des objets
        self.slow_timer = 0
        self.stopped_timer = 0
        self.invulnerable_timer = 0

        # Orientation de la voiture
        self.angle: float = 0.0

        # Direction reelle du mouvement; suit progressivement l'orientation de la carrosserie selon l'adhérence du terrain.
        self.velocity_angle: float = 0.0

        # --- Drift ---
        # self.speed        : vitesse LONGITUDINALE (dans l'axe du capot)
        # self.lateral_speed: vitesse LATERALE (perpendiculaire au capot, > 0 = la voiture glisse vers sa droite)
        # Le vecteur vitesse reel = speed * avant + lateral_speed * droite.
        self.lateral_speed: float = 0.0
        self._steering_input: bool = False  # le joueur braque pendant cette frame
        self.drifting: bool = False         # derive generee automatiquement par le virage

        self.sprite = self.build_sprite()

    def accelerate(self, terrain=None) -> None:
        """Accelere en tenant compte de la traction du terrain.
        
        Args: terrain(Terrain): Instance du terrain sur lequel la voiture se trouve,
              ou None si la voiture est hors piste.
        
        
        """
        if self.stopped_timer > 0:
            return

        traction = getattr(terrain, "traction", 1.0) if terrain is not None else 1.0
        traction = max(0.05, min(1.0, float(traction)))
        acceleration = (CAR_ACCELERATION * self.spec.acceleration + self.boost_power) * traction

        if self.slow_timer > 0:
            acceleration *= 0.5

        self.speed = min(self.speed + acceleration, self.max_speed)

    def freinage(self, terrain=None) -> None:
        """Freine sans inverser le sens de déplacement.
        
           Args: terrain(Terrain): Instance du terrain sur lequel la voiture se trouve,"""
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
        """Fait reculer la voiture en tenant compte de la traction.
        
           Args: terrain(Terrain): Instance du terrain sur lequel la voiture se trouve,
                 ou None si la voiture est hors piste.
        """
        if self.stopped_timer > 0:
            return
        traction = getattr(terrain, "traction", 1.0) if terrain is not None else 1.0
        acceleration = CAR_ACCELERATION * max(0.05, min(1.0, float(traction)))
        self.speed = max(self.speed - acceleration, -2.0)

    def turn_left(self) -> None:
        """Fait tourner la voiture vers la gauche si elle est en mouvement."""
        if self._can_steer():
            self._steer(-self._steering_angle())

    def turn_right(self) -> None:
        """Fait tourner la voiture vers la droite si elle est en mouvement."""
        if self._can_steer():
            self._steer(self._steering_angle())

    def _can_steer(self) -> bool:
        """Empêche de braquer à l'arrêt ou pendant une immobilisation forcée."""
        if self.stopped_timer > 0:
            return False
        return math.hypot(self.speed, self.lateral_speed) > 0.15

    def _steering_angle(self) -> float:
        """Calcule un braquage progressif selon la vitesse et la maniabilité."""
        current_speed = math.hypot(self.speed, self.lateral_speed)
        speed_factor = min(1.0, current_speed / 5.0)
        handling_factor = self.spec.handling / 3.6
        return min(5.0, 5.0 * handling_factor) * speed_factor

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

        self._steering_input = True
        d = math.radians(delta_deg)
        v_f, v_r = self.speed, self.lateral_speed

        self.speed = v_f * math.cos(d) + v_r * math.sin(d)
        self.lateral_speed = -v_f * math.sin(d) + v_r * math.cos(d)
        self.angle += delta_deg

    def slip_angle(self) -> float:
        """
        Angle de derapage en degres : ecart entre la direction du capot
        et la direction reelle du déplacement (0 = la voiture roule droit).

        Sortie: float: Angle de derapage en degres (positif = la voiture glisse vers sa droite, 0.0 lorsque la voiture est immobile)
        """
        if self.speed == 0 and self.lateral_speed == 0:
            return 0.0

        return math.degrees(math.atan2(self.lateral_speed, abs(self.speed)))

    def update_position(self, terrain=None) -> None:
        """
        Met à jour la position de la voiture selon le terrain.

        Le parametre peut etre un objet Terrain (avec grip et friction)
        ou directement une valeur numerique d'adhérence.

        """
        if isinstance(terrain, (int, float)):
            grip = float(terrain)
            friction = 1.0
        else:
            grip = getattr(terrain, "grip", 1.0) if terrain is not None else 1.0
            friction = getattr(terrain, "friction", 1.0) if terrain is not None else 1.0

        grip = max(0.0, min(1.0, float(grip)))
        friction = max(0.0, min(1.0, float(friction)))

        # Drift naturel : un virage pris avec assez de vitesse fait glisser progressivement l'arriere. 
        # La derive persiste tant que l'inertie laterale reste presente, sans aucune commande de frein a main.
        lateral_threshold = 0.08 if self.drifting else 0.16
        self.drifting = (
            abs(self.speed) > DRIFT_MIN_SPEED
            and abs(self.lateral_speed) > lateral_threshold
            and (self._steering_input or self.drifting)
        )
        self._steering_input = False

        # Resistance de roulement et frottements de l'air.
        rolling_resistance = 0.002 + 0.008 * friction
        self.speed *= max(0.0, 1.0 - self.spec.drag - rolling_resistance)
        self.lateral_speed *= 1.0 - self.spec.drag

        # adhérence reduit la glissade laterale.
        lateral_grip = grip * (DRIFT_GRIP_FACTOR if self.drifting else 1.0)
        self.lateral_speed *= 1.0 - lateral_grip

        if abs(self.speed) < 0.01:
            self.speed = 0.0
        if abs(self.lateral_speed) < 0.01:
            self.lateral_speed = 0.0

        # Repere de la voiture : avant = (sin(a), -cos(a)),
        # droite = (cos(a), sin(a)).
        angle_rad = math.radians(self.angle)
        dx = self.speed * math.sin(angle_rad) + self.lateral_speed * math.cos(angle_rad)
        dy = -self.speed * math.cos(angle_rad) + self.lateral_speed * math.sin(angle_rad)

        self.x += dx
        self.y += dy

        # Conserve la direction reelle du mouvement pour les recuperations.
        if dx != 0 or dy != 0:
            self.velocity_angle = math.degrees(math.atan2(dx, -dy)) % 360
        else:
            self.velocity_angle = self.angle % 360

        margin = max(CAR_WIDTH, CAR_HEIGHT) // 2
        self.x = max(margin, min(WINDOW_WIDTH - margin, self.x))
        self.y = max(margin, min(WINDOW_HEIGHT - margin, self.y))

    def build_sprite(self) -> pygame.Surface:
        """
        Charge et redimensionne l'image de la voiture.

        Sortie: pygame.Surface: Image de la voiture redimensionné.
        """

        image_path = self.spec.image_path
        if not Path(image_path).is_absolute():
            image_path = Path(__file__).resolve().parent.parent / image_path
        car_image = pygame.image.load(str(image_path)).convert_alpha()

        car_image = pygame.transform.scale(car_image, (CAR_WIDTH, CAR_HEIGHT))

        # Les sprites sont orientes vers le bas.
        # Le jeu considere l'angle 0 comme vers le haut.
        car_image = pygame.transform.rotate(car_image, 180)

        return car_image

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """
        Prépare le sprite de la voiture pour son affichage.

        Sorite: tuple[pygame.Surface, pygame.Rect]: Image de la voiture tournée et son rectangle de collision.
        """
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))

        return rotated, rect

    def activate_boost(self, power, duration, source="boost"):
        """
        Active un bonus d'accélération temporaire.

        Args: power(float): Puissance du boost (ajoutée à l'accélération de base).
              duration(int): Durée du boost en frames.
              source(str): Origine du boost (champignon, etoile, etc.)
        """
        self.boost_power = power
        self.boost_timer = duration
        self.boost_source = source

    def update_boost(self):
        """
        Diminue la durée du boost.
        Desactive le bonus lorsqu'il est terminé.
        """
        if self.boost_timer > 0:
            self.boost_timer -= 1

            if self.boost_timer == 0:
                self.boost_power = 0.0
                self.boost_source = None

    def activate_star(self, duration):
        """
        Active l'invulnerabilite temporaire.

        Args: duration(int): Durée de l'invulnerabilité en frames.
        """
        self.invulnerable_timer = duration

    def apply_slow(self, duration):
        """
        Ralentit la voiture temporairement.

        Args: duration(int): Durée du ralentissement en frames.

        Sortie: bool: True si le ralentissement a été appliqué, False si la voiture est invulnérable.
        """
        if self.invulnerable_timer > 0:
            return False

        self.speed *= 0.5
        self.lateral_speed *= 0.5
        self.slow_timer = duration
        return True

    def apply_stop(self, duration):
        """
        Arrête la voiture temporairement.

        Args: duration(int): Durée de l'immobilisation en frames.

        Sortie: bool: True si l'arrêt a été appliqué, False si la voiture est invulnérable.
        """
        if self.invulnerable_timer > 0:
            return False

        self.speed = 0.0
        self.velocity_angle = self.angle
        self.lateral_speed = 0.0
        self.stopped_timer = duration
        return True

    def update_effects(self):
        """
        Met à jour la durée de tous les effets temporaires.
        """
        self.update_boost()

        if self.slow_timer > 0:
            self.slow_timer -= 1

        if self.stopped_timer > 0:
            self.stopped_timer -= 1

            if self.stopped_timer > 0:
                self.speed = 0.0
                self.lateral_speed = 0.0

        if self.invulnerable_timer > 0:
            self.invulnerable_timer -= 1

    def get_active_effects(self):
        """
        Retourne les effets actifs et leur durée restante.

        Sortie: list[dict]: Liste des effets actifs avec leur nom, durée restante, durée totale et image associée.
        """
        effects = []

        if self.boost_timer > 0:
            effects.append({"name": "Champignon", "timer": self.boost_timer, "duration": 90, "image": "champignon"})

        if self.slow_timer > 0:
            effects.append({"name": "Banane", "timer": self.slow_timer, "duration": 120, "image": "banane"})

        if self.stopped_timer > 0:
            effects.append({"name": "Bombe", "timer": self.stopped_timer, "duration": 90, "image": "bombe"})

        if self.invulnerable_timer > 0:
            effects.append({"name": "Étoile", "timer": self.invulnerable_timer, "duration": 600, "image": "etoile"})

        return effects
