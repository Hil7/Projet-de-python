"""Définition des checkpoints d un circuit."""

from model.blocks.block import Block

class Checkpoint(Block):
    """Point de passage à valider dans l ordre pendant une course."""

    def __init__(self, col: int, row: int, checkpoint_id: int) -> None:
        super().__init__(col, row)
        self.checkpoint_id = checkpoint_id
