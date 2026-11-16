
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

        elif state == GameState.RACING:
            self.handle_racing_key(key)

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
            self.model.load_circuit()
            self.model.state = GameState.RACING

        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    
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

        # La course est figee lorsqu'un joueur a gagne.
        if (self.model.race_coordinator is not None
                and self.model.race_coordinator.winner is not None):
            return

        # Gestion des commandes de chaque joueur
        for i, car in enumerate(self.model.cars):

            player_number = i + 1

            player_input = self.input_handler.get_inputs(
                player_number
            )

            self.apply_input(car, player_input)

        # Mise a jour generale du modele
        self.model.update()

    def apply_input(self, car, player_input) -> None:
        """
        Applique les commandes du joueur a sa voiture.
        """

        # Commandes de deplacement
        if player_input.get("freinage", False):
            car.freinage()

        elif player_input.get("accelerate", False):
            car.accelerate()

        elif player_input.get("reculer", False):
            car.reculer()

        # Commandes de direction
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
