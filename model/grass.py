from model.terrain import Terrain

class Grass(Terrain):

    def __init__(self):
        super().__init__(
            grip=0.55,
            friction=0.15,
            traction=0.65,
            image_path="terrains/Grass_Tile.png"
        )