from model.terrain import Terrain

class Grass(Terrain):

    def __init__(self):
        super().__init__(
            grip=0.5,
            friction=0.7,
            traction=0.5,
            image_path="terrains/Grass_Tile.png"
        )