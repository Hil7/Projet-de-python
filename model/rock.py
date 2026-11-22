from model.terrain import Terrain

class Rock(Terrain):

    def __init__(self):
        super().__init__(
            grip=0.7,
            friction=0.8,
            traction=0.7,
            image_path="terrains/rocky.png"
        )