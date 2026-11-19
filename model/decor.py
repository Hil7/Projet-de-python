class Decor:
    """Element de decor non bloquant place sur une case du circuit."""

    def __init__(self, col: int, row: int, image_path: str,
                 name: str = "decor", width: int = 64, height: int = 64):
        self.col = col
        self.row = row
        self.image_path = image_path
        self.name = name
        self.width = width
        self.height = height
        self.blocking = False
        self.visible = True

    def pixel_position(self, tile_size: int = 64):
        """Positionne le decor au centre de la case."""
        x = self.col * tile_size + (tile_size - self.width) // 2
        y = self.row * tile_size + (tile_size - self.height) // 2
        return x, y
