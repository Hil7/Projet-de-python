from model.terrain import Terrain

class Dirt(Terrain):

    def __init__(self):
        super().__init__(
            grip=0.3,
            friction=0.5,
            traction=0.4,
            image_path="terrains/Soil_Tile.png"
        )