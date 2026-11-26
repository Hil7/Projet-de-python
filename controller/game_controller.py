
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

        self.model.countdown_start = 0

        self.running = True

        self.round_result_started = 0
        self.round_result_duration = 3000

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
                # Affiche le bilan de session avant de fermer le jeu.
                if self.model.state != GameState.EXIT_SCORE:
                    self.model.state = GameState.EXIT_SCORE
                else:
                    self.quit()

            elif event.type == pygame.TEXTINPUT and self.model.state == GameState.NAME_ENTRY:
                self._add_name_text(event.text)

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

        elif state == GameState.NAME_ENTRY:
            self.handle_name_entry_key(key)

        elif state == GameState.CAR_SELECTION:
            self.handle_car_selection_key(key)

        elif state == GameState.RACING:
            self.handle_racing_key(key)

        elif state == GameState.EXIT_SCORE:
            if key in (pygame.K_ESCAPE, pygame.K_RETURN):
                self.quit()

        elif state == GameState.FINISHED:
            if key == pygame.K_RETURN:
                self.model.load_circuit()
                self.model.state = GameState.COUNTDOWN
                self.model.countdown_start = pygame.time.get_ticks()

            elif key == pygame.K_ESCAPE:
                self.model.state = GameState.MENU

        elif state == GameState.COUNTDOWN:
            pass

    def handle_menu_key(self, key: int) -> None:
        """
        Gere les commandes du menu principal.
        """

        if key == pygame.K_RETURN:
            self.model.state = GameState.TRACK_SELECTION

        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.EXIT_SCORE

    def handle_track_selection_key(self, key: int) -> None:
        """
        Gere les commandes de selection du circuit.
        """

        if key == pygame.K_LEFT:
            self.model.change_track(-1)

        elif key == pygame.K_RIGHT:
            self.model.change_track(1)

        elif key == pygame.K_UP:
            self.model.move_track(0, -1)

        elif key == pygame.K_DOWN:
            self.model.move_track(0, 1)

        elif key == pygame.K_RETURN:
            if self.model.names_confirmed:
                self.model.state = GameState.CAR_SELECTION
            else:
                self.model.player_names = {1: "", 2: ""}
                self.model.active_name_player = 1
                self.model.state = GameState.NAME_ENTRY
                pygame.key.start_text_input()

        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def handle_name_entry_key(self, key: int) -> None:
        """Permet aux deux joueurs de saisir leur nom avant le choix des voitures."""
        if key == pygame.K_BACKSPACE:
            player_id = self.model.active_name_player
            self.model.player_names[player_id] = self.model.player_names[player_id][:-1]
        elif key == pygame.K_TAB:
            self.model.active_name_player = 2 if self.model.active_name_player == 1 else 1
        elif key == pygame.K_RETURN:
            if self.model.active_name_player == 1:
                self.model.active_name_player = 2
            else:
                for player_id in (1, 2):
                    name = self.model.player_names[player_id].strip()
                    self.model.player_names[player_id] = name or f"Joueur {player_id}"
                self.model.names_confirmed = True
                pygame.key.stop_text_input()
                self.model.state = GameState.CAR_SELECTION
        elif key == pygame.K_ESCAPE:
            pygame.key.stop_text_input()
            self.model.state = GameState.TRACK_SELECTION

    def _add_name_text(self, text: str) -> None:
        """Ajoute le texte saisi au nom du joueur actif."""
        player_id = self.model.active_name_player
        current = self.model.player_names[player_id]
        if len(current) < 14:
            # Ignore les caracteres de controle et conserve les caracteres saisis.
            clean = ''.join(char for char in text if char.isprintable())
            self.model.player_names[player_id] = (current + clean)[:14]

    def handle_car_selection_key(self, key: int) -> None:
        """
        Gere le choix des voitures.
        Joueur 1 : fleches.
        Joueur 2 : Q / D.
        """

        if key == pygame.K_LEFT:
            self.model.change_car(1, -1)

        elif key == pygame.K_RIGHT:
            self.model.change_car(1, 1)

        elif key == pygame.K_q:
            self.model.change_car(2, -1)

        elif key == pygame.K_d:
            self.model.change_car(2, 1)

        elif key == pygame.K_RETURN:
            self.model.load_circuit()
            self.model.state = GameState.COUNTDOWN
            self.model.countdown_start = pygame.time.get_ticks()

        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.TRACK_SELECTION

    def handle_racing_key(self, key: int) -> None:
        """
        Gere les commandes ponctuelles pendant la course.
        """

        if key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

        elif key == pygame.K_m:
            self.model.use_item(1)

        elif key == pygame.K_f:
            self.model.use_item(2)

        elif key == pygame.K_BACKSPACE:
            self.model.respawn_car(1)

        elif key == pygame.K_r:
            self.model.respawn_car(2)

        elif key == pygame.K_F3:
            self.model.collision_debug = not self.model.collision_debug

    def update(self) -> None:
        """
        Met a jour la course et les transitions entre les manches.
        """

        if self.model.state == GameState.ROUND_RESULT:
            elapsed = (
                pygame.time.get_ticks()
                - self.round_result_started
            )

            if elapsed >= self.round_result_duration:
                self.model.advance_after_round_result()

                # Chaque nouvelle manche commence par le meme compte a rebours
                # que la premiere (y compris la manche decisive aleatoire).
                if self.model.state == GameState.RACING:
                    self.model.state = GameState.COUNTDOWN
                    self.model.countdown_start = pygame.time.get_ticks()

            return

        if self.model.state == GameState.COUNTDOWN:
            elapsed = (
                pygame.time.get_ticks()
                - self.model.countdown_start
            )

            if elapsed >= 4000:
                self.model.state = GameState.RACING
                self.model.race_start_time = pygame.time.get_ticks()

            return

        if self.model.state != GameState.RACING:
            return

        coordinator = self.model.race_coordinator

        if coordinator is not None and coordinator.winner is not None:
            self.model.race_duration = (
                pygame.time.get_ticks()
                - self.model.race_start_time
            ) / 1000

            self._show_round_result(coordinator.winner)
            return

        p1_input, p2_input = self.input_handler.get_inputs()

        if len(self.model.cars) == 2:
            self.apply_input(self.model.cars[0], p1_input, self.model.circuit)
            self.apply_input(self.model.cars[1], p2_input, self.model.circuit)

        self.model.update()

        coordinator = self.model.race_coordinator

        if coordinator is not None and coordinator.winner is not None:
            self.model.race_duration = (
                pygame.time.get_ticks()
                - self.model.race_start_time
            ) / 1000

            self._show_round_result(coordinator.winner)

    def _show_round_result(self, player_id: int) -> None:
        """
        Arrete la course et lance l'affichage du resultat de manche.
        """

        self.model.register_round_winner(player_id)
        self.model.state = GameState.ROUND_RESULT
        self.round_result_started = pygame.time.get_ticks()

    def apply_input(self, car, player_input, circuit=None) -> None:
        """Applique les commandes en tenant compte du terrain courant."""
        terrain = circuit.get_terrain_at_pixel(car.x, car.y) if circuit is not None else None

        if player_input.get("freinage", False):
            car.freinage(terrain)
        elif player_input.get("reculer", False):
            car.reculer(terrain)
        elif player_input.get("accelerate", False):
            car.accelerate(terrain)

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
        """
        Ferme le jeu.
        """

        self.running = False
        pygame.quit()
        sys.exit()
