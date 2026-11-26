from dataclasses import dataclass
from constants import CAR_ACCELERATION

#Spécifications des voitures
class CarSpec:
    """
    Caracteristiques d'un modele de voiture.

    - acceleration : multiplicateur de CAR_ACCELERATION.
    - handling     : maniabilite, en degres tournes par frame.
    - drag         : aerodynamisme, part de la vitesse perdue a chaque
                     frame (plus la valeur est petite, meilleure est
                     la voiture).
    - name / image_path : design, purement esthetique.
    """
    def __init__(self, name: str, image_path: str, acceleration: float, handling: float, drag: float):
        self.name: str = name
        self.image_path: str = image_path
        self.acceleration: float = acceleration
        self.handling: float = handling
        self.drag: float = drag

    #propriété : renvoie la vitesse maximale approximative de la voiture, en fonction de son acceleration et de son drag.
    def top_speed(self) -> float:
        """Vitesse maximale approximative (acceleration / frottements)."""
        return CAR_ACCELERATION * self.acceleration / self.drag

CAR_SPECS = [
    CarSpec("Berline noire",  "cars/car_01.png", 1.0, 3.0, 0.0100),
    CarSpec("Police",         "cars/car_02.png", 0.9, 3.6, 0.0100),
    CarSpec("Urus Rouge",          "cars/car_04.png", 1.3, 2.6, 0.0115),
    CarSpec("Mustang jaune",   "cars/car_22.png", 1.1, 2.4, 0.0095),
    CarSpec("Supercar bleue", "cars/car_28.png", 1.5, 2.2, 0.0110),
]