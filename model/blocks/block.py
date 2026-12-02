"""Classe de base des éléments positionnés sur la grille du circuit."""

class Block:
    """Représente un élément repéré par une colonne et une ligne."""

    def __init__(self, col: int, row: int) -> None:
        self.col = col
        self.row = row
