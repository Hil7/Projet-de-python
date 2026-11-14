import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState, TRACK_NAMES
)
from model.game_model import GameModel


class GameView:
    """
    Gere l'affichage graphique du jeu.

    Dessine le menu ou le circuit et la voiture
    selon l'etat actuel du modele.
    """

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.title_font = pygame.font.SysFont("Arial", 36)


    def draw(self, model: GameModel) -> None: 
        """ 
        Dessine l'ecran selon l'etat actuel du jeu.

        Affiche le menu ou la course puis actualise
        l'affichage de la fenetre.
        """

        self.screen.fill(COLOR_BG)  #efface l'ecran avec la couleur de fond
        if model.state == GameState.MENU:
            self._draw_menu(model)

        elif model.state == GameState.TRACK_SELECTION:
            self._draw_track_selection(model)
        
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        pygame.display.flip()   #actualise l'affichage pour voire le nouveau dessin.

    def _draw_menu(self, model: GameModel) -> None: # dessine le menu principal
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        options = [("JOUER (Enter)", GameState.RACING),
                   ("QUITTER (Escape)", None)]
        for i, (label, _) in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_racing(self, model: GameModel) -> None:   # dessine le circuit et la voiture
        """
        Dessine les elements graphiques de la course.

        Affiche les cases du circuit et le sprite
        de la voiture a sa position actuelle.
        """
        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                sprite = tile.get_sprite(TILE_SIZE)
                self.screen.blit(
                    sprite, (col_idx * TILE_SIZE, row_idx * TILE_SIZE))

        if model.circuit is None:
            return
        surf, rect = model.car.get_rotated_sprite()
        self.screen.blit(surf, rect)


    def _draw_track_selection(self, model: GameModel) -> None:

        cx = WINDOW_WIDTH // 2

        title_surf = self.title_font.render("Choisissez votre circuit", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 140)))

        for i, track_name in enumerate(TRACK_NAMES):

            y = 280 + i * 100
            rect = pygame.Rect(cx - 220, y - 30, 440, 60)

            # Le circuit selectionne est mis en evidence
            if i == model.selected_track:
                background_color = (70, 70, 100)
                text_color = COLOR_ACCENT
                border_color = COLOR_ACCENT
            else:
                background_color = COLOR_PANEL
                text_color = COLOR_TEXT
                border_color = COLOR_PANEL_BORDER

            pygame.draw.rect(self.screen, background_color, rect, border_radius=8)
            pygame.draw.rect(self.screen, border_color, rect, 3, border_radius=8)

            # On ajoute une fleche devant le circuit selectionne
            if i == model.selected_track:
                label = "> " + track_name + " <"
            else:
                label = track_name

            text_surf = self.font.render(label, True, text_color)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

        instructions = [
            "Fleches gauche / droite : choisir le circuit",
            "Entree : commencer la course",
            "Echap : retour au menu"
        ]

        for i, instruction in enumerate(instructions):
            text_surf = self.font.render(instruction, True, COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=(cx, 500 + i * 40)))
