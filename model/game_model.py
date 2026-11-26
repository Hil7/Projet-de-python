
import pygame
import copy
import random

from typing import Optional
from math import hypot

from constants import GameState, TILE_SIZE
from model.car import Car
from model.car_spec import CAR_SPECS
from model.circuit import Circuit
from model.circuit_loader import load_all_circuits
from model.race_coord import RaceCoordinator
from model.collision_manager import CollisionManager
from model.void import Void
from model.road import Road
from model.items import PlacedItem


class GameModel:
    """
    Represente les donnees principales du jeu.
    """

    def __init__(self):
        self.state: str = GameState.MENU

        self.circuit: Optional[Circuit] = None
        self.track_template: Optional[Circuit] = None

        # Gestion des manches
        self.round_number = 1
        self.round_scores = {1: 0, 2: 0}
        # Scores cumules pendant toute la session, meme entre plusieurs circuits.
        self.total_scores = {1: 0, 2: 0}
        self.player_names = {1: "Joueur 1", 2: "Joueur 2"}
        self.names_confirmed = False
        self.active_name_player = 1
        self.round_winner = None
        self.match_winner = None
        self.start_order = [1, 2]

        # Charge les circuits JSON
        self.tracks = load_all_circuits()
        self.selected_track = 0
        self.total_laps = 1

        # Voitures choisies par les joueurs
        self.car_choices = {
            1: 0,
            2: 1
        }

        self.cars: list[Car] = []
        self.car: Optional[Car] = None
        self.opponent_car: Optional[Car] = None

        self.race_start_time = 0
        self.race_duration = 0

        # Detection des cases
        self.previous_tiles = {
            1: None,
            2: None
        }

        self.previous_tile = None

        # Positions des checkpoints
        self.last_checkpoint_positions = {
            1: None,
            2: None
        }

        self.last_checkpoint_position = None
        self.last_block_event = None

        # Coordinateur de course
        self.race_coordinator = None

        # Collisions
        self.collision_manager = CollisionManager()
        self.collision_debug = False

        # Inventaire des joueurs
        self.held_items = {
            1: None,
            2: None
        }

        self.held_item = None
        self.placed_items = []

        # Messages HUD
        self.player_messages = {
            1: "",
            2: ""
        }

        self.player_message_timers = {
            1: 0,
            2: 0
        }

    def change_track(self, direction: int) -> None:
        """Deplacement dans la selection des circuits."""
        if not self.tracks:
            return

        self.selected_track = (
            self.selected_track + direction
        ) % len(self.tracks)

    def move_track(self, column_delta: int, row_delta: int) -> None:
        """Deplace la selection dans une grille de cinq colonnes."""
        if not self.tracks:
            return

        columns = 5
        row = self.selected_track // columns
        column = self.selected_track % columns
        row_count = (len(self.tracks) + columns - 1) // columns

        row = max(0, min(row_count - 1, row + row_delta))
        column = max(0, min(columns - 1, column + column_delta))

        new_index = row * columns + column

        if new_index >= len(self.tracks):
            new_index = len(self.tracks) - 1

        self.selected_track = new_index

    def change_car(self, player_id: int, direction: int) -> None:
        """Change la voiture choisie par un joueur."""
        if player_id not in self.car_choices:
            return

        self.car_choices[player_id] = (
            self.car_choices[player_id] + direction
        ) % len(CAR_SPECS)

    def load_circuit(self) -> None:
        """Prepare un match et charge une copie neuve du circuit."""
        if not self.tracks:
            print("Aucun circuit disponible.")
            return

        track_data = self.tracks[self.selected_track]

        self.track_template = track_data["circuit"]
        self.total_laps = track_data["laps"]

        self.round_number = 1
        self.round_scores = {1: 0, 2: 0}
        self.round_winner = None
        self.match_winner = None
        self.start_order = [1, 2]

        self._initialize_round()

    def _initialize_round(self) -> None:
        """Reinitialise la piste et les voitures pour une manche."""
        if self.track_template is None:
            return

        # Recharge les blocs et objets dans leur etat initial
        self.circuit = copy.deepcopy(self.track_template)

        self.race_coordinator = RaceCoordinator(
            checkpoints=self.circuit.checkpoints,
            total_laps=self.total_laps,
            player_ids=[1, 2]
        )

        self.race_start_time = 0
        self.race_duration = 0

        self.previous_tiles = {
            1: None,
            2: None
        }

        self.previous_tile = None
        self.last_block_event = None

        self.last_checkpoint_positions = {
            1: None,
            2: None
        }

        self.last_checkpoint_position = None

        self.held_items = {
            1: None,
            2: None
        }

        self.held_item = None
        self.placed_items = []

        self.player_messages = {
            1: "",
            2: ""
        }

        self.player_message_timers = {
            1: 0,
            2: 0
        }

        self.round_winner = None

        self.spawn_car(self.start_order)

    def spawn_car(self, start_order=None) -> None:
        """Cree les voitures selon l'ordre des blocs de depart."""
        if self.circuit is None:
            return

        if start_order is None:
            start_order = [1, 2]

        start_positions = {}

        for player_id in [1, 2]:
            block_id = start_order[player_id - 1]

            start_block = next(
                (
                    block for block in self.circuit.starting_blocks
                    if block.player_id == block_id
                ),
                None
            )

            if start_block is not None:
                start_positions[player_id] = (
                    start_block.col,
                    start_block.row
                )
            else:
                start_positions[player_id] = (player_id, 1)

        self.cars = [
            Car(
                start_col=start_positions[1][0],
                start_row=start_positions[1][1],
                spec=CAR_SPECS[self.car_choices[1]]
            ),
            Car(
                start_col=start_positions[2][0],
                start_row=start_positions[2][1],
                spec=CAR_SPECS[self.car_choices[2]]
            )
        ]

        self.car = self.cars[0]
        self.opponent_car = self.cars[1]

        for player_id, car in enumerate(self.cars, start=1):
            self.last_checkpoint_positions[player_id] = (
                car.x,
                car.y
            )

        self.last_checkpoint_position = (
            self.last_checkpoint_positions[1]
        )

    def register_round_winner(self, player_id: int) -> None:
        """Enregistre le vainqueur de la manche une seule fois."""
        if self.round_winner is not None:
            return

        if player_id not in self.round_scores:
            return

        self.round_winner = player_id
        self.round_scores[player_id] += 1
        self.total_scores[player_id] += 1

    def advance_after_round_result(self) -> None:
        """Passe a la manche suivante ou termine le match."""
        if self.round_number == 1:
            self.round_number = 2
            self.start_order = [2, 1]

            self._initialize_round()
            self.state = GameState.RACING
            return

        if self.round_number == 2:
            if self.round_scores[1] == self.round_scores[2]:
                self.round_number = 3
                self.start_order = random.choice(
                    ([1, 2], [2, 1])
                )

                self._initialize_round()
                self.state = GameState.RACING
                return

        if self.round_scores[1] > self.round_scores[2]:
            self.match_winner = 1
        else:
            self.match_winner = 2

        self.state = GameState.FINISHED

    def respawn_car(self, player_id: int) -> None:
        """Replace la voiture sur une position praticable."""
        if self.circuit is None:
            return

        if player_id < 1 or player_id > len(self.cars):
            return

        car = self.cars[player_id - 1]

        old_x = car.x
        old_y = car.y
        old_angle = car.angle

        checkpoint = self.last_checkpoint_positions.get(player_id)

        if checkpoint is not None:
            car.x, car.y = checkpoint

            for angle in (old_angle, 0, 90, 180, 270):
                car.angle = angle

                if not self.collision_manager.collides(
                    car, self.circuit
                ):
                    self._reset_car_after_recovery(car)
                    return

        # Recherche une route libre proche de la voiture
        road_tiles = []

        for row_idx, row in enumerate(self.circuit.grid):
            for col_idx, tile in enumerate(row):
                if isinstance(tile.get_terrain(), Road):
                    x = col_idx * TILE_SIZE + TILE_SIZE // 2
                    y = row_idx * TILE_SIZE + TILE_SIZE // 2

                    road_tiles.append(
                        (hypot(x - old_x, y - old_y), x, y)
                    )

        for _, x, y in sorted(road_tiles):
            car.x = x
            car.y = y

            for angle in (0, 90, 180, 270):
                car.angle = angle

                if not self.collision_manager.collides(
                    car, self.circuit
                ):
                    self.last_checkpoint_positions[player_id] = (
                        x,
                        y
                    )

                    if player_id == 1:
                        self.last_checkpoint_position = (x, y)

                    self._reset_car_after_recovery(car)
                    return

        # Aucun emplacement libre
        car.x = old_x
        car.y = old_y
        car.angle = old_angle
        car.speed = 0.0
        car.velocity_angle = car.angle

    @staticmethod
    def _reset_car_after_recovery(car) -> None:
        car.speed = 0.0
        car.stopped_timer = 0
        car.angle = car.angle % 360
        car.velocity_angle = car.angle
        car.lateral_speed = 0.0

    def show_player_message(
        self,
        player_id: int,
        message: str,
        duration: int = 180
    ):
        self.player_messages[player_id] = message
        self.player_message_timers[player_id] = duration

    def detect_block_passage(self, player_id: int):
        """Detecte les blocs traverses par une voiture."""
        if self.circuit is None:
            return None

        if player_id < 1 or player_id > len(self.cars):
            return None

        car = self.cars[player_id - 1]

        col = int(car.x // TILE_SIZE)
        row = int(car.y // TILE_SIZE)

        current_tile = (col, row)

        if current_tile == self.previous_tiles[player_id]:
            return None

        self.previous_tiles[player_id] = current_tile

        if player_id == 1:
            self.previous_tile = current_tile

        for checkpoint in self.circuit.checkpoints:
            if checkpoint.col == col and checkpoint.row == row:
                return ("checkpoint", checkpoint)

        for boost in self.circuit.boosts:
            if boost.col == col and boost.row == row:
                return ("boost", boost)

        for item_block in self.circuit.item_blocks:
            if item_block.col == col and item_block.row == row:
                return ("item_block", item_block)

        finish_line = self.circuit.finish_line

        if finish_line is not None:
            if finish_line.col == col and finish_line.row == row:
                return ("finish_line", finish_line)

        return None

    def check_void(self, player_id: int) -> None:
        """Verifie si la silhouette de la voiture touche une case vide."""
        if self.circuit is None:
            return

        if player_id < 1 or player_id > len(self.cars):
            return

        car = self.cars[player_id - 1]

        car_sprite, car_rect = car.get_rotated_sprite()
        car_mask = pygame.mask.from_surface(car_sprite)

        for row_idx, row in enumerate(self.circuit.grid):
            for col_idx, tile in enumerate(row):
                if not isinstance(tile.get_terrain(), Void):
                    continue

                void_rect = pygame.Rect(
                    col_idx * TILE_SIZE,
                    row_idx * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE
                )

                if not car_rect.colliderect(void_rect):
                    continue

                void_mask = pygame.mask.Mask(
                    (TILE_SIZE, TILE_SIZE),
                    fill=True
                )

                offset = (
                    void_rect.left - car_rect.left,
                    void_rect.top - car_rect.top
                )

                if car_mask.overlap(void_mask, offset):
                    self.respawn_car(player_id)
                    return

    def update_checkpoint_position(
        self,
        player_id: int,
        block_type,
        result
    ) -> None:
        """Met a jour la position du dernier checkpoint valide."""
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

        if player_id == 1:
            self.last_checkpoint_position = (
                car.x,
                car.y
            )

    def use_item(self, player_id: int = 1) -> bool:
        """Utilise l'objet tenu par un joueur."""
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
        return self.cars

    def update_placed_items(self) -> None:
        """Met a jour les objets poses et leurs collisions."""
        cars = self.get_cars()

        for placed_item in self.placed_items[:]:

            if placed_item.safe_timer > 0:
                placed_item.safe_timer -= 1

            if placed_item.item_type == "explosion":
                placed_item.timer -= 1

                if placed_item.timer <= 0:
                    self.placed_items.remove(placed_item)

            elif placed_item.item_type == "carapace_bleue":
                target_id = placed_item.target_player_id

                if target_id is None or target_id < 1 or target_id > len(cars):
                    self.placed_items.remove(placed_item)
                    continue

                target_car = cars[target_id - 1]

                dx = target_car.x - placed_item.x
                dy = target_car.y - placed_item.y
                distance = hypot(dx, dy)

                if distance <= 25:
                    if target_car.apply_stop(90):
                        self.show_player_message(
                            target_id,
                            "Carapace bleue ! Immobilise !"
                        )
                    else:
                        self.show_player_message(
                            target_id,
                            "Carapace evitee grace a l'etoile !"
                        )

                    self.placed_items.remove(placed_item)

                elif distance > 0:
                    shell_speed = 5.0
                    placed_item.x += (dx / distance) * shell_speed
                    placed_item.y += (dy / distance) * shell_speed

            elif placed_item.item_type == "banane":
                for player_id, car in enumerate(cars, start=1):
                    if (
                        placed_item.safe_timer > 0
                        and player_id == placed_item.owner_id
                    ):
                        continue

                    distance = hypot(
                        car.x - placed_item.x,
                        car.y - placed_item.y
                    )

                    if distance < 27:
                        if car.apply_slow(120):
                            self.show_player_message(
                                player_id,
                                "Touche par une banane !"
                            )
                        else:
                            self.show_player_message(
                                player_id,
                                "Banane evitee (etoile) !"
                            )

                        self.placed_items.remove(placed_item)
                        break

            elif placed_item.item_type == "bombe":
                if placed_item.timer > 0:
                    placed_item.timer -= 1

                if placed_item.timer <= 0:
                    for player_id, car in enumerate(cars, start=1):
                        distance = hypot(
                            car.x - placed_item.x,
                            car.y - placed_item.y
                        )

                        if distance <= placed_item.radius:
                            if car.apply_stop(90):
                                self.show_player_message(
                                    player_id,
                                    "BOUM ! Voiture immobilisee !"
                                )
                            else:
                                self.show_player_message(
                                    player_id,
                                    "Explosion evitee (etoile) !"
                                )

                    self.placed_items.remove(placed_item)

                    self.placed_items.append(
                        PlacedItem(
                            item_type="explosion",
                            x=placed_item.x,
                            y=placed_item.y,
                            timer=18,
                            radius=placed_item.radius
                        )
                    )

                    print("Explosion !")

    def update(self) -> None:
        """Met a jour les donnees du jeu pendant la course."""
        if self.state != GameState.RACING:
            return

        if self.circuit is None or len(self.cars) != 2:
            return

        if (
            self.race_coordinator is not None
            and self.race_coordinator.winner is not None
        ):
            return

        for car in self.cars:
            car.update_effects()

        self.update_placed_items()

        for player_id, car in enumerate(self.cars, start=1):
            if self.race_coordinator.winner is not None:
                break

            old_x = car.x
            old_y = car.y

            # Deplacement avec detection des obstacles
            self.collision_manager.move_car(
                car,
                self.circuit
            )

            # Collision entre les deux voitures
            other_car = (
                self.cars[1]
                if player_id == 1
                else self.cars[0]
            )

            car_rect = car.get_rotated_sprite()[1].inflate(-10, -10)
            other_rect = other_car.get_rotated_sprite()[1].inflate(-10, -10)

            if car_rect.colliderect(other_rect):
                car.x = old_x
                car.y = old_y
                car.speed = 0.0
                other_car.speed = 0.0
                car.lateral_speed = 0.0
                other_car.lateral_speed = 0.0
                car.velocity_angle = car.angle
                other_car.velocity_angle = other_car.angle
            self.check_void(player_id)

            block_event = self.detect_block_passage(player_id)

            if block_event is None:
                continue

            block_type, block = block_event

            if block_type == "boost":
                block.activate(car)

                if block in self.circuit.boosts:
                    self.circuit.boosts.remove(block)

                self.show_player_message(
                    player_id,
                    "Boost recupere !"
                )

            elif block_type == "item_block":
                if block in self.circuit.item_blocks:
                    self.circuit.item_blocks.remove(block)

                if self.held_items[player_id] is None:
                    self.held_items[player_id] = block.get_random_item()

                    if player_id == 1:
                        self.held_item = self.held_items[player_id]

                    item_name = (
                        self.held_items[player_id]
                        .item_type.replace("_", " ").capitalize()
                    )

                    self.show_player_message(
                        player_id,
                        f"{item_name} recupere !"
                    )

                else:
                    self.show_player_message(
                        player_id,
                        "Inventaire plein !"
                    )

            else:
                result = self.race_coordinator.handle_block(
                    player_id=player_id,
                    block_type=block_type,
                    block=block
                )

                self.update_checkpoint_position(
                    player_id,
                    block_type,
                    result
                )

                if result == "checkpoint_validated":
                    self.show_player_message(
                        player_id,
                        f"Checkpoint {block.checkpoint_id} valide !"
                    )

                elif result == "lap_completed":
                    laps = self.race_coordinator.get_laps(player_id)

                    self.show_player_message(
                        player_id,
                        f"Tour {laps}/{self.race_coordinator.total_laps} termine !"
                    )

                elif result == "winner":
                    self.show_player_message(
                        player_id,
                        "VICTOIRE !"
                    )

        for player_id in [1, 2]:
            if self.player_message_timers[player_id] > 0:
                self.player_message_timers[player_id] -= 1
            else:
                self.player_messages[player_id] = ""
