
import pygame


MAPPING = {
    # Joueur 1 : fleches directionnelles
    1: {
        pygame.K_UP: "accelerate",
        pygame.K_DOWN: "reculer",
        pygame.K_SPACE: "freinage",
        pygame.K_LEFT: "turn_left",
        pygame.K_RIGHT: "turn_right",
    },

    # Joueur 2 : ZQSDEF
    2:  {
        pygame.K_z: "accelerate",
        pygame.K_s: "reculer",
        pygame.K_LSHIFT: "freinage",
        pygame.K_q: "turn_left",
        pygame.K_d: "turn_right",
    }
}


class InputHandler:
    """
    Gere la detection des touches du clavier.

    Associe les touches physiques aux actions
    disponibles pour chaque joueur.
    """

    def __init__(self):
        self.mapping = MAPPING

    def get_inputs(self, player_number: int) -> dict:
        """
        Determine quelles touches sont actuellement maintenues
        pour le joueur demande.
        Retourne un dictionnaire avec les actions correspondantes.
        """

        if player_number not in self.mapping:
            raise ValueError(
                f"Le numero de joueur est invalide : {player_number}"
            )

        keys = pygame.key.get_pressed()

        p = {
            action: False
            for action in self.mapping[player_number].values()
        }

        for key, action in self.mapping[player_number].items():
            if keys[key]:
                p[action] = True

        return p
