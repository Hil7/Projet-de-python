import pygame
from constants import (
    WINDOW_WIDTH, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)
from model.game_model import GameModel
from pathlib import Path

class GameView:
    """
    Gere l'affichage graphique du jeu.

    Dessine le menu, le circuit, les blocs, les objets
    et la voiture selon l'etat actuel du modele.
    """

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.title_font = pygame.font.SysFont("Arial", 36)
        self.small_font = pygame.font.SysFont("Arial", 18)

        # Dictionnaire qui stocke les images des terrains deja chargees
        self.terrain_images = {}

        # Dossier contenant les images des objets
        self.boost_dir = Path(__file__).resolve().parent.parent / "boost"

        # Association entre les noms des objets et leurs images
        item_files = {
            "champignon": "cpg.png",
            "banane": "banane.png",
            "bombe": "bombe.png",
            "etoile": "etoile.png",
            "carapace_bleue": "tortue.png",
            "boost": "fleche.png"
        }

        self.item_images = {}

        for item_name, filename in item_files.items():

            image_path = self.boost_dir / filename

            try:
                image = pygame.image.load(str(image_path)).convert_alpha()

                image = pygame.transform.scale(
                    image,
                    (45, 45)
                )

                self.item_images[item_name] = image

            except pygame.error:
                print(f"Impossible de charger l'image : {image_path}")



    def _get_tile_image(self, tile) -> pygame.Surface:
        """
        Charge et retourne l'image graphique d'une case.
        """

        image_path = tile.get_image_path()

        if image_path not in self.terrain_images:

            image = pygame.image.load(image_path).convert_alpha()

            image = pygame.transform.scale(
                image,
                (TILE_SIZE, TILE_SIZE)
            )

            self.terrain_images[image_path] = image

        return self.terrain_images[image_path]

    def draw(self, model: GameModel) -> None:
        """
        Dessine l'ecran selon l'etat actuel du jeu.
        """

        self.screen.fill(COLOR_BG)

        if model.state == GameState.MENU:
            self._draw_menu(model)

        elif model.state == GameState.TRACK_SELECTION:
            self._draw_track_selection(model)

        elif model.state == GameState.RACING:
            self._draw_racing(model)

        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        """
        Dessine le menu principal.
        """

        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT
        )

        self.screen.blit(
            title_surf,
            title_surf.get_rect(center=(cx, 160))
        )

        options = [
            ("JOUER (Enter)", GameState.TRACK_SELECTION),
            ("QUITTER (Escape)", None)
        ]

        for i, (label, _) in enumerate(options):

            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)

            pygame.draw.rect(
                self.screen, COLOR_PANEL, rect, border_radius=8
            )

            pygame.draw.rect(
                self.screen, COLOR_PANEL_BORDER,
                rect, 2, border_radius=8
            )

            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT
            )

            self.screen.blit(
                text_surf,
                text_surf.get_rect(center=rect.center)
            )

    def _draw_racing(self, model: GameModel) -> None:
        """
        Dessine le circuit, les blocs, les objets et la voiture.
        """

        if model.circuit is None or model.car is None:
            return

        # Affichage des cases du circuit
        for row_idx, row in enumerate(model.circuit.grid):

            for col_idx, tile in enumerate(row):

                image = self._get_tile_image(tile)

                self.screen.blit(
                    image,
                    (col_idx * TILE_SIZE, row_idx * TILE_SIZE)
                )

        # Affichage des blocs de depart
        self._draw_starting_blocks(model)

        # Affichage des checkpoints
        self._draw_checkpoints(model)

        # Affichage des boosts
        self._draw_boosts(model)

        # Affichage des ItemBlocks
        self._draw_item_blocks(model)

        # Affichage de la ligne d'arrivee
        self._draw_finish_line(model)

        # Affichage des objets poses sur le circuit
        self._draw_placed_items(model)

        # Affichage de la voiture
        surf, rect = model.car.get_rotated_sprite()
        self.screen.blit(surf, rect)

        # Affichage de l'objet actuellement detenu
        self._draw_item_hud(model)

        self._draw_active_effects(model)
        

    def _draw_starting_blocks(self, model: GameModel) -> None:
        """
        Affiche les positions de depart des joueurs.
        """

        for block in model.circuit.starting_blocks:

            x = block.col * TILE_SIZE
            y = block.row * TILE_SIZE

            rect = pygame.Rect(
                x + 5, y + 5,
                TILE_SIZE - 10, TILE_SIZE - 10
            )

            if block.player_id == 1:
                color = (50, 120, 255)
            else:
                color = (255, 70, 70)

            pygame.draw.rect(
                self.screen,
                color,
                rect,
                border_radius=5
            )

            text = self.font.render(
                str(block.player_id), True, (255, 255, 255)
            )

            self.screen.blit(
                text,
                text.get_rect(center=rect.center)
            )

    def _draw_checkpoints(self, model: GameModel) -> None:
        """
        Affiche les checkpoints avec des drapeaux jaunes numerotes.
        """

        for checkpoint in model.circuit.checkpoints:

            x = checkpoint.col * TILE_SIZE
            y = checkpoint.row * TILE_SIZE

            pole_x = x + TILE_SIZE // 3
            pole_top = y + TILE_SIZE // 8
            pole_bottom = y + TILE_SIZE - 5

            pygame.draw.line(
                self.screen,
                (0, 0, 0),
                (pole_x, pole_top),
                (pole_x, pole_bottom),
                3
            )

            flag_points = [
                (pole_x, pole_top),
                (pole_x + TILE_SIZE // 2, pole_top + 4),
                (pole_x + TILE_SIZE // 2 - 5, pole_top + TILE_SIZE // 3),
                (pole_x, pole_top + TILE_SIZE // 3)
            ]

            pygame.draw.polygon(
                self.screen,
                (255, 210, 0),
                flag_points
            )

            text = self.small_font.render(
                str(checkpoint.checkpoint_id),
                True,
                (30, 30, 30)
            )

            text_rect = text.get_rect(
                center=(
                    pole_x + TILE_SIZE // 4,
                    pole_top + TILE_SIZE // 6
                )
            )

            self.screen.blit(text, text_rect)

    def _draw_boosts(self, model: GameModel) -> None:
        """
        Affiche les boosts avec leur image.
        """

        image = self.item_images.get("boost")

        if image is None:
            return

        image = pygame.transform.scale(
            image,
            (TILE_SIZE, TILE_SIZE)
        )

        for boost in model.circuit.boosts:

            x = boost.col * TILE_SIZE
            y = boost.row * TILE_SIZE

            rect = image.get_rect(
                center=(
                    x + TILE_SIZE // 2,
                    y + TILE_SIZE // 2
                )
            )

            self.screen.blit(image, rect)


    def _draw_item_blocks(self, model: GameModel) -> None:
        """
        Affiche les ItemBlocks sous forme de cubes avec un point
        d'interrogation.
        """

        item_blocks = getattr(model.circuit, "item_blocks", [])

        for block in item_blocks:

            x = block.col * TILE_SIZE
            y = block.row * TILE_SIZE

            rect = pygame.Rect(
                x + 5,
                y + 5,
                TILE_SIZE - 10,
                TILE_SIZE - 10
            )

            # Corps du bloc
            pygame.draw.rect(
                self.screen,
                (255, 170, 0),
                rect,
                border_radius=6
            )

            # Contour
            pygame.draw.rect(
                self.screen,
                (255, 230, 80),
                rect,
                3,
                border_radius=6
            )

            # Point d'interrogation
            text = self.title_font.render(
                "?",
                True,
                (255, 255, 255)
            )

            self.screen.blit(
                text,
                text.get_rect(center=rect.center)
            )

    
    def _draw_placed_items(self, model: GameModel) -> None:
        """
        Affiche les objets poses sur le circuit.
        """

        placed_items = getattr(model, "placed_items", [])

        for item in placed_items:

            item_type = item.item_type.lower()

            # Recuperation de l'image correspondante
            image = self.item_images.get(item_type)

            if image is None:
                continue

            rect = image.get_rect(
                center=(
                    int(item.x),
                    int(item.y)
                )
            )

            self.screen.blit(image, rect)


    def _draw_item_hud(self, model: GameModel) -> None:
        """
        Affiche l'objet actuellement possede par le joueur.
        """

        held_item = getattr(model, "held_item", None)

        rect = pygame.Rect(10, 10, 160, 65)

        pygame.draw.rect(
            self.screen,
            COLOR_PANEL,
            rect,
            border_radius=8
        )

        pygame.draw.rect(
            self.screen,
            COLOR_PANEL_BORDER,
            rect,
            2,
            border_radius=8
        )

        title = self.small_font.render(
            "Objet (ESPACE)",
            True,
            COLOR_TEXT
        )

        self.screen.blit(title, (rect.x + 8, rect.y + 5))

        if held_item is None:
            item_name = "Vide"
        else:
            item_type = getattr(held_item, "item_type", held_item)

            item_names = {
                "champignon": "Champignon",
                "banane": "Banane",
                "bombe": "Bombe",
                "etoile": "Etoile",
                "carapace_bleue": "Carapace bleue"
            }

            item_name = item_names.get(item_type, str(item_type))

            image = self.item_images.get(item_type)

            if image is not None:
                self.screen.blit(
                    image,
                    (rect.x + 105, rect.y + 12)
                )

        text = self.small_font.render(
            item_name,
            True,
            COLOR_ACCENT
        )

        self.screen.blit(text, (rect.x + 8, rect.y + 35))


    def _draw_finish_line(self, model: GameModel) -> None:
        """
        Affiche un drapeau a damier pour la ligne d'arrivee.
        """

        finish_line = model.circuit.finish_line

        if finish_line is None:
            return

        x = finish_line.col * TILE_SIZE
        y = finish_line.row * TILE_SIZE

        pole_x = x + TILE_SIZE // 3
        pole_top = y + TILE_SIZE // 8
        pole_bottom = y + TILE_SIZE - 5

        pygame.draw.line(
            self.screen,
            (0, 0, 0),
            (pole_x, pole_top),
            (pole_x, pole_bottom),
            3
        )

        flag_width = TILE_SIZE // 2
        square_size = max(2, flag_width // 4)

        for row in range(4):
            for col in range(4):

                color = (
                    (255, 255, 255)
                    if (row + col) % 2 == 0
                    else (0, 0, 0)
                )

                rect = pygame.Rect(
                    pole_x + col * square_size,
                    pole_top + row * square_size,
                    square_size,
                    square_size
                )

                pygame.draw.rect(
                    self.screen,
                    color,
                    rect
                )

        pygame.draw.rect(
            self.screen,
            (255, 255, 255),
            pygame.Rect(
                pole_x,
                pole_top,
                square_size * 4,
                square_size * 4
            ),
            1
        )

    def _draw_track_selection(self, model: GameModel) -> None:
        """
        Affiche automatiquement les circuits disponibles
        a partir des fichiers JSON.
        """

        cx = WINDOW_WIDTH // 2

        title_surf = self.title_font.render(
            "Choisissez votre circuit", True, COLOR_ACCENT
        )

        self.screen.blit(
            title_surf,
            title_surf.get_rect(center=(cx, 60))
        )

        if not model.tracks:

            text_surf = self.font.render(
                "Aucun circuit disponible", True, COLOR_TEXT
            )

            self.screen.blit(
                text_surf,
                text_surf.get_rect(center=(cx, 280))
            )

            return

        last_rect_bottom = 0

        for i, track_data in enumerate(model.tracks):

            track_name = track_data["name"]

            y = 150 + i * 70

            rect = pygame.Rect(cx - 220, y - 20, 440, 45)
            last_rect_bottom = rect.bottom

            if i == model.selected_track:

                background_color = (70, 70, 100)
                text_color = COLOR_ACCENT
                border_color = COLOR_ACCENT

            else:

                background_color = COLOR_PANEL
                text_color = COLOR_TEXT
                border_color = COLOR_PANEL_BORDER

            pygame.draw.rect(
                self.screen,
                background_color,
                rect,
                border_radius=8
            )

            pygame.draw.rect(
                self.screen,
                border_color,
                rect,
                3,
                border_radius=8
            )

            if i == model.selected_track:
                label = "> " + track_name + " <"
            else:
                label = track_name

            text_surf = self.font.render(
                label, True, text_color
            )

            self.screen.blit(
                text_surf,
                text_surf.get_rect(center=rect.center)
            )

        instructions = [
            "Fleches gauche / droite : choisir le circuit",
            "Entree : commencer la course",
            "Echap : retour au menu"
        ]

        start_y = last_rect_bottom + 30

        for i, instruction in enumerate(instructions):

            text_surf = self.small_font.render(
                instruction, True, COLOR_TEXT
            )

            self.screen.blit(
                text_surf,
                text_surf.get_rect(center=(cx, start_y + i * 28))
            )


    def _draw_active_effects(self, model: GameModel):
        """
        Affiche les effets actifs et leur duree restante.
        """

        if model.car is None:
            return

        effects = model.car.get_active_effects()

        x = 15
        y = 90

        for effect in effects:

            image = self.item_images.get(effect["image"])

            pygame.draw.rect(
                self.screen,
                COLOR_PANEL,
                pygame.Rect(x, y, 190, 65),
                border_radius=8
            )

            pygame.draw.rect(
                self.screen,
                COLOR_PANEL_BORDER,
                pygame.Rect(x, y, 190, 65),
                2,
                border_radius=8
            )

            if image is not None:
                self.screen.blit(image, (x + 8, y + 10))

            name = self.small_font.render(
                effect["name"],
                True,
                COLOR_TEXT
            )

            self.screen.blit(name, (x + 60, y + 5))

            seconds = effect["timer"] / 60

            timer_text = self.small_font.render(
                f"{seconds:.1f} s",
                True,
                COLOR_ACCENT
            )

            self.screen.blit(timer_text, (x + 60, y + 25))

            ratio = max(
                0,
                min(1, effect["timer"] / effect["duration"])
            )

            pygame.draw.rect(
                self.screen,
                (90, 90, 90),
                pygame.Rect(x + 60, y + 47, 115, 7)
            )

            pygame.draw.rect(
                self.screen,
                (40, 200, 100),
                pygame.Rect(
                    x + 60,
                    y + 47,
                    int(115 * ratio),
                    7
                )
            )

            y += 75
