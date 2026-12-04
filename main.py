"""Point d entrée du jeu de course automobile."""

import pygame

from controller.game_controller import GameController

def main() -> None:
    """Initialise Pygame et lance le contrôleur du jeu."""
    pygame.init()
    pygame.display.set_caption("Jeu de course automobile 2D")

    try:
        GameController().run()
    finally:
        pygame.quit()

if __name__ == "__main__":
    main()
