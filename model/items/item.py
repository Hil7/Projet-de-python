
from math import hypot


class PlacedItem:
    """
    Represente un objet depose sur la piste.

    Peut etre une banane ou une bombe.
    """

    def __init__(self, item_type, x, y, timer=0, radius=100):
        self.item_type = item_type
        self.x = x
        self.y = y
        self.timer = timer
        self.radius = radius


class Item:
    """
    Represente un objet que le joueur peut utiliser.
    """

    def __init__(self, item_type):
        self.item_type = item_type

    def activate(self, game_model):
        """
        Active l'effet correspondant a l'objet.

        Retourne True si l'objet a bien ete utilise.
        """

        car = game_model.car

        if car is None:
            return False

        # Champignon : boost temporaire
        if self.item_type == "champignon":

            car.activate_boost(0.20, 90, source="champignon")
            print("Champignon utilise !")
            return True

        # Banane : depose une banane derriere la voiture
        elif self.item_type == "banane":

            y = car.y + 50 if car.speed >= 0 else car.y - 50

            game_model.placed_items.append(
                PlacedItem(
                    item_type="banane",
                    x=car.x,
                    y=y
                )
            )

            print("Banane deposee !")
            return True

        # Bombe : depose une bombe derriere la voiture
        elif self.item_type == "bombe":

            y = car.y + 50 if car.speed >= 0 else car.y - 50

            game_model.placed_items.append(
                PlacedItem(
                    item_type="bombe",
                    x=car.x,
                    y=y,
                    timer=120,
                    radius=110
                )
            )

            print("Bombe deposee !")
            return True

        # Etoile : invulnerabilite pendant 10 secondes
        elif self.item_type == "etoile":

            car.activate_star(600)
            print("Etoile activee !")
            return True

        # Carapace bleue : bombe directement sur l'adversaire
        elif self.item_type == "carapace_bleue":

            opponent = game_model.opponent_car

            if opponent is None:
                print("Aucun adversaire disponible pour la carapace bleue.")
                return False

            game_model.placed_items.append(
                PlacedItem(
                    item_type="bombe",
                    x=opponent.x,
                    y=opponent.y,
                    timer=30,
                    radius=110
                )
            )

            print("Carapace bleue lancee !")
            return True

        return False
