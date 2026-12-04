"""Objets utilisables par les joueurs et objets déposés sur la piste."""

import math

class PlacedItem:
    """
    Représente un objet déposé sur la piste.

    Peut etre une banane ou une bombe.
    """

    def __init__(self,item_type,x,y,timer=0,radius=100,owner_id=None,safe_timer=0,target_player_id=None):
        """
        Initialise un objet déposé sur la piste à une position donnée.

        Args: item_type(str): Type de l'objet déposé (banane, bombe,...)
                x(float): Position horizontale de l'objet 
                y(float): Position verticale de l'objet
                timer(int): Durée de vie de l'objet (0 par défaut)
                radius(int): Rayon d'effet de l'objet (100 par défaut)
                owner_id(int): Identifiant du joueur qui a déposé l'objet
                safe_timer(int): Durée de protection après le dépôt de l'objet
                target_player_id(int): Identifiant du joueur ciblé par l'objet
        """
        self.item_type = item_type
        self.x = x
        self.y = y
        self.timer = timer
        self.radius = radius
        self.owner_id = owner_id
        self.safe_timer = safe_timer
        self.target_player_id = target_player_id

class Item:
    """
    Représente un objet que le joueur peut utiliser.
    """

    def __init__(self, item_type):
        """
        Initialise un objet utilisable par le joueur.
        
        Args: item_type(str): Type de l'objet (champignon, banane, bombe, etoile, carapace_bleue)
        """
        self.item_type = item_type

    def activate(self, game_model, player_id=1):
        """
        Active l'effet correspondant a l'objet
        pour le joueur demande.

        Args: game_model(GameModel): Instance du modèle de jeu contenant l'état actuel du jeu.
              player_id(int): Identifiant du joueur qui utilise l'objet (1 ou 2)

        Sortie: bool: True si l'objet a été activé avec succès, False sinon
        """

        cars = game_model.cars
        if player_id < 1 or player_id > len(cars):
            return False

        car = cars[player_id - 1]
        opponent = cars[2 - player_id] if len(cars) > 1 else None

        # Position derrière la voiture, selon son orientation.
        angle_rad = math.radians(car.angle)
        offset = 45
        item_x = car.x - math.sin(angle_rad) * offset
        item_y = car.y + math.cos(angle_rad) * offset

        # Champignon : boost temporaire
        if self.item_type == "champignon":
            car.activate_boost(0.20, 90, source="champignon")
            print(f"Champignon utilisé par le joueur {player_id} !")
            return True

        # Banane : déposé une banane derrière la voiture
        elif self.item_type == "banane":
            game_model.placed_items.append(PlacedItem(item_type="banane", x=item_x, y=item_y, owner_id=player_id, safe_timer=25))
            print(f"Banane déposée par le joueur {player_id} !")
            return True

        # Bombe : déposé une bombe derrière la voiture
        elif self.item_type == "bombe":
            game_model.placed_items.append(PlacedItem(item_type="bombe", x=item_x, y=item_y, timer=300, radius=110, owner_id=player_id, safe_timer=25))
            print(f"Bombe déposée par le joueur {player_id} !")
            return True

        # Etoile : invulnerabilite pendant 10 secondes
        elif self.item_type == "etoile":
            car.activate_star(600)
            print(f"Étoile activée par le joueur {player_id} !")
            return True

        # Carapace bleue : cible directement l'adversaire
        elif self.item_type == "carapace_bleue":
            if opponent is None:
                print("Aucun adversaire disponible pour la carapace bleue.")
                return False

            opponent_id = 2 if player_id == 1 else 1

            game_model.placed_items.append(PlacedItem(item_type="carapace_bleue", x=car.x, y=car.y, owner_id=player_id, target_player_id=opponent_id))
            print(f"Carapace bleue lancée par le joueur {player_id} !")
            return True

        return False
