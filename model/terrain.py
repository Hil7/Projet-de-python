"""Propriétés physiques communes aux différents types de terrain."""

from typing import Optional

class Terrain:
    """Décrit l adhérence, le frottement et la traction d une surface."""

    def __init__(self,grip: float,friction: float,traction: float,image_path: Optional[str] = None,) -> None:
        self.grip = grip
        self.friction = friction
        self.traction = traction
        self.image_path = image_path
