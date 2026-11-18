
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
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:

        state = self.model.state

        if state == GameState.MENU:
            self.handle_menu_key(key)

        elif state == GameState.TRACK_SELECTION:
            self.handle_track_selection_key(key)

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
            self.model.load_circuit()
            self.model.state = GameState.RACING

        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def handle_racing_key(self, key: int) -> None:

        if key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def update(self) -> None:
        if self.model.race_coordinator.vainqueur is not None:
            self.model.state = GameState.FINISHED
            return

        if self.model.state != GameState.RACING:
            return

        p1_input, p2_input = self.input_handler.get_inputs()

        if self.model.car is not None:
            self.apply_input(self.model.car, p1_input)

        if self.model.car2 is not None:
            self.apply_input(self.model.car2, p2_input)

        self.model.update()

    def apply_input(self, car, player_input) -> None:

        if player_input['freinage']:
            car.freinage()

        elif player_input['accelerate']:
            car.accelerate()

        elif player_input['reculer']:
            car.reculer()

        if player_input['turn_left']:
            car.turn_left()

        if player_input['turn_right']:
            car.turn_right()

    def render(self) -> None:
        self.view.draw(self.model)

    def quit(self) -> None:
        self.running = False
        pygame.quit()
        sys.exit()
