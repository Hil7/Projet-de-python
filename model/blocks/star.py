from model.blocks.item import Item

class Star(Item):
    """Objet qui rend la voiture temporairement invincible."""

    def __init__(self, col, row, duration=180):
        super().__init__(col, row)
        self.duration = duration

    def activate(self, car):
        car.activate_star(self.duration)