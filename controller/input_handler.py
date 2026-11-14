import pygame


MAPPING_JOUEUR1 = {
    pygame.K_UP:     "accelerate",
    pygame.K_DOWN:     "reculer",
    pygame.K_SPACE:     "freinage",
    pygame.K_LEFT:   "turn_left",
    pygame.K_RIGHT:  "turn_right",
}

MAPPING_JOUEUR2 = {
    pygame.K_z:     "accelerate",
    pygame.K_s:     "reculer",
    pygame.K_LSHIFT:     "freinage",
    pygame.K_q:   "turn_left",
    pygame.K_d:  "turn_right",
}


class InputHandler:

    def __init__(self):
        self.mapping1 = MAPPING_JOUEUR1
        self.mapping2 = MAPPING_JOUEUR2

    def get_inputs(self) -> dict:
        keys = pygame.key.get_pressed()
        #JOUEUR 1
        p1 = {action: False for action in self.mapping1.values()}

        for key, action in self.mapping1.items():
            if keys[key]:
                p1[action] = True

        #JOUEUR 2
        p2 = {action: False for action in self.mapping2.values()}
        
        for key, action in self.mapping2.items():
            if keys[key]:
                p2[action] = True

        return p1,p2
