from model.terrain import Terrain

class Road(Terrain):

    def __init__(self):
        super().__init__(
            grip=0.9,
            friction=0.9,
            traction=0.9,
            image_path="terrains/Road.png"
        )