
import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState, TRACK_NAMES
)
from model.game_model import GameModel


class GameView:

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.title_font = pygame.font.SysFont("Arial", 36)

    def draw(self, model: GameModel) -> None:
        self.screen.fill(COLOR_BG)

        if model.state == GameState.MENU:
            self._draw_menu(model)

        elif model.state == GameState.TRACK_SELECTION:
            self._draw_track_selection(model)

        elif model.state == GameState.RACING:
            self._draw_racing(model)

        elif model.state == GameState.FINISHED:
            self._draw_finished(model)

        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        cx = WINDOW_WIDTH // 2
        title_surf = self.font.render("Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))
        options = [("JOUER (Enter)", GameState.RACING),("QUITTER (Escape)", None)]

        for i, (label, _) in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,rect, 2, border_radius=8)

            text_surf = self.font.render(label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_track_selection(self, model: GameModel) -> None:
        cx = WINDOW_WIDTH // 2
        title_surf = self.title_font.render("Choisissez votre circuit", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 140)))

        for i, track_name in enumerate(TRACK_NAMES):
            y = 280 + i * 100
            rect = pygame.Rect(cx - 220, y - 30, 440, 60)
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

            if i == model.selected_track:
                label = "> " + track_name + " <"
            else:
                label = track_name

            text_surf = self.font.render(label, True, text_color)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

        instructions = ["Fleches gauche / droite : choisir le circuit","Entree : commencer la course","Echap : retour au menu"]

        for i, instruction in enumerate(instructions):
            text_surf = self.font.render(instruction, True, COLOR_TEXT)
            self.screen.blit(text_surf,text_surf.get_rect(center=(cx, 500 + i * 40)))

    def _draw_racing(self, model: GameModel) -> None:
        if model.circuit is None:
            return
        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                sprite = tile.get_sprite(TILE_SIZE)
                self.screen.blit(sprite, (col_idx * TILE_SIZE, row_idx * TILE_SIZE))
        self._draw_items(model)

        if model.car is not None:
            surf, rect = model.car.get_rotated_sprite()
            self.screen.blit(surf, rect)

        if model.car2 is not None:
            surf, rect = model.car2.get_rotated_sprite()
            self.screen.blit(surf, rect)

    def _draw_items(self, model):
        for item in model.items:
            x = item.col * TILE_SIZE + TILE_SIZE // 2
            y = item.row * TILE_SIZE + TILE_SIZE // 2

            if item.__class__.__name__ == "Mushroom":
                color = (255, 0, 0)
            elif item.__class__.__name__ == "Banana":
                color = (255, 230, 0)
            elif item.__class__.__name__ == "Bomb":
                color = (30, 30, 30)
            elif item.__class__.__name__ == "Star":
                color = (255, 215, 0)
            elif item.__class__.__name__ == "BlueShell":
                color = (0, 100, 255)
            else:
                color = (255, 255, 255)

            pygame.draw.circle(self.screen, color, (x, y), 14)

    def _draw_finished(self, model):
        self.screen.fill(COLOR_BG)

        texte = "VICTOIRE DE JOUEUR " + str(model.race_coordinator.winner)
        titre = self.title_font.render(texte, True, COLOR_ACCENT)

        self.screen.blit(titre, titre.get_rect(center=(WINDOW_WIDTH // 2, 300)))

        instruction = self.font.render("Appuyez sur ECHAP pour revenir au menu", True, COLOR_TEXT)
        self.screen.blit(instruction, instruction.get_rect(center=(WINDOW_WIDTH // 2, 400)))
