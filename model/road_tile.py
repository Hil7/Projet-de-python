from model.terrain import Terrain

class RoadTile:

    def __init__(self, col, row, terrain: Terrain, image_path: str = None):
        self.col = col
        self.row = row
        self.terrain = terrain

        if image_path is not None:
            self.image_path = image_path
        else:
            self.image_path = terrain.image_path

    def get_terrain(self) -> Terrain:
        return self.terrain

    def get_image_path(self) -> str:
        return self.image_path