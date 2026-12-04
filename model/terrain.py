"""Propriétés physiques communes aux différents types de terrain."""

from typing import Optional

class Terrain:
    """Décrit l adhérence, le frottement et la traction d une surface."""

    def __init__(self,grip: float,friction: float,traction: float,image_path: Optional[str] = None,) -> None:
        """
        Initialise un terrain avec ses propriétés physiques et son image associée.

        Args: grip(float): Adhérence du terrain (0.0 à 1.0).
              friction(float): Coefficient de frottement du terrain (0.0 à 1.0).
              traction(float): Capacité de traction du terrain (0.0 à 1.0).
              image_path(Optional[str]): Chemin de l'image représentant le terrain.
        
        """
        self.grip = grip
        self.friction = friction
        self.traction = traction
        self.image_path = image_path
