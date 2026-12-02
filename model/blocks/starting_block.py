"""Définition des emplacements de départ des joueurs."""

from model.blocks.block import Block

class StartingBlock(Block):
    """Emplacement de départ associé à un identifiant de joueur."""

    def __init__(self, col: int, row: int, player_id: int, angle: int = 0) -> None:
        super().__init__(col, row)
        self.player_id = player_id
        self.angle = angle
