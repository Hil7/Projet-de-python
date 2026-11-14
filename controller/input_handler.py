import pygame

MAPPING = {
    pygame.K_UP:     "accelerate",  # fleche haut = accélérer
    pygame.K_DOWN:     "reculer",   # fleche bas = reculer
    pygame.K_SPACE:     "freinage", # barre espace = freinage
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
        """ determine quelles touches sont actuellement maintenues 
        retourne un dictionnaire avec les actions correspondantes
        """
        keys = pygame.key.get_pressed() # récupère l'état actuel de toutes les touches du clavier
        p = {action: False for action in self.mapping.values()} # initialisation du dictionnaire des actions à False

        for key, action in self.mapping.items():
            if keys[key]:
                p[action] = True

        return p    # retourne au controleur
