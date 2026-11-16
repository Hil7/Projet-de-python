
from constants import GameState, TILE_SIZE

from model.car import Car
from model.circuit import Circuit
from model.circuit_loader import load_all_circuits
from model.race_coord import RaceCoordinator
from model.items.item import Item, PlacedItem

from typing import Optional
from math import hypot


class GameModel:
    """
    Represente les donnees principales du jeu.

    Gere l'etat du jeu, les circuits disponibles,
    les voitures, les blocs et les objets.
    """

    def __init__(self):
        self.state: str = GameState.MENU

        self.circuit: Optional[Circuit] = None

        # Charge automatiquement tous les circuits JSON
        self.tracks = load_all_circuits()

        # Index du circuit selectionne
        self.selected_track = 0

        # Les deux voitures des joueurs
        self.cars: list[Car] = []

        # Compatibilite avec le code existant
        self.car: Optional[Car] = None
        self.opponent_car: Optional[Car] = None

        # Derniere case occupee par chaque voiture
        self.previous_tiles = {
            1: None,
            2: None
        }

        # Compatibilite avec le code existant
        self.previous_tile = None

        # Position du dernier checkpoint valide de chaque joueur
        self.last_checkpoint_positions = {
            1: None,
            2: None
        }

        # Compatibilite avec le code existant
        self.last_checkpoint_position = None

        # Dernier bloc detecte
        self.last_block_event = None

        # Gestion de la progression de la course
        self.race_coordinator = None

        # Objet possede par chaque joueur
        self.held_items = {
            1: None,
            2: None
        }

        # Compatibilite avec le code existant
        self.held_item = None

        # Objets poses sur la piste
        self.placed_items = []

        # Messages temporaires affiches dans le HUD de chaque joueur
        self.player_messages = {1: "", 2: ""}
        self.player_message_timers = {1: 0, 2: 0}

    def change_track(self, direction: int) -> None:
        """
        Change le circuit selectionne.
        direction vaut -1 pour le precedent et 1 pour le suivant.
        """

        if not self.tracks:
            return

        self.selected_track = (
            self.selected_track + direction
        ) % len(self.tracks)

    def load_circuit(self) -> None:
        """
        Charge le circuit correspondant au choix du joueur.
        """

        if not self.tracks:
            print("Aucun circuit disponible.")
            return

        track_data = self.tracks[self.selected_track]

        self.circuit = track_data["circuit"]

        # Initialise le coordinateur pour les deux joueurs
        self.race_coordinator = RaceCoordinator(
            checkpoints=self.circuit.checkpoints,
            total_laps=track_data["laps"],
            player_ids=[1, 2]
        )

        # Cree les deux voitures
        self.spawn_car()

        # Reinitialise la detection des blocs
        self.previous_tiles = {
            1: None,
            2: None
        }

        self.previous_tile = None
        self.last_block_event = None

        # Reinitialise les positions de checkpoint
        self.last_checkpoint_positions = {
            1: None,
            2: None
        }

        self.last_checkpoint_position = None

        # Reinitialise les objets
        self.held_items = {
            1: None,
            2: None
        }

        self.held_item = None
        self.placed_items = []
        self.player_messages = {1: "", 2: ""}
        self.player_message_timers = {1: 0, 2: 0}

    def spawn_car(self) -> None:
        """
        Cree les deux voitures sur leurs blocs de depart.
        """

        if self.circuit is None:
            return

        starting_blocks = self.circuit.starting_blocks

        # Recherche les blocs de depart de chaque joueur
        start_positions = {}

        for player_id in [1, 2]:
            start_block = next(
                (
                    block for block in starting_blocks
                    if block.player_id == player_id
                ),
                None
            )

            if start_block is not None:
                start_positions[player_id] = (
                    start_block.col,
                    start_block.row
                )
            else:
                # Positions par defaut si aucun bloc n'existe
                start_positions[player_id] = (
                    player_id,
                    1
                )

        # Creation des deux voitures
        self.cars = [
            Car(
                start_col=start_positions[1][0],
                start_row=start_positions[1][1],
                typecar="cars/car_01.png"
            ),
            Car(
                start_col=start_positions[2][0],
                start_row=start_positions[2][1],
                typecar="cars/car_02.png"
            )
        ]

        # References individuelles
        self.car = self.cars[0]
        self.opponent_car = self.cars[1]

        # Positions initiales avant le premier checkpoint
        for player_id, car in enumerate(self.cars, start=1):
            self.last_checkpoint_positions[player_id] = (
                car.x,
                car.y
            )

        self.last_checkpoint_position = (
            self.last_checkpoint_positions[1]
        )

    def respawn_car(self, player_id: int) -> None:
        """
        Replace une voiture a son dernier checkpoint valide.
        """

        if player_id < 1 or player_id > len(self.cars):
            return

        car = self.cars[player_id - 1]
        position = self.last_checkpoint_positions[player_id]

        if position is None:
            return

        car.x, car.y = position
        car.speed = 0.0

    def show_player_message(self, player_id: int, message: str, duration: int = 180):
        """Enregistre un message temporaire pour un joueur."""
        self.player_messages[player_id] = message
        self.player_message_timers[player_id] = duration

    def detect_block_passage(self, player_id: int):
        """
        Detecte si une voiture entre sur un checkpoint,
        un boost, un bloc d'objet ou la ligne d'arrivee.
        """

        if self.circuit is None:
            return None

        if player_id < 1 or player_id > len(self.cars):
            return None

        car = self.cars[player_id - 1]

        # Convertit la position en pixels en coordonnees de grille
        col = int(car.x // TILE_SIZE)
        row = int(car.y // TILE_SIZE)

        current_tile = (col, row)

        # Evite de detecter plusieurs fois le meme bloc
        if current_tile == self.previous_tiles[player_id]:
            return None

        self.previous_tiles[player_id] = current_tile

        # Compatibilite avec l'ancien attribut
        if player_id == 1:
            self.previous_tile = current_tile

        # Recherche un checkpoint
        for checkpoint in self.circuit.checkpoints:
            if checkpoint.col == col and checkpoint.row == row:
                return ("checkpoint", checkpoint)

        # Recherche un boost
        for boost in self.circuit.boosts:
            if boost.col == col and boost.row == row:
                return ("boost", boost)

        # Recherche un bloc d'objet
        for item_block in self.circuit.item_blocks:
            if item_block.col == col and item_block.row == row:
                return ("item_block", item_block)

        # Recherche la ligne d'arrivee
        finish_line = self.circuit.finish_line

        if finish_line is not None:
            if finish_line.col == col and finish_line.row == row:
                return ("finish_line", finish_line)

        return None

    def check_void(self, player_id: int) -> None:
        """
        Verifie si une voiture se trouve dans le vide.
        Si c'est le cas, elle revient a son dernier checkpoint.
        """

        if self.circuit is None:
            return

        if player_id < 1 or player_id > len(self.cars):
            return

        car = self.cars[player_id - 1]

        terrain = self.circuit.get_terrain_at_pixel(
            car.x,
            car.y
        )

        if terrain is self.circuit.void_terrain:
            self.respawn_car(player_id)

    def update_checkpoint_position(
        self,
        player_id: int,
        block_type,
        result
    ) -> None:
        """
        Memorise la position du dernier checkpoint valide.
        """

        if block_type != "checkpoint":
            return

        if result != "checkpoint_validated":
            return

        if player_id < 1 or player_id > len(self.cars):
            return

        car = self.cars[player_id - 1]

        self.last_checkpoint_positions[player_id] = (
            car.x,
            car.y
        )

        # Compatibilite avec l'ancien attribut
        if player_id == 1:
            self.last_checkpoint_position = (
                car.x,
                car.y
            )

    def use_item(self, player_id: int = 1) -> bool:
        """
        Utilise l'objet actuellement possede par un joueur.
        """

        if player_id not in self.held_items:
            return False

        item = self.held_items[player_id]

        if item is None:
            return False

        if item.activate(self, player_id):
            self.held_items[player_id] = None

            if player_id == 1:
                self.held_item = None

            return True

        return False

    def get_cars(self):
        """
        Retourne toutes les voitures presentes dans la course.
        """

        return self.cars

    def update_placed_items(self) -> None:
        """
        Met a jour les bananes et les bombes deposees sur la piste.
        """

        cars = self.get_cars()

        for placed_item in self.placed_items[:]:

            # BANANE
            if placed_item.item_type == "banane":

                for car in cars:
                    distance = hypot(
                        car.x - placed_item.x,
                        car.y - placed_item.y
                    )

                    if distance < 25:
                        car.apply_slow(120)

                        self.placed_items.remove(placed_item)

                        print("Une voiture a glisse sur une banane !")
                        break

            # BOMBE
            elif placed_item.item_type == "bombe":

                if placed_item.timer > 0:
                    placed_item.timer -= 1

                if placed_item.timer <= 0:

                    # Verifie les voitures dans le rayon d'explosion
                    for car in cars:
                        distance = hypot(
                            car.x - placed_item.x,
                            car.y - placed_item.y
                        )

                        if distance <= placed_item.radius:
                            car.apply_stop(90)

                    self.placed_items.remove(placed_item)

                    print("Explosion !")

    # --------------------------------------------------
    # MISE A JOUR GENERALE
    # --------------------------------------------------

    def update(self) -> None:
        """
        Met a jour les donnees du jeu pendant la course.
        """

        if self.state != GameState.RACING:
            return

        if self.circuit is None or len(self.cars) != 2:
            return

        # La course s'arrete des qu'un joueur a gagne.
        if self.race_coordinator is not None and self.race_coordinator.winner is not None:
            return

        # Met a jour les effets temporaires des voitures
        for car in self.cars:
            car.update_effects()

        # Met a jour les objets poses sur la piste
        self.update_placed_items()

        # Mise a jour de chaque joueur
        for player_id, car in enumerate(self.cars, start=1):
            if self.race_coordinator.winner is not None:
                break

            # Met a jour la position
            car.update_position()

            # Verifie si la voiture est dans le vide
            self.check_void(player_id)

            # Detecte le passage sur les blocs
            block_event = self.detect_block_passage(player_id)

            if block_event is None:
                continue

            block_type, block = block_event

            # Active le boost directement
            if block_type == "boost":
                block.activate(car)
                # Les boosts sont consommables une seule fois pour les deux joueurs.
                if block in self.circuit.boosts:
                    self.circuit.boosts.remove(block)
                self.show_player_message(player_id, "Boost recupere !")
                print(f"Boost active pour le joueur {player_id} !")

            # Bloc d'objet : disparition globale apres le premier passage.
            elif block_type == "item_block":
                if block in self.circuit.item_blocks:
                    self.circuit.item_blocks.remove(block)

                if self.held_items[player_id] is None:
                    self.held_items[player_id] = block.get_random_item()
                    if player_id == 1:
                        self.held_item = self.held_items[player_id]
                    item_name = self.held_items[player_id].item_type.replace("_", " ").capitalize()
                    self.show_player_message(player_id, f"{item_name} recupere !")
                    print(f"Joueur {player_id} a obtenu : {self.held_items[player_id].item_type}")
                else:
                    self.show_player_message(player_id, "Inventaire plein !")

            else:
                # Transmet les autres blocs au coordinateur
                result = self.race_coordinator.handle_block(
                    player_id=player_id,
                    block_type=block_type,
                    block=block
                )

                # Memorise la position si le checkpoint est valide
                self.update_checkpoint_position(
                    player_id,
                    block_type,
                    result
                )

                if result == "checkpoint_validated":
                    self.show_player_message(
                        player_id, f"Checkpoint {block.checkpoint_id} valide !"
                    )
                    print(f"Checkpoint valide pour le joueur {player_id} !")

                elif result == "lap_completed":
                    laps = self.race_coordinator.get_laps(player_id)
                    self.show_player_message(
                        player_id, f"Tour {laps}/{self.race_coordinator.total_laps} termine !"
                    )
                    print(f"Tour termine pour le joueur {player_id} !")

                elif result == "winner":
                    self.show_player_message(player_id, "VICTOIRE !")
                    print(f"Le joueur {player_id} a gagne !")

        # Fait disparaitre les messages apres quelques secondes.
        for player_id in [1, 2]:
            if self.player_message_timers[player_id] > 0:
                self.player_message_timers[player_id] -= 1
            else:
                self.player_messages[player_id] = ""
