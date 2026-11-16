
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

    def activate(self, game_model, player_id=1):
        """
        Active l'effet correspondant a l'objet
        pour le joueur demande.
        """

        # Recuperation de la voiture du joueur
        cars = getattr(game_model, "cars", [])

        if player_id < 1 or player_id > len(cars):
            if player_id == 1:
                car = game_model.car
            else:
                return False
        else:
            car = cars[player_id - 1]

        if car is None:
            return False

        # Recuperation de la voiture adverse
        if len(cars) >= 2:
            opponent = cars[1] if player_id == 1 else cars[0]
        else:
            opponent = game_model.opponent_car

        # Champignon : boost temporaire
        if self.item_type == "champignon":
            car.activate_boost(0.20, 90, source="champignon")
            print(f"Champignon utilise par le joueur {player_id} !")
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

            print(f"Banane deposee par le joueur {player_id} !")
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

            print(f"Bombe deposee par le joueur {player_id} !")
            return True

        # Etoile : invulnerabilite pendant 10 secondes
        elif self.item_type == "etoile":
            car.activate_star(600)
            print(f"Etoile activee par le joueur {player_id} !")
            return True

        # Carapace bleue : bombe directement sur l'adversaire
        elif self.item_type == "carapace_bleue":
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

            print(f"Carapace bleue lancee par le joueur {player_id} !")
            return True

        return False
