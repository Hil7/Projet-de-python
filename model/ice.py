from model.terrain import Terrain

class Ice(Terrain):

    def __init__(self):
        super().__init__(
            grip=0.05,
            friction=0.01,
            traction=0.3,
            image_path="terrains/ice.png"
        )