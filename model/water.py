from model.terrain import Terrain

class Water(Terrain):

    def __init__(self):
        super().__init__(
            grip=0.05,
            friction=0.05,
            traction=0.1,
            image_path="terrains/Water_Tile.png"
        )