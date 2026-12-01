from model.terrain import Terrain

class Wall(Terrain):

    def __init__(self):
        super().__init__(
            grip=0,
            friction=0,
            traction=0,
            image_path=None
        )