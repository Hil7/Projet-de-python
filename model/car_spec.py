from constants import CAR_ACCELERATION

# Caractéristiques des modèles de voitures
class CarSpec:
    """
    Caractéristiques d un modèle de voiture.

    - acceleration : multiplicateur de CAR_ACCELERATION.
    - handling     : maniabilité, en degrés tournés par image.
    - drag         : aérodynamisme, part de la vitesse perdue a chaque frame (plus la valeur est petite, meilleure est la voiture).
    - name/image_path : design, purement esthetique.
    """
    def __init__(self, name: str, image_path: str, acceleration: float, handling: float, drag: float):
        """
        Initialise les caractéristiques d'un modèle de voiture

        Args: name(str): Nom du modèle de voiture.
              image_path(str): Chemin vers l'image représentant le modèle de voiture.
              acceleration(float): Multiplicateur d'accélération'
              handling(float): Angle de rotation par image, en degrés
              drag(float): Coefficient de résistance à l'air

        """
        self.name: str = name
        self.image_path: str = image_path
        self.acceleration: float = acceleration
        self.handling: float = handling
        self.drag: float = drag

    def top_speed(self) -> float:
        """Vitesse maximale approximative (acceleration / frottements)
        
           Sortie: float: Vitesse maximale approximative de la voiture (CAR_ACCELERATION * acceleration / drag)
        
        """
        return CAR_ACCELERATION * self.acceleration / self.drag

CAR_SPECS = [
    CarSpec("Berline noire", "cars/car_01.png", 1.0, 3.0, 0.0100),
    CarSpec("Police", "cars/car_02.png", 1, 3.6, 0.0100),
    CarSpec("Urus Rouge", "cars/car_04.png", 1.3, 2.6, 0.0115),
    CarSpec("Mustang jaune", "cars/car_22.png", 1.1, 2.4, 0.0095),
    CarSpec("Supercar bleue", "cars/car_28.png", 1.5, 2.2, 0.0110),
]
