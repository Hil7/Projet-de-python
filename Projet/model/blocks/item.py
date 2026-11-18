
from model.blocks.block import Block


class Item(Block):
    """Classe mere de tous les objets du jeu."""

    def __init__(self, col, row):
        super().__init__(col, row)

    def activate(self, car):
        raise NotImplementedError("Chaque objet doit definir son propre effet.")
