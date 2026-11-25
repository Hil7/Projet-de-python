
import pygame
import sys

from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    GameState
)

from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler


class GameController:
    """
    Gere le deroulement du jeu.

    Coordonne les entrees des joueurs, la mise a jour
    du modele et l'affichage de la vue.
    """

    def __init__(self):

        self.screen = pygame.display.set_mode(
            (WINDOW_WIDTH, WINDOW_HEIGHT)
        )

        self.clock = pygame.time.Clock()

        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()

        self.running = True

    def run(self) -> None:
        """
        Lance la boucle principale du jeu.
        """

        while self.running:

            self.handle_events()
            self.update()
            self.render()

            self.clock.tick(FPS)

    def handle_events(self) -> None:
        """
        Recupere et traite les evenements Pygame.
        """

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:
        """
        Traite les touches selon l'etat actuel du jeu.
        """

        state = self.model.state

        if state == GameState.MENU:
            self.handle_menu_key(key)

        elif state == GameState.TRACK_SELECTION:
            self.handle_track_selection_key(key)

        elif state == GameState.CAR_SELECTION:
            self.handle_car_selection_key(key)

        elif state == GameState.RACING:
            self.handle_racing_key(key)

        elif state == GameState.FINISHED:
            if key == pygame.K_ESCAPE:
                self.model.state = GameState.MENU

    def handle_menu_key(self, key: int) -> None:

        if key == pygame.K_RETURN:
            self.model.state = GameState.TRACK_SELECTION

        elif key == pygame.K_ESCAPE:
            self.quit()

    def handle_track_selection_key(self, key: int) -> None:

        if key == pygame.K_LEFT:
            self.model.change_track(-1)

        elif key == pygame.K_RIGHT:
            self.model.change_track(1)

        elif key == pygame.K_RETURN:
            self.model.state = GameState.CAR_SELECTION

        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def handle_car_selection_key(self, key: int) -> None:
        """
        Gere le choix des voitures (joueur 1 : fleches, joueur 2 : Q / D).
        """
        #cette fonction est appelé quand handle_keydown est appelé et que le state du jeu est CAR_SELECTION
        if key == pygame.K_LEFT:
            self.model.change_car(1, -1)

        elif key == pygame.K_RIGHT:
            self.model.change_car(1, 1)

        elif key == pygame.K_q:
            self.model.change_car(2, -1)

        elif key == pygame.K_d:
            self.model.change_car(2, 1)

        elif key == pygame.K_RETURN: # valider les choix et charger les circuits
            self.model.load_circuit()
            self.model.state = GameState.RACING

        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.TRACK_SELECTION

    def handle_racing_key(self, key: int) -> None:
        """
        Gere les commandes ponctuelles pendant la course.
        """

        if key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

        elif key == pygame.K_e:
            self.model.use_item(1)

        elif key == pygame.K_f:
            self.model.use_item(2)

    def update(self) -> None:
        """
        Met a jour les voitures et le jeu pendant la course.
        """

        if self.model.state != GameState.RACING:
            return

        coordinator = self.model.race_coordinator

        if coordinator is not None and coordinator.winner is not None:
            self.model.state = GameState.FINISHED
            return

        # Recuperation des commandes des deux joueurs
        p1_input, p2_input = self.input_handler.get_inputs()

        # Application des commandes
        if len(self.model.cars) == 2:

            self.apply_input(self.model.cars[0], p1_input)
            self.apply_input(self.model.cars[1], p2_input)

        # Mise a jour generale du modele
        self.model.update()

        # Verification de la victoire apres la mise a jour
        if (
            self.model.race_coordinator is not None
            and self.model.race_coordinator.winner is not None
        ):
            self.model.state = GameState.FINISHED

    def apply_input(self, car, player_input) -> None:
        """
        Applique les commandes du joueur a sa voiture.
        """

        if player_input.get("freinage", False):
            car.freinage()

        elif player_input.get("accelerate", False):
            car.accelerate()

        elif player_input.get("reculer", False):
            car.reculer()

        # Le frein a main doit etre pris en compte avant le braquage
        if player_input.get("drift", False):
            car.drift()

        if player_input.get("turn_left", False):
            car.turn_left()

        if player_input.get("turn_right", False):
            car.turn_right()

    def render(self) -> None:
        """
        Demande a la vue de dessiner l'etat actuel du jeu.
        """

        self.view.draw(self.model)

    def quit(self) -> None:

        self.running = False
        pygame.quit()
        sys.exit()
