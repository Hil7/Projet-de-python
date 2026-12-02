"""Définition de la ligne d arrivée d un circuit."""

from model.blocks.block import Block

class FinishLine(Block):
    """Case que les voitures doivent franchir pour terminer un tour."""

    def __init__(self, col: int, row: int) -> None:
        super().__init__(col, row)
