import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE,CAR_FREINAGE, WINDOW_WIDTH, WINDOW_HEIGHT
)


class Car:

    def __init__(self, start_col: int, start_row: int, typecar: str):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed: float = 0.0
        self.angle: float = 0.0
        self.typecar = typecar 
        self.sprite = self.build_sprite()

        

    def accelerate(self) -> None:
        self.speed += CAR_ACCELERATION

    def freinage(self)->None:
        if self.speed>0:
            self.speed=max(0,self.speed-CAR_FREINAGE)
        elif self.speed<0:
            self.speed=min(0,self.speed+CAR_FREINAGE)

    def reculer(self)->None:
        self.speed=max(self.speed-CAR_ACCELERATION,-2.0)

    def update_position(self) -> None:
        rad = math.radians(self.angle)
        self.x -= self.speed * math.sin(rad)
        self.y += self.speed * math.cos(rad)

        #éviter que la voiture sorte de l'écran
        margin = max(CAR_WIDTH, CAR_HEIGHT) // 2
        self.x = max(margin, min(WINDOW_WIDTH - margin, self.x))
        self.y = max(margin, min(WINDOW_HEIGHT - margin, self.y))

    def build_sprite(self) -> pygame.Surface:
        # Utiliser une image pour la voiture
        car_image = pygame.image.load(self.typecar).convert_alpha()
        car_image = pygame.transform.scale(car_image, (CAR_WIDTH, CAR_HEIGHT))
        return car_image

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
