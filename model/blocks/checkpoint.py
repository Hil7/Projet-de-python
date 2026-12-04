"""Définition des checkpoints d un circuit."""

from model.blocks.block import Block

class Checkpoint(Block):
    """Point de passage à valider dans l ordre pendant une course."""

    def __init__(self, col: int, row: int, checkpoint_id: int) -> None:
        """
        Initialise un checkpoint à une position donnée sur la grille.

        Args: col(int): Indice de la colonne du checkpoint.
              row(int): Indice de la ligne du checkpoint.
              checkpoint_id(int): Identifiant unique du checkpoint.
        """
        super().__init__(col, row)
        self.checkpoint_id = checkpoint_id
