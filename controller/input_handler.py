"""Association des touches du clavier aux actions des joueurs."""

import pygame

# Joueur 1 : flèches directionnelles
MAPPING_JOUEUR1 = {
    pygame.K_UP: "accelerate",
    pygame.K_DOWN: "reculer",
    pygame.K_LEFT: "turn_left",
    pygame.K_RIGHT: "turn_right",
    pygame.K_RCTRL: "freinage",
    pygame.K_RSHIFT: "drift",
}

# Joueur 2 : commandes AZERTY (QZSD)
MAPPING_JOUEUR2 = {
    pygame.K_q: "turn_left",
    pygame.K_z: "accelerate",
    pygame.K_s: "reculer",
    pygame.K_d: "turn_right",
    pygame.K_LCTRL: "freinage",
    pygame.K_LSHIFT: "drift",
}

class InputHandler:
    """
    Gère la detection des touches du clavier.

    Joueur 1 : haut = avancer, bas = reculer,
    gauche/droite = tourner.

    Joueur 2 : Q = gauche, Z = avancer,
    S = reculer, D = droite.
    """

    def __init__(self):
        """Associe les dictionnaires de touches aux deux joueurs."""
        self.mapping1 = MAPPING_JOUEUR1
        self.mapping2 = MAPPING_JOUEUR2

    def get_inputs(self) -> tuple:
        """Retourne les commandes des deux joueurs."""

        keys = pygame.key.get_pressed()

        # Joueur 1
        p1 = {action: False for action in self.mapping1.values()}

        for key, action in self.mapping1.items():
            if keys[key]:
                p1[action] = True

        # Joueur 2
        p2 = {action: False for action in self.mapping2.values()}

        for key, action in self.mapping2.items():
            if keys[key]:
                p2[action] = True

        return p1, p2
