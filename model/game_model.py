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
        self.car: Optional[Car] = None

        # Charge automatiquement tous les circuits JSON
        self.tracks = load_all_circuits()

        # Index du circuit selectionne dans la liste
        self.selected_track = 0

        # Derniere case occupee par la voiture
        self.previous_tile = None

        # Position du dernier checkpoint valide
        self.last_checkpoint_position = None

        # Dernier bloc detecte
        self.last_block_event = None

        # Gestion de la progression de la course
        self.race_coordinator = None

        # Objet actuellement possede par le joueur 1
        self.held_item = None

        # Objets poses sur la piste (bananes et bombes)
        self.placed_items = []

        # Voiture du joueur 2 (pour les fonctionnalites ROB)
        self.opponent_car = None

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

        # Recupere les informations du circuit selectionne
        track_data = self.tracks[self.selected_track]

        # Recupere l'objet Circuit construit depuis le JSON
        self.circuit = track_data["circuit"]

        # Initialise le coordinateur de course
        self.race_coordinator = RaceCoordinator(
            checkpoints=self.circuit.checkpoints,
            total_laps=track_data["laps"],
            player_ids=[1]
        )

        # Replace la voiture au point de depart
        self.spawn_car()

        # Reinitialise la detection des blocs
        self.previous_tile = None
        self.last_block_event = None

        # Reinitialise les objets
        self.held_item = None
        self.placed_items = []

    def spawn_car(self) -> None:
        """
        Cree la voiture sur le bloc de depart du joueur 1.
        """

        if self.circuit is None:
            return

        starting_blocks = self.circuit.starting_blocks

        start_block = next(
            (
                block for block in starting_blocks
                if block.player_id == 1
            ),
            None
        )

        if start_block is not None:
            self.car = Car(start_block.col, start_block.row)

        else:
            self.car = Car(7, 1)

        # Position initiale utilisee avant le premier checkpoint
        self.last_checkpoint_position = (self.car.x, self.car.y)

    def respawn_car(self) -> None:
        """
        Replace la voiture a son dernier checkpoint valide
        et annule sa vitesse.
        """

        if self.car is None or self.last_checkpoint_position is None:
            return

        self.car.x, self.car.y = self.last_checkpoint_position

        # La voiture revient a l'arret
        self.car.speed = 0.0

    def detect_block_passage(self):
        """
        Detecte si la voiture entre sur un checkpoint,
        un boost, un bloc d'objet ou la ligne d'arrivee.

        Retourne un tuple (type_bloc, bloc) si un bloc est detecte.
        Retourne None sinon.
        """

        if self.circuit is None or self.car is None:
            return None

        # Convertit la position en pixels en coordonnees de grille
        col = int(self.car.x // TILE_SIZE)
        row = int(self.car.y // TILE_SIZE)

        current_tile = (col, row)

        # Evite de detecter plusieurs fois le meme bloc
        # tant que la voiture reste sur la meme case
        if current_tile == self.previous_tile:
            return None

        self.previous_tile = current_tile

        # Recherche un checkpoint sur cette case
        for checkpoint in self.circuit.checkpoints:

            if checkpoint.col == col and checkpoint.row == row:
                return ("checkpoint", checkpoint)

        # Recherche un boost sur cette case
        for boost in self.circuit.boosts:

            if boost.col == col and boost.row == row:
                return ("boost", boost)

        # Recherche un bloc d'objet sur cette case
        for item_block in self.circuit.item_blocks:

            if item_block.col == col and item_block.row == row:
                return ("item_block", item_block)

        # Recherche la ligne d'arrivee sur cette case
        finish_line = self.circuit.finish_line

        if finish_line is not None:
            if finish_line.col == col and finish_line.row == row:
                return ("finish_line", finish_line)

        return None

    def check_void(self) -> None:
        """
        Verifie si la voiture se trouve dans le vide.
        Si c'est le cas, elle revient a son dernier checkpoint.
        """

        if self.circuit is None or self.car is None:
            return

        terrain = self.circuit.get_terrain_at_pixel(
            self.car.x,
            self.car.y
        )

        if terrain is self.circuit.void_terrain:
            self.respawn_car()

    def update_checkpoint_position(self, block_type, result):
        """
        Memorise la position du dernier checkpoint valide.
        """

        if block_type != "checkpoint":
            return

        if result != "checkpoint_validated":
            return

        if self.car is None:
            return

        self.last_checkpoint_position = (self.car.x, self.car.y)


    def use_item(self):
        """
        Utilise l'objet actuellement possede par le joueur.
        """

        if self.held_item is None:
            return

        if self.held_item.activate(self):
            self.held_item = None

    def get_cars(self):
        """
        Retourne toutes les voitures presentes dans la course.
        """

        cars = []

        if self.car is not None:
            cars.append(self.car)

        if self.opponent_car is not None:
            cars.append(self.opponent_car)

        return cars

    def update_placed_items(self):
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

        if self.circuit is None or self.car is None:
            return

        # Met a jour les effets temporaires de la voiture
        self.car.update_effects()

        # Met a jour les objets poses sur la piste
        self.update_placed_items()

        # Met a jour la position de la voiture
        self.car.update_position()

        # Verifie si la voiture est dans le vide
        self.check_void()

        # Detecte le passage sur les blocs
        self.last_block_event = self.detect_block_passage()

        # Traite l'evenement detecte
        if self.last_block_event is not None:

            block_type, block = self.last_block_event

            # Active le boost directement
            if block_type == "boost":

                block.activate(self.car)

                print("Boost active !")

            # Bloc d'objet
            elif block_type == "item_block":

                if self.held_item is None:

                    self.held_item = block.get_random_item()

                    print(
                        "Objet obtenu :",
                        self.held_item.item_type
                    )

            else:

                # Transmet les autres blocs au coordinateur
                result = self.race_coordinator.handle_block(
                    player_id=1,
                    block_type=block_type,
                    block=block
                )

                # Memorise la position si le checkpoint est valide
                self.update_checkpoint_position(block_type, result)

                if result == "checkpoint_validated":
                    print("Checkpoint valide !")

                elif result == "lap_completed":
                    print("Tour termine !")

                elif result == "winner":
                    print("Le joueur 1 a gagne !")
