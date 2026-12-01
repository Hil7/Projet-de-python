from model.terrain import Terrain

class Water(Terrain):

    def __init__(self):
        super().__init__(
            grip=0.0,
            friction=0.02,
            traction=0.15,
            image_path="terrains/Water_Tile.png"
        )