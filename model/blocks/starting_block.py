"""Définition des emplacements de départ des joueurs."""

from model.blocks.block import Block

class StartingBlock(Block):
    """Emplacement de départ associé à un identifiant de joueur."""

    def __init__(self, col: int, row: int, player_id: int, angle: int = 0) -> None:
        """
        Initialise un emplacement de départ à une position donnée sur la grille.

        Args: col(int): Indice de la colonne de l'emplacement de départ.
              row(int): Indice de la ligne de l'emplacement de départ.
              player_id(int): Identifiant du joueur associé à cet emplacement.
              angle(int): Orientation de l'emplacement de départ en degrés.
        """
        super().__init__(col, row)
        self.player_id = player_id
        self.angle = angle
