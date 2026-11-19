from model.blocks.item import Item

class BlueShell(Item):
    """Objet qui cible la voiture en tête de la course."""

    def __init__(self, col, row, slow_power=0.1):
        super().__init__(col, row)
        self.slow_power = slow_power

    def activate(self, car):
        if car.star_duration > 0:
            return
        car.speed *= self.slow_power