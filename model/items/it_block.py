"""Blocs qui attribuent un objet aléatoire aux joueurs."""

import random

from model.blocks.block import Block
from model.items.item import Item

class ItemBlock(Block):
    """
    Represente un bloc d'objet.

    Donne un objet aleatoire au joueur selon sa rarete.
    """

    ITEMS = [
        ("champignon", 45),
        ("banane", 30),
        ("bombe", 20),
        ("etoile", 8),
        ("carapace_bleue", 2)
    ]

    def __init__(self, col, row):
        super().__init__(col, row)

    def get_random_item(self):
        """
        Tire un objet aleatoire selon les probabilites definies.
        """
        
        item_types = [item[0] for item in self.ITEMS]
        probabilities = [item[1] for item in self.ITEMS]
        selected_item = random.choices(item_types, weights=probabilities, k=1)[0]

        return Item(selected_item)
