from model.terrain import Terrain

class Void(Terrain):

    def __init__(self):
        super().__init__(
            grip=0,
            friction=0,
            traction=0,
            image_path="None"
        )