from model.terrain import Terrain

class Ice(Terrain):

    def __init__(self):
        super().__init__(
            grip=0.1,
            friction=0.05,
            traction=0.2,
            image_path="terrains/ice.png"
        )