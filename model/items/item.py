
from math import hypot
import math


class PlacedItem:
    """
    Represente un objet depose sur la piste.

    Peut etre une banane ou une bombe.
    """

    def __init__(self, item_type, x, y, timer=0, radius=100, owner_id=None, safe_timer=0, target_player_id=None):
        self.item_type = item_type
        self.x = x
        self.y = y
        self.timer = timer
        self.radius = radius
        self.owner_id = owner_id
        # Delai pendant lequel le proprietaire ne peut pas declencher
        # immediatement l'objet qu'il vient de deposer.
        self.safe_timer = safe_timer
        self.target_player_id = target_player_id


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

        # Position derriere la voiture, en tenant compte de son orientation.
        # angle = 0 signifie que l'avant de la voiture pointe vers le haut.
        angle_rad = math.radians(car.angle)
        offset = 45
        item_x = car.x - math.sin(angle_rad) * offset
        item_y = car.y + math.cos(angle_rad) * offset

        # Champignon : boost temporaire
        if self.item_type == "champignon":
            car.activate_boost(0.20, 90, source="champignon")
            print(f"Champignon utilise par le joueur {player_id} !")
            return True

        # Banane : depose une banane derriere la voiture
        elif self.item_type == "banane":
            game_model.placed_items.append(
                PlacedItem(
                    item_type="banane",
                    x=item_x,
                    y=item_y,
                    owner_id=player_id,
                    safe_timer=25
                )
            )

            print(f"Banane deposee par le joueur {player_id} !")
            return True

        # Bombe : depose une bombe derriere la voiture
        elif self.item_type == "bombe":
            game_model.placed_items.append(
                PlacedItem(
                    item_type="bombe",
                    x=item_x,
                    y=item_y,
                    timer=300,
                    radius=110,
                    owner_id=player_id,
                    safe_timer=25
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

            opponent_id = 2 if player_id == 1 else 1
            game_model.placed_items.append(
                PlacedItem(
                    item_type="carapace_bleue",
                    x=car.x,
                    y=car.y,
                    owner_id=player_id,
                    target_player_id=opponent_id
                )
            )

            print(f"Carapace bleue lancee par le joueur {player_id} !")
            return True

        return False
