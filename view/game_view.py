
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

        # Taille des petits elements affiches sur le circuit
        self.block_size = max(12, int(TILE_SIZE * 0.28))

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

        elif model.state == GameState.COUNTDOWN:
            self._draw_racing(model)
            self._draw_countdown(model)
        
        elif model.state == GameState.RACING:
            self._draw_racing(model)

        elif model.state == GameState.FINISHED:
            self._draw_racing(model)
            self._draw_winner(
                model,
                model.race_coordinator.winner
    )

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
        Dessine le circuit, les blocs, les objets et les deux voitures.
        """

        if model.circuit is None:
            return

        # Affichage des cases du circuit
        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                image = self._get_tile_image(tile)
                self.screen.blit(
                    image,
                    (col_idx * TILE_SIZE, row_idx * TILE_SIZE)
                )

        # Affichage des blocs
        self._draw_starting_blocks(model)
        self._draw_checkpoints(model)
        self._draw_boosts(model)
        self._draw_item_blocks(model)
        self._draw_finish_line(model)

        # Affichage des objets poses sur le circuit
        self._draw_placed_items(model)

        # Affichage des deux voitures
        for car in model.cars:
            sprite, rect = car.get_rotated_sprite()
            self.screen.blit(sprite, rect)

        # Affichage des objets detenus par les joueurs
        self._draw_item_hud(model)

        # Progression, messages et commandes propres a chaque joueur
        self._draw_player_progress(model)

        # Affichage des effets actifs des deux voitures
        self._draw_active_effects(model)

        
    def _draw_starting_blocks(self, model: GameModel) -> None:
        """Affiche les positions de depart des joueurs."""

        size = self.block_size

        for block in model.circuit.starting_blocks:

            x = block.col * TILE_SIZE + (TILE_SIZE - size) // 2
            y = block.row * TILE_SIZE + (TILE_SIZE - size) // 2

            rect = pygame.Rect(x, y, size, size)

            color = (50, 120, 255) if block.player_id == 1 else (255, 70, 70)

            pygame.draw.rect(self.screen, color, rect, border_radius=3)

            text = pygame.font.SysFont("Arial", 10, bold=True).render(
                str(block.player_id), True, (255, 255, 255)
            )

            self.screen.blit(text, text.get_rect(center=rect.center))

    
    def _draw_checkpoints(self, model: GameModel) -> None:
        """Affiche les petits drapeaux des checkpoints."""

        flag_width = 20
        flag_height = 10
        coordinator = model.race_coordinator

        for checkpoint in model.circuit.checkpoints:

            if coordinator is not None:
                if not coordinator.is_checkpoint_visible(checkpoint):
                    continue

            center_x = checkpoint.col * TILE_SIZE + TILE_SIZE // 2
            center_y = checkpoint.row * TILE_SIZE + TILE_SIZE // 2

            pole_x = center_x - flag_width // 2
            pole_top = center_y - flag_height // 2

            pygame.draw.line(
                self.screen,
                (0, 0, 0),
                (pole_x, pole_top),
                (pole_x, pole_top + flag_height + 5),
                1
            )

            points = [
                (pole_x, pole_top),
                (pole_x + flag_width, pole_top),
                (pole_x + flag_width - 2, pole_top + flag_height),
                (pole_x, pole_top + flag_height)
            ]

            pygame.draw.polygon(self.screen, (255, 210, 0), points)

            text = pygame.font.SysFont("Arial", 10, bold=True).render(
                str(checkpoint.checkpoint_id), True, (30, 30, 30)
            )

            self.screen.blit(
                text,
                text.get_rect(center=(
                    pole_x + flag_width // 2,
                    pole_top + flag_height // 2
                ))
            )


    
    def _draw_boosts(self, model: GameModel) -> None:
        """Affiche les boosts en petite taille."""

        original_image = self.item_images.get("boost")

        if original_image is None:
            return

        size = self.block_size

        image = pygame.transform.smoothscale(
            original_image, (size, size)
        )

        for boost in model.circuit.boosts:

            center_x = boost.col * TILE_SIZE + TILE_SIZE // 2
            center_y = boost.row * TILE_SIZE + TILE_SIZE // 2

            rect = image.get_rect(center=(center_x, center_y))

            self.screen.blit(image, rect)


            
    def _draw_item_blocks(self, model: GameModel) -> None:
        """Affiche les blocs d'objets en petite taille."""

        size = self.block_size

        for block in getattr(model.circuit, "item_blocks", []):

            center_x = block.col * TILE_SIZE + TILE_SIZE // 2
            center_y = block.row * TILE_SIZE + TILE_SIZE // 2

            rect = pygame.Rect(
                center_x - size // 2,
                center_y - size // 2,
                size,
                size
            )

            pygame.draw.rect(
                self.screen,
                (255, 170, 0),
                rect,
                border_radius=3
            )

            pygame.draw.rect(
                self.screen,
                (255, 230, 80),
                rect,
                1,
                border_radius=3
            )

            text = pygame.font.SysFont("Arial", 14, bold=True).render(
                "?",
                True,
                (255, 255, 255)
            )

            self.screen.blit(
                text,
                text.get_rect(center=rect.center)
            )


    
    def _draw_placed_items(self, model: GameModel) -> None:
        """Affiche les objets poses sur le circuit en petite taille."""

        size = self.block_size

        for item in getattr(model, "placed_items", []):

            item_type = item.item_type.lower()

            original_image = self.item_images.get(item_type)

            if original_image is None:
                continue

            image = pygame.transform.smoothscale(
                original_image,
                (size, size)
            )

            rect = image.get_rect(
                center=(int(item.x), int(item.y))
            )

            self.screen.blit(image, rect)
   
    
    def _draw_transparent_panel(
        self,
        rect: pygame.Rect,
        border_color,
        alpha: int = 155,
        border_width: int = 2,
        radius: int = 8
    ) -> None:
        """Dessine un panneau semi-transparent qui laisse voir le terrain."""
        panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(
            panel,
            (*COLOR_PANEL[:3], alpha),
            panel.get_rect(),
            border_radius=radius
        )
        pygame.draw.rect(
            panel,
            (*border_color[:3], 220),
            panel.get_rect(),
            border_width,
            border_radius=radius
        )
        self.screen.blit(panel, rect.topleft)

    def _draw_item_hud(self, model: GameModel) -> None:
        """Affiche l'objet et la touche d'utilisation de chaque joueur."""

        held_items = getattr(model, "held_items", {})

        for player_id in [1, 2]:

            panel_width = 170
            panel_height = 88
            x = 10 if player_id == 1 else WINDOW_WIDTH - panel_width - 10

            rect = pygame.Rect(x, 10, panel_width, panel_height)

            color = (50, 120, 255) if player_id == 1 else (180, 55, 55)
            self._draw_transparent_panel(rect, color, alpha=145)

            title = self.small_font.render(
                f"JOUEUR {player_id}", True, COLOR_TEXT
            )

            self.screen.blit(title, (rect.x + 8, rect.y + 5))

            held_item = held_items.get(player_id)

            # Affiche uniquement l'image si le joueur possede un objet.
            # Aucun texte "Vide" lorsque son inventaire est vide.
            if held_item is not None:

                image = self.item_images.get(held_item.item_type)

                if image is not None:
                    image = pygame.transform.smoothscale(image, (30, 30))
                    self.screen.blit(image, (rect.x + 8, rect.y + 32))

            key = "E" if player_id == 1 else "F"

            instruction = self.small_font.render(
                f"{key} : utiliser l'effet",
                True,
                COLOR_TEXT
            )

            self.screen.blit(
                instruction,
                (rect.x + 8, rect.y + 61)
            )


    
    def _draw_finish_line(self, model: GameModel) -> None:
        """Affiche un drapeau a damier sur chaque case de la ligne d'arrivee."""

        finish_lines = model.circuit.finish_line

        if finish_lines is None:
            return

        if not isinstance(finish_lines, (list, tuple)):
            finish_lines = [finish_lines]

        for finish_line in finish_lines:
            center_x = finish_line.col * TILE_SIZE + TILE_SIZE // 2
            center_y = finish_line.row * TILE_SIZE + TILE_SIZE // 2

            pole_x = center_x - 10
            pole_top = center_y - 15
            pole_bottom = center_y + 15

            pygame.draw.line(
                self.screen,
                (0, 0, 0),
                (pole_x, pole_top),
                (pole_x, pole_bottom),
                2
            )

            square_size = 4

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

                    pygame.draw.rect(self.screen, color, rect)

    
    def _draw_player_progress(self, model: GameModel) -> None:
        """Affiche les tours et le dernier evenement de chaque joueur."""
        coordinator = model.race_coordinator
        if coordinator is None:
            return

        for player_id in [1, 2]:
            width = 190
            height = 82
            x = 10 if player_id == 1 else WINDOW_WIDTH - width - 10
            y = 108
            color = (50, 120, 255) if player_id == 1 else (210, 65, 65)
            rect = pygame.Rect(x, y, width, height)
            self._draw_transparent_panel(rect, color, alpha=145)

            laps = coordinator.get_laps(player_id)
            lap_text = self.font.render(
                f"Tour : {laps}/{coordinator.total_laps}", True, COLOR_TEXT
            )
            self.screen.blit(lap_text, (x + 10, y + 8))

            next_checkpoint = coordinator.get_next_checkpoint(player_id)
            if next_checkpoint is None:
                checkpoint_label = "Checkpoint : termine"
            else:
                checkpoint_label = f"Prochain : CP {next_checkpoint.checkpoint_id}"
            cp_text = self.small_font.render(checkpoint_label, True, COLOR_ACCENT)
            self.screen.blit(cp_text, (x + 10, y + 40))

            message = model.player_messages.get(player_id, "")
            if message:
                message_text = self.small_font.render(message, True, (120, 255, 150))
                self.screen.blit(message_text, (x + 10, y + 66))

    
    def _draw_winner(self, model: GameModel, player_id: int) -> None:
        """Affiche l'écran complet de victoire."""

        # Fond sombre transparent
        overlay = pygame.Surface(
            (WINDOW_WIDTH, self.screen.get_height()),
            pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 210))
        self.screen.blit(overlay, (0, 0))

        # Panneau central
        panel = pygame.Rect(
            WINDOW_WIDTH // 2 - 280,
            180,
            560,
            370
        )

        pygame.draw.rect(
            self.screen, (25, 35, 55),
            panel, border_radius=18
        )
        pygame.draw.rect(
            self.screen, COLOR_ACCENT,
            panel, 4, border_radius=18
        )

        # Titre
        title = pygame.font.SysFont(
            "Arial", 58, bold=True
        ).render("VICTOIRE !", True, COLOR_ACCENT)

        self.screen.blit(
            title,
            title.get_rect(center=(WINDOW_WIDTH // 2, 235))
        )

        # Nom du gagnant
        player = pygame.font.SysFont(
            "Arial", 42, bold=True
        ).render(f"JOUEUR {player_id}", True, (255, 255, 255))

        self.screen.blit(
            player,
            player.get_rect(center=(WINDOW_WIDTH // 2, 305))
        )

        # Temps de la course
        minutes = int(model.race_duration // 60)
        seconds = model.race_duration % 60

        time_text = self.font.render(
            f"Temps : {minutes:02d}:{seconds:05.2f}",
            True, COLOR_TEXT
        )

        self.screen.blit(
            time_text,
            time_text.get_rect(center=(WINDOW_WIDTH // 2, 370))
        )

        # Nombre de tours
        laps = model.race_coordinator.get_laps(player_id)
        total_laps = model.race_coordinator.total_laps

        lap_text = self.font.render(
            f"Tours : {laps}/{total_laps}",
            True, COLOR_TEXT
        )

        self.screen.blit(
            lap_text,
            lap_text.get_rect(center=(WINDOW_WIDTH // 2, 415))
        )

        # Instructions
        replay = self.small_font.render(
            "ENTREE : rejouer",
            True, COLOR_ACCENT
        )

        menu = self.small_font.render(
            "ECHAP : retour au menu",
            True, COLOR_TEXT
        )

        self.screen.blit(
            replay,
            replay.get_rect(center=(WINDOW_WIDTH // 2, 480))
        )

        self.screen.blit(
            menu,
            menu.get_rect(center=(WINDOW_WIDTH // 2, 515))
        )


    def _draw_track_selection(self, model: GameModel) -> None:
        """
        Affiche les circuits disponibles et les commandes des joueurs.
        """

        cx = WINDOW_WIDTH // 2
        screen_height = self.screen.get_height()

        # Titre
        title = self.title_font.render(
            "Choisissez votre circuit",
            True,
            COLOR_ACCENT
        )

        self.screen.blit(
            title,
            title.get_rect(center=(cx, 55))
        )

        if not model.tracks:
            text = self.font.render(
                "Aucun circuit disponible",
                True,
                COLOR_TEXT
            )

            self.screen.blit(
                text,
                text.get_rect(center=(cx, 200))
            )
            return

        # Affichage des circuits
        start_y = 115
        spacing = 48

        for i, track_data in enumerate(model.tracks):

            track_name = track_data["name"]
            y = start_y + i * spacing

            rect = pygame.Rect(
                cx - 200,
                y,
                400,
                40
            )

            if i == model.selected_track:
                background_color = (70, 70, 100)
                text_color = COLOR_ACCENT
                border_color = COLOR_ACCENT
                label = "> " + track_name + " <"
            else:
                background_color = COLOR_PANEL
                text_color = COLOR_TEXT
                border_color = COLOR_PANEL_BORDER
                label = track_name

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
                2,
                border_radius=8
            )

            text = self.font.render(
                label,
                True,
                text_color
            )

            self.screen.blit(
                text,
                text.get_rect(center=rect.center)
            )

        # --------------------------------------------------
        # COMMANDES DES JOUEURS
        # --------------------------------------------------

        panel_height = 165
        panel_y = screen_height - panel_height - 12

        panel = pygame.Rect(
            15,
            panel_y,
            WINDOW_WIDTH - 30,
            panel_height
        )

        pygame.draw.rect(
            self.screen,
            COLOR_PANEL,
            panel,
            border_radius=10
        )

        pygame.draw.rect(
            self.screen,
            COLOR_PANEL_BORDER,
            panel,
            2,
            border_radius=10
        )

        # Titre des commandes
        controls_title = self.font.render(
            "COMMANDES DES JOUEURS",
            True,
            COLOR_ACCENT
        )

        self.screen.blit(
            controls_title,
            controls_title.get_rect(
                center=(cx, panel_y + 20)
            )
        )

        # Joueur 1
        player1_controls = [
            "JOUEUR 1",
            "Fleche haut : accelerer",
            "Fleche bas : reculer",
            "Fleches gauche/droite : tourner",
            "Espace : freiner",
            "E : utiliser un objet"
        ]

        # Joueur 2
        player2_controls = [
            "JOUEUR 2",
            "Z : accelerer",
            "S : reculer",
            "Q / D : tourner",
            "Shift gauche : freiner",
            "F : utiliser un objet"
        ]

        column_width = WINDOW_WIDTH // 2

        for player_index, controls in enumerate(
            [player1_controls, player2_controls]
        ):

            x = column_width * player_index + 25

            for i, instruction in enumerate(controls):

                if i == 0:
                    color = COLOR_ACCENT
                else:
                    color = COLOR_TEXT

                text = self.small_font.render(
                    instruction,
                    True,
                    color
                )

                self.screen.blit(
                    text,
                    (x, panel_y + 43 + i * 19)
                )

        # Instructions de selection du circuit
        footer = self.small_font.render(
            "Gauche / Droite : choisir | Entree : jouer | Echap : retour",
            True,
            COLOR_ACCENT
        )

        self.screen.blit(
            footer,
            footer.get_rect(
                center=(cx, panel_y - 12)
            )
        )

    
    def _draw_active_effects(self, model: GameModel) -> None:
        """
        Affiche les effets actifs des deux joueurs
        avec leur duree restante.
        """

        for player_id, car in enumerate(model.cars, start=1):

            effects = car.get_active_effects()

            x = 10 if player_id == 1 else WINDOW_WIDTH - 200
            y = 220

            for effect in effects:

                image = self.item_images.get(effect["image"])

                rect = pygame.Rect(x, y, 180, 60)
                self._draw_transparent_panel(
                    rect, COLOR_PANEL_BORDER, alpha=145
                )

                if image is not None:
                    image = pygame.transform.smoothscale(image, (36, 36))

                    self.screen.blit(
                        image,
                        (x + 8, y + 10)
                    )

                name = self.small_font.render(
                    effect["name"],
                    True,
                    COLOR_TEXT
                )

                self.screen.blit(
                    name,
                    (x + 55, y + 5)
                )

                seconds = effect["timer"] / 60

                timer_text = self.small_font.render(
                    f"{seconds:.1f} s",
                    True,
                    COLOR_ACCENT
                )

                self.screen.blit(
                    timer_text,
                    (x + 55, y + 25)
                )

                ratio = max(
                    0,
                    min(
                        1,
                        effect["timer"] / effect["duration"]
                    )
                )

                pygame.draw.rect(
                    self.screen,
                    (90, 90, 90),
                    pygame.Rect(x + 55, y + 47, 110, 7)
                )

                pygame.draw.rect(
                    self.screen,
                    (40, 200, 100),
                    pygame.Rect(
                        x + 55,
                        y + 47,
                        int(110 * ratio),
                        7
                    )
                )

                y += 75

    def _draw_countdown(self, model: GameModel) -> None:
        """Affiche le compte à rebours avant le début de la course."""

        elapsed = pygame.time.get_ticks() - model.countdown_start

        if elapsed < 1000:
            message = "3"
        elif elapsed < 2000:
            message = "2"
        elif elapsed < 3000:
            message = "1"
        elif elapsed < 4000:
            message = "GO !"
        else:
            return

        # Fond du compte à rebours
        overlay = pygame.Surface(
            (WINDOW_WIDTH, self.screen.get_height()),
            pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 100))
        self.screen.blit(overlay, (0, 0))

        # Texte central
        font = pygame.font.SysFont("Arial", 110, bold=True)
        text = font.render(message, True, COLOR_ACCENT)

        rect = text.get_rect(
            center=(
                WINDOW_WIDTH // 2,
                self.screen.get_height() // 2
            )
        )

        self.screen.blit(text, rect)
