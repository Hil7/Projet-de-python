"""Définition de la ligne d arrivée d un circuit."""

from model.blocks.block import Block

class FinishLine(Block):
    """Case que les voitures doivent franchir pour terminer un tour."""

    def __init__(self, col: int, row: int) -> None:
        """
        Initialise la ligne d'arrivée à une position donnée sur la grille.

        Args: col(int): Indice de la colonne de la ligne d'arrivée.
              row(int): Indice de la ligne de la ligne d'arrivée.
        """
        super().__init__(col, row)
