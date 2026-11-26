from model.terrain import Terrain

class Road(Terrain):

    def __init__(self):
        super().__init__(
            grip=1.0,
            friction=0.9,
            traction=1.0,
            image_path="terrains/Road.png"
        )