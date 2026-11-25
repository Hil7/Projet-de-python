import pygame

from constants import GameState, TILE_SIZE

from model.car import Car
from model.circuit import Circuit
from model.circuit_loader import load_all_circuits
from model.race_coord import RaceCoordinator
from model.collision_manager import CollisionManager

from typing import Optional
from math import hypot
from model.void import Void
from model.road import Road

class GameModel:
    """
    Represente les donnees principales du jeu.
    """

    def __init__(self):
        self.state: str = GameState.MENU

        self.circuit: Optional[Circuit] = None

        # Charge automatiquement les circuits JSON
        self.tracks = load_all_circuits()

        self.selected_track = 0

        # Les deux voitures
        self.cars: list[Car] = []

        self.car: Optional[Car] = None
        self.opponent_car: Optional[Car] = None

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
        self.collision_manager = CollisionManager()
        self.collision_debug = False

        # Inventaire des joueurs
        self.held_items = {
            1: None,
            2: None
        }

        self.held_item = None

        # Objets poses sur la piste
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

        self.race_coordinator = RaceCoordinator(
            checkpoints=self.circuit.checkpoints,
            total_laps=track_data["laps"],
            player_ids=[1, 2]
        )

        # Initialisation des positions de checkpoints AVANT
        # la creation des voitures.
        self.last_checkpoint_positions = {
            1: None,
            2: None
        }

        self.last_checkpoint_position = None

        # Creation des voitures et enregistrement de leurs
        # positions initiales comme positions de reapparition.
        self.spawn_car()

        self.previous_tiles = {
            1: None,
            2: None
        }

        self.previous_tile = None
        self.last_block_event = None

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


    def spawn_car(self) -> None:
        """
        Cree les deux voitures sur leurs blocs de depart.
        """

        if self.circuit is None:
            return

        starting_blocks = self.circuit.starting_blocks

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
                start_positions[player_id] = (
                    player_id,
                    1
                )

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

    def respawn_car(self, player_id: int) -> None:
        """Replace la voiture a un endroit praticable, sans relancer la course."""

        if self.circuit is None or player_id < 1 or player_id > len(self.cars):
            return

        car = self.cars[player_id - 1]
        old_x, old_y, old_angle = car.x, car.y, car.angle
        checkpoint = self.last_checkpoint_positions.get(player_id)

        # Priorite au dernier checkpoint, mais uniquement s'il est libre.
        if checkpoint is not None:
            car.x, car.y = checkpoint
            for angle in (old_angle, 0, 90, 180, 270):
                car.angle = angle
                if not self.collision_manager.collides(car, self.circuit):
                    self._reset_car_after_recovery(car)
                    return

        # Si le checkpoint est bloque, recherche la case de route libre
        # la plus proche de la position actuelle.
        road_tiles = []
        for row_idx, row in enumerate(self.circuit.grid):
            for col_idx, tile in enumerate(row):
                if isinstance(tile.get_terrain(), Road):
                    x = col_idx * TILE_SIZE + TILE_SIZE // 2
                    y = row_idx * TILE_SIZE + TILE_SIZE // 2
                    road_tiles.append((hypot(x - old_x, y - old_y), x, y))

        for _, x, y in sorted(road_tiles):
            car.x, car.y = x, y
            for angle in (0, 90, 180, 270):
                car.angle = angle
                if not self.collision_manager.collides(car, self.circuit):
                    self.last_checkpoint_positions[player_id] = (x, y)
                    if player_id == 1:
                        self.last_checkpoint_position = (x, y)
                    self._reset_car_after_recovery(car)
                    return

        # Aucun emplacement libre trouve : restaure l'etat precedent.
        car.x, car.y, car.angle = old_x, old_y, old_angle
        car.speed = 0.0

    @staticmethod
    def _reset_car_after_recovery(car) -> None:
        car.speed = 0.0
        car.stopped_timer = 0
        car.angle = car.angle % 360

    def show_player_message(
        self,
        player_id: int,
        message: str,
        duration: int = 180
    ):
        self.player_messages[player_id] = message
        self.player_message_timers[player_id] = duration

    def detect_block_passage(self, player_id: int):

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
        """
        Verifie si la voiture touche une case vide.

        Si elle touche une case V, elle retourne a sa
        derniere position de checkpoint validee.
        """

        if self.circuit is None:
            return

        if player_id < 1 or player_id > len(self.cars):
            return

        car = self.cars[player_id - 1]

        # Utilise le masque du sprite tourne pour eviter les faux contacts
        # causes par son simple rectangle englobant.
        car_sprite, car_rect = car.get_rotated_sprite()
        car_mask = pygame.mask.from_surface(car_sprite)

        # Parcourt toutes les cases du circuit.
        for row_idx, row in enumerate(self.circuit.grid):

            for col_idx, tile in enumerate(row):

                # Verifie si cette case est un vide.
                if isinstance(tile.get_terrain(), Void):

                    # Cree la hitbox de la case vide.
                    void_rect = pygame.Rect(
                        col_idx * TILE_SIZE,
                        row_idx * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )

                    if not car_rect.colliderect(void_rect):
                        continue

                    void_mask = pygame.mask.Mask(
                        (TILE_SIZE, TILE_SIZE), fill=True
                    )
                    offset = (
                        void_rect.left - car_rect.left,
                        void_rect.top - car_rect.top
                    )

                    # Replace la voiture uniquement si sa silhouette touche V.
                    if car_mask.overlap(void_mask, offset):
                        self.respawn_car(player_id)
                        return


    def update_checkpoint_position(
        self,
        player_id: int,
        block_type,
        result
    ) -> None:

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

        cars = self.get_cars()

        for placed_item in self.placed_items[:]:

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

            elif placed_item.item_type == "bombe":

                if placed_item.timer > 0:
                    placed_item.timer -= 1

                if placed_item.timer <= 0:

                    for car in cars:
                        distance = hypot(
                            car.x - placed_item.x,
                            car.y - placed_item.y
                        )

                        if distance <= placed_item.radius:
                            car.apply_stop(90)

                    self.placed_items.remove(placed_item)
                    print("Explosion !")

    def update(self) -> None:
        """
        Met a jour les donnees du jeu pendant la course.
        """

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

            # Le deplacement est valide uniquement si aucune hitbox d'obstacle
            # ne chevauche celle de la voiture.
            self.collision_manager.move_car(car, self.circuit)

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
