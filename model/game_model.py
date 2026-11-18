
from constants import GameState, GRID_ROWS, GRID_COLS,TILE_SIZE
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile
from model.race_coordinator import RaceCoordinator
from model.blocks.checkpoint import Checkpoint
from model.blocks.FinishLine import FinishLine
from model.blocks.mushroom import Mushroom
from model.blocks.banana import Banana
from model.blocks.bomb import Bomb
from model.blocks.star import Star
from model.blocks.blue_shell import BlueShell


class GameModel:

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.car: Car | None = None
        self.car2: Car | None = None

        self.selected_track = 0
        self.checkpoints = [Checkpoint(8, 3, 1), Checkpoint(12, 5, 2), Checkpoint(8, 8, 3)]
        self.finish_line = FinishLine(3, 5)
        self.race_coordinator = RaceCoordinator(self.checkpoints, 3, player_ids=(1, 2))
        self.etait_sur_arrivee = {1: False, 2: False}
        self.items = [Mushroom(5, 5),Banana(8, 6),Bomb(10, 5),Star(5, 8),BlueShell(11, 8)]

    def change_track(self, direction: int) -> None:
        self.selected_track = (self.selected_track + direction) % 2

    
    def load_circuit(self) -> None:

        grid = []

        for row in range(GRID_ROWS):
            grid_row = []

            for col in range(GRID_COLS):

                tile_type = "grass"

                # Partie horizontale supérieure
                haut = row in (2, 3) and 2 <= col <= 13

                # Partie horizontale inférieure
                bas = row in (8, 9) and 2 <= col <= 13

                # Partie verticale gauche
                gauche = col in (2, 3) and 2 <= row <= 9

                # Partie verticale droite
                droite = col in (12, 13) and 2 <= row <= 9

                # Vérification si la case appartient à la route
                if haut or bas or gauche or droite:

                    # Bord extérieur du circuit
                    if row in (2, 9) or col in (2, 13):
                        tile_type = "edge"
                    else:
                        tile_type = "road"

                tile = RoadTile(
                    col=col,
                    row=row,
                    tile_type=tile_type
                )

                grid_row.append(tile)

            grid.append(grid_row)

        self.circuit = Circuit(grid=grid)
        self.spawn_car()
        self.race_coordinator = RaceCoordinator(self.checkpoints, 3, player_ids=(1, 2))
        self.etait_sur_arrivee = {1: False, 2: False}
        self.items = [Mushroom(5, 5), Banana(8, 6), Bomb(10, 5), Star(5, 8), BlueShell(11, 8)]


        
    def spawn_car(self) -> None:

        self.car = Car(6, 3)
        self.car2 = Car(7, 3)

        # Les voitures commencent en direction de la droite
        self.car.angle = -90
        self.car2.angle = -90


    
    
    def update(self) -> None:
        if self.state != GameState.RACING:
            return

        if self.circuit is None:
            return

        if self.car is not None:
            self.car.update_position()
            self.verifier_items(self.car, 1)
            self.verifier_checkpoint(self.car, 1)
            self.verifier_arrivee(self.car, 1)

        if self.car2 is not None:
            self.car2.update_position()
            self.verifier_items(self.car2, 2)
            self.verifier_checkpoint(self.car2, 2)
            self.verifier_arrivee(self.car2, 2)

    
    def verifier_checkpoint(self, car, player_id):
        col = int(car.x // TILE_SIZE)
        row = int(car.y // TILE_SIZE)

        for checkpoint in self.checkpoints:
            if col == checkpoint.col and row == checkpoint.row:
                resultat = self.race_coordinator.handle_block(player_id, "checkpoint", checkpoint)
                if resultat == "checkpoint_validated":
                    print("Joueur", player_id, "a validé le checkpoint", checkpoint.checkpoint_id)

    def verifier_arrivee(self, car, player_id):
        col = int(car.x // TILE_SIZE)
        row = int(car.y // TILE_SIZE)

        sur_arrivee = col == self.finish_line.col and row == self.finish_line.row

        if sur_arrivee and not self.etait_sur_arrivee[player_id]:
            resultat = self.race_coordinator.handle_block(player_id, "finish_line", self.finish_line)

            if resultat == "lap_completed":
                print("Joueur", player_id, "a terminé le tour", self.race_coordinator.get_laps(player_id))

            elif resultat == "winner":
                print("Le joueur", player_id, "a gagné la course !")

        self.etait_sur_arrivee[player_id] = sur_arrivee

    def verifier_items(self, car, player_id):
        col = int(car.x // TILE_SIZE)
        row = int(car.y // TILE_SIZE)

        for item in self.items:
            if item is not None and col == item.col and row == item.row:

                if isinstance(item, BlueShell):
                    laps1 = self.race_coordinator.get_laps(1)
                    laps2 = self.race_coordinator.get_laps(2)

                    if laps1 > laps2:
                        item.activate(self.car)
                    elif laps2 > laps1:
                        item.activate(self.car2)
                    else:
                        print("BlueShell : égalité, aucun joueur ciblé.")

                else:
                    item.activate(car)

                self.items.remove(item)
                break


