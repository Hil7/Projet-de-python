
import pygame

MAPPING = {
    pygame.K_UP: "accelerate",
    pygame.K_DOWN: "reculer",
    pygame.K_LSHIFT: "freinage"
}


class InputHandler:
    """
    Gere la detection des touches du clavier.

    Associe les touches physiques aux actions
    disponibles pour le joueur.
    """

    def __init__(self):
        self.mapping = MAPPING

    def get_inputs(self) -> dict:
        """
        Determine quelles touches sont actuellement maintenues.
        Retourne un dictionnaire avec les actions correspondantes.
        """

        keys = pygame.key.get_pressed()

        p = {
            action: False
            for action in self.mapping.values()
        }

        for key, action in self.mapping.items():
            if keys[key]:
                p[action] = True

        return p
