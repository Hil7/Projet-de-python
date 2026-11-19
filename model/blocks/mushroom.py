
from model.blocks.item import Item


class Mushroom(Item):
    """Objet qui donne un boost temporaire."""

    def __init__(self, col, row, power=2.0, duration=90):
        super().__init__(col, row)
        self.power = power
        self.duration = duration

    def activate(self, car):
        car.activate_boost(self.power, self.duration)
