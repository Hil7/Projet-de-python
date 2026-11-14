import pygame
from controller.game_controller import GameController

# ne contient pas directement la logique du jeu. 
# Il délègue cette responsabilité au contrôleur.

def main():
    pygame.init() # initialise les differents modules de pygame
    pygame.display.set_caption("Projet Python - Jeu de course 2D")

    controller = GameController()   # Crée une instance du contrôleur
    controller.run()    # lance la boucle principale du jeu

    pygame.quit()


if __name__ == "__main__":
    main()
