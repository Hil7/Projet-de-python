from model.blocks.item import Item

class Bomb(Item):
    """Objet qui ralentit fortement la voiture."""

    def __init__(self, col, row, slow_power=0.2):
        super().__init__(col, row)
        self.slow_power = slow_power

    def activate(self, car):
        if car.star_duration > 0:
            return
        car.speed *= self.slow_power