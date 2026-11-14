import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE,CAR_FREINAGE
)


class Car:
    """
    Represente la voiture du joueur.

    Gere sa position, sa vitesse, son orientation
    et son sprite.
    """
    
    def __init__(self, start_col: int, start_row: int):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2     # horizontal 
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2     #vertical 
        self.speed: float = 0.0
        self.angle: float = 0.0
        self.sprite = self.build_sprite()   # image representant la voiture

    def accelerate(self) -> None:   #augmente la vitesse de la voiture
        """
        Augmente la vitesse de la voiture
        en fonction de la constante CAR_ACCELERATION.
        """
        
        self.speed += CAR_ACCELERATION

    def freinage(self)->None:   # vitesse ne depasse pas 0 pendant le freinage
        if self.speed>0:
            self.speed=max(0,self.speed-CAR_FREINAGE)
        elif self.speed<0:
            self.speed=min(0,self.speed+CAR_FREINAGE)

    def reculer(self)->None:    # vitesse est negative, ne depasse pas -2.0 pendant le recul
        self.speed=max(self.speed-CAR_ACCELERATION,-2.0)

    def update_position(self) -> None:  # actualise la position de la voiture en fonction de sa vitesse et de son angle
        """
        Met a jour la position verticale de la voiture
        en fonction de sa vitesse.

        Maintient la position entre les limites
        verticales definies dans le code.
        """
        self.y += self.speed
        self.y=max(25,min(743,self.y))

    def build_sprite(self) -> pygame.Surface:   #construit l'image de la voiture
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(surf, (255, 0, 0), (0, 0, CAR_WIDTH,
                         CAR_HEIGHT), border_radius=5)
        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """
        Prepare le sprite de la voiture pour son affichage.

        Effectue une rotation selon l'angle de la voiture
        et calcule son rectangle de positionnement.
        """
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect
