"""Classe de base des éléments positionnés sur la grille du circuit."""

class Block:
    """Représente un élément repéré par une colonne et une ligne."""

    def __init__(self, col: int, row: int) -> None:
        """
        Initialise un élément à une position donnée sur la grille/

        Args: col(int): Indice de la colonne de l'élément.
              row(int): Indice de la ligne de l'élément.

        """
        self.col = col
        self.row = row
