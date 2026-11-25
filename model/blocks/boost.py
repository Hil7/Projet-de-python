from model.blocks.block import Block


class Boost(Block):
    """
    Represente un bloc de boost.

    Lorsque la voiture passe dessus, elle recoit
    une acceleration supplementaire temporaire.
    """

    def __init__(self, col, row, power=0.15, duration=180):
        super().__init__(col, row)

        self.power = power
        self.duration = duration

    def activate(self, car):
        """
        Active un bonus d'acceleration temporaire.
        """

        car.activate_boost(
            self.power,
            self.duration
        )
