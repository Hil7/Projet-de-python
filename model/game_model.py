from constants import GameState, GRID_ROWS, GRID_COLS
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile
from typing import Optional

class GameModel:
    """
    Represente les donnees principales du jeu.

    Gere l'etat du jeu, le circuit et la voiture.
    """

    def __init__(self):
        self.state: str = GameState.MENU    # etat actuel du jeu
        self.circuit: Optional[Circuit] = None # Circuit actuellement chargé
        self.car: Optional[Car] = None         # Voiture actuellement chargée

        # 0 = Circuit 1, 1 = Circuit 2
        self.selected_track = 0             # mémorise le circuit sélectionné

    def change_track(self, direction: int) -> None:
        """
        Change le circuit selectionne.
        direction vaut -1 pour le precedent et 1 pour le suivant.
        """
        self.selected_track = (
            self.selected_track + direction
        ) % 2

    def load_circuit(self) -> None:
        """
        Construit le circuit correspondant au choix du joueur.
        """

        grid = []   # grille contenant des objets RoadTile

        for row in range(GRID_ROWS):
            grid_row = []   

            # Circuit 1 : route large et droite
            if self.selected_track == 0:
                first_col = 5
                last_col = 10

            # Circuit 2 : route plus etroite
            # largeur varie legerement selon les lignes.
            else:
                if row < 4:
                    first_col = 6
                    last_col = 9
                elif row < 8:
                    first_col = 6
                    last_col = 8
                else:
                    first_col = 5
                    last_col = 8

            for col in range(GRID_COLS):
                tile_type = "grass"     # # Par defaut, la case est de l'herbe

                # Cases situees sur la route
                if first_col <= col <= last_col:

                    # Bords de la route.
                    if col == first_col or col == last_col:
                        tile_type = "edge"

                    # Ligne centrale discontinue
                    elif col == 7 and row % 2 == 0:
                        tile_type = "road_line"

                    # Partie normale de la route.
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

        # On replace la voiture au point de depart.
        self.spawn_car()


    def spawn_car(self) -> None:    # cree la voiture
        self.car = Car(7, 1)    # coordonnées initiales de la voiture sur le circuit

    def update(self) -> None:   # actualise le modele
        """
        Met a jour les donnees du jeu pendant la course.

        Verifie que le jeu est en course et que le circuit
        existe avant de mettre a jour la position de la voiture.
        """
        if self.state != GameState.RACING:
            return

        if self.circuit is None or self.car is None:
            return

        self.car.update_position()
