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

    Coordonne les entrees du joueur, la mise a jour
    du modele et l'affichage de la vue.
    """

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()    # controle la fréquence d'affichage du jeu
        self.model = GameModel()    # contient les donnéés du jeu (état, circuit, voiture, etc.)
        self.view = GameView(self.screen)   # responsable de l'affichage du jeu
        self.input_handler = InputHandler() # recupere les entrées utilisateur (clavier, souris, etc.)
        self.running = True #indique si le jeu est en cours d'exécution


    def run(self) -> None:
        """
        Lance la boucle principale du jeu.

        Gere les evenements, met a jour le jeu,
        dessine l'ecran et limite la frequence a FPS.
        """

        while self.running:
            self.handle_events()    # recupère l'evenement (fermeture de la fenêtre, appui sur une touche, etc.)
            self.update()   # met à jour l'état du jeu (position de la voiture, état du circuit, etc.)
            self.render()   # demande à la vue d'afficher l'état actuel du jeu
            self.clock.tick(FPS) 


    def handle_events(self) -> None:
        """
        Recupere et traite les evenements Pygame.

        Gere notamment la fermeture de la fenetre
        et les appuis ponctuels sur les touches.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:   # fermeture de la fenêtre
                self.quit()
            elif event.type == pygame.KEYDOWN:  # appui sur une touche du clavier
                self.handle_keydown(event.key)


    def handle_keydown(self, key: int) -> None: # etat du jeu (menu, course, etc.)
        state = self.model.state

        if state == GameState.MENU: # etat du jeu : menu principal
            self.handle_menu_key(key)
        
        elif state == GameState.TRACK_SELECTION:
            self.handle_track_selection_key(key)

        elif state == GameState.RACING:
            self.handle_racing_key(key)


    def handle_menu_key(self, key: int) -> None:
        if key == pygame.K_RETURN:  # appui sur la touche Entrée = Circuit est chargé (etat RACING)
            self.model.state = GameState.TRACK_SELECTION

        elif key == pygame.K_ESCAPE:    # jeu fermé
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
        """
        Met a jour le jeu si celui-ci est en course.

        Recupere les commandes du joueur, les applique
        a la voiture et demande la mise a jour du modele.
        """

        if self.model.state != GameState.RACING:    # s'assure que les voitures ne bougent si on est en etat MENU
            return

        p1_input = self.input_handler.get_inputs()  # touches actuellement maintenues
        car = self.model.car

        if car is not None:
            self.apply_input(car, p1_input)
            
        self.model.update()


    def apply_input(self, car, player_input) -> None:
        """
        Applique les commandes du joueur a la voiture.

        Selon les entrees recues, declenche le freinage,
        l'acceleration ou la marche arriere.
        """

        if player_input['freinage']:
            car.freinage()
        elif player_input['accelerate']:
            car.accelerate()
        elif player_input['reculer']:
            car.reculer()


    def render(self) -> None:
        """
        Demande a la vue de dessiner l'etat actuel du jeu.
        """
        self.view.draw(self.model)
        

    def quit(self) -> None:
        self.running = False
        pygame.quit()
        sys.exit()
