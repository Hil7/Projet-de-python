
from model.terrain import Terrain


class RoadTile:
    """
    Represente une case individuelle du circuit.

    Stocke sa position, son terrain physique
    et son image graphique.
    """

    def __init__(
        self,
        col: int,
        row: int,
        terrain: Terrain,
        image_path: str = None
    ):
        self.col = col
        self.row = row
        self.terrain = terrain

        # Image graphique de la case
        if image_path is not None:
            self.image_path = image_path
        else:
            self.image_path = terrain.image_path

    def get_terrain(self) -> Terrain:
        """
        Retourne le terrain physique contenu dans cette case.
        """
        return self.terrain

    def get_image_path(self) -> str:
        """
        Retourne le chemin de l'image graphique de la case.
        """
        return self.image_path
