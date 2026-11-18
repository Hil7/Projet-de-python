import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE,CAR_FREINAGE
)


class Car:

    def __init__(self, start_col: int, start_row: int):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed: float = 0.0
        self.angle: float = 0.0
        self.boost_power = 0
        self.boost_duration = 0
        self.sprite = self.build_sprite()
        self.star_duration = 0

    def accelerate(self) -> None:
        self.speed += CAR_ACCELERATION

    def activate_boost(self, power, duration):
        self.boost_power = power
        self.boost_duration = duration

    def freinage(self)->None:
        if self.speed>0:
            self.speed=max(0,self.speed-CAR_FREINAGE)
        elif self.speed<0:
            self.speed=min(0,self.speed+CAR_FREINAGE)

    def reculer(self)->None:
        self.speed=max(self.speed-CAR_ACCELERATION,-2.0)

    def update_position(self) -> None:
        if self.star_duration > 0:
            self.star_duration -= 1
        if self.boost_duration > 0:
            self.speed = min(self.speed + self.boost_power / 90, 4.0)
            self.boost_duration -= 1
        #self.y += self.speed
        #self.y=max(25,min(743,self.y))
        rad = math.radians(self.angle)
        self.x -= self.speed * math.sin(rad)
        self.y += self.speed * math.cos(rad)

        #Limites fenêtre
        self.x=max(15,min(1009,self.x))
        self.y=max(25,min(743,self.y))

    def build_sprite(self) -> pygame.Surface:
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(surf, (255, 0, 0), (0, 0, CAR_WIDTH,
                         CAR_HEIGHT), border_radius=5)
        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect

    def turn_left(self) -> None:
        if self.speed != 0:
            self.angle -= 3.0

    def turn_right(self) -> None:
        if self.speed != 0:
            self.angle += 3.0

    def activate_boost(self, power, duration):
        self.boost_power = power
        self.boost_duration = duration

    def activate_star(self, duration):
        self.star_duration = duration
