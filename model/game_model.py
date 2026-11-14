
from constants import GameState, GRID_ROWS, GRID_COLS,TILE_SIZE
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile
from model.race_coordinator import RaceCoordinator



class GameModel:

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.car: Car | None = None
        self.car2: Car | None = None

        self.selected_track = 0
        self.checkpoints = [8 + 3 * GRID_COLS,12 + 5 * GRID_COLS,8 + 8 * GRID_COLS,3 + 5 * GRID_COLS]
        self.joueurs = ["Joueur 1", "Joueur 2"]
        self.race_coordinator = RaceCoordinator(self.joueurs, self.checkpoints)
        self.etait_sur_arrivee = {"Joueur 1": False, "Joueur 2": False}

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
            self.verifier_checkpoint(self.car, self.joueurs[0])
            self.verifier_arrivee(self.car, self.joueurs[0])

        if self.car2 is not None:
            self.car2.update_position()
            self.verifier_checkpoint(self.car2, self.joueurs[1])
            self.verifier_arrivee(self.car2, self.joueurs[1])
 
    def verifier_checkpoint(self, car, joueur) -> None:
        col = int(car.x // TILE_SIZE)
        row = int(car.y // TILE_SIZE)
        checkpoint = col + row * GRID_COLS

        if self.race_coordinator.valider_checkpoint(joueur, checkpoint):
            print(joueur, "a validé le checkpoint", checkpoint)

    def verifier_arrivee(self, car, joueur):
        col = int(car.x // TILE_SIZE)
        row = int(car.y // TILE_SIZE)

        sur_arrivee = col == 5 and row == 3

        if sur_arrivee and not self.etait_sur_arrivee[joueur]:
            if self.race_coordinator.franchir_arrivee(joueur):
                print(joueur, "a terminé le tour", self.race_coordinator.tours[joueur])

        self.etait_sur_arrivee[joueur] = sur_arrivee


