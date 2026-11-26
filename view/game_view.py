import pygame
from pathlib import Path

from constants import (
    WINDOW_WIDTH, TILE_SIZE, CAR_WIDTH, CAR_HEIGHT,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT,
    COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)

from model.game_model import GameModel
from model.car_spec import CAR_SPECS, CarSpec
from model.void import Void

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

        # Taille des blocs d'objets et des objets poses.
        self.block_size = 40

        # Taille des elements principaux du circuit.
        self.marker_size = 50

        # Racine du projet pour retrouver les images quel que soit
        # le dossier depuis lequel le jeu est lance.
        self.project_dir = Path(__file__).resolve().parent.parent

        # Dictionnaire qui stocke les images des terrains deja chargees
        self.terrain_images = {}
        self.background_images = {}

        # Images des decors et obstacles, chargees une seule fois
        self.decor_images = {}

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

        self.car_previews = {}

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
        if not image_path:
            surface = pygame.Surface((TILE_SIZE, TILE_SIZE))
            surface.fill((0, 0, 0))
            return surface

        full_path = Path(image_path)
        if not full_path.is_absolute():
            full_path = self.project_dir / full_path
        cache_key = str(full_path.resolve())

        if cache_key not in self.terrain_images:
            try:
                image = pygame.image.load(str(full_path)).convert_alpha()
            except (pygame.error, FileNotFoundError) as error:
                print(f"Impossible de charger le terrain {full_path} : {error}")
                image = pygame.Surface((TILE_SIZE, TILE_SIZE))
                image.fill((80, 80, 80))
            image = pygame.transform.smoothscale(image, (TILE_SIZE, TILE_SIZE))
            self.terrain_images[cache_key] = image

        return self.terrain_images[cache_key]

    def draw(self, model: GameModel) -> None:
        self.screen.fill(COLOR_BG)

        if model.state == GameState.MENU:
            self._draw_menu(model)

        elif model.state == GameState.TRACK_SELECTION:
            self._draw_track_selection(model)

        elif model.state == GameState.NAME_ENTRY:
            self._draw_name_entry(model)

        elif model.state == GameState.CAR_SELECTION:
            self._draw_car_selection(model)

        elif model.state == GameState.COUNTDOWN:
            self._draw_racing(model)
            self._draw_countdown(model)

        elif model.state == GameState.RACING:
            self._draw_racing(model)

        elif model.state == GameState.ROUND_RESULT:
            self._draw_round_result(model)

        elif model.state == GameState.FINISHED:
            self._draw_final_result(model)

        elif model.state == GameState.EXIT_SCORE:
            self._draw_session_result(model)

        pygame.display.flip()


    def _draw_menu(self, model: GameModel) -> None:
        """
        Dessine le menu principal.
        """

        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render("Jeu de course 2D", True, COLOR_ACCENT)

        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        options = [("JOUER (Enter)", GameState.TRACK_SELECTION), ("QUITTER (Escape)", None)]

        for i, (label, _) in enumerate(options):

            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)

            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)

            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, rect, 2, border_radius=8)

            text_surf = self.font.render(label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)

            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_racing(self, model: GameModel) -> None:
        """
        Dessine le circuit, les blocs, les objets et les deux voitures.
        """

        if model.circuit is None:
            return

        # Affichage du fond PNG si le circuit en possede un.
        # La grille n'est pas dessinee dans ce cas, mais reste chargee
        # et utilisee par le modele pour les terrains et la physique.
        background_path = model.circuit.background_path

        if background_path:
            if background_path not in self.background_images:
                full_path = self.project_dir / background_path
                try:
                    image = pygame.image.load(str(full_path)).convert_alpha()
                    image = pygame.transform.smoothscale(image, (model.circuit.pixel_width(), model.circuit.pixel_height()))
                    self.background_images[background_path] = image
                except (pygame.error, FileNotFoundError):
                    print(f"Impossible de charger le fond : {full_path}")
                    background_path = None

            if background_path:
                self.screen.blit(self.background_images[background_path], (0, 0))

        # Sans PNG, on conserve l'affichage classique des tiles.
        if not background_path:
            for row_idx, row in enumerate(model.circuit.grid):
                for col_idx, tile in enumerate(row):
                    x = col_idx * TILE_SIZE
                    y = row_idx * TILE_SIZE

                    if isinstance(tile.get_terrain(), Void):
                        pygame.draw.rect(self.screen, model.circuit.void_color, (x, y, TILE_SIZE, TILE_SIZE))
                    else:
                        image = self._get_tile_image(tile)
                        self.screen.blit(image, (x, y))

        # Affiche les decors et obstacles au-dessus des terrains.
        self._draw_decorations(model)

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
            # Les effets sont dessines autour de la voiture pour etre visibles
            # meme lorsque le petit panneau HUD est difficile a regarder.
            if car.invulnerable_timer > 0:
                pygame.draw.circle(self.screen, (255, 220, 40), (int(car.x), int(car.y)), 34, 3)
            elif car.boost_timer > 0:
                pygame.draw.circle(self.screen, (70, 220, 255), (int(car.x), int(car.y)), 36, 3)
            elif car.slow_timer > 0:
                pygame.draw.circle(self.screen, (255, 120, 35), (int(car.x), int(car.y)), 32, 2)
            elif car.stopped_timer > 0:
                pygame.draw.circle(self.screen, (255, 60, 60), (int(car.x), int(car.y)), 34, 3)

            sprite, rect = car.get_rotated_sprite()
            self.screen.blit(sprite, rect)

        if model.collision_debug:
            self._draw_collision_debug(model)

        # Affichage des objets detenus par les joueurs
        self._draw_item_hud(model)

        # Progression, messages et commandes propres a chaque joueur
        self._draw_player_progress(model)

        # Affichage des effets actifs des deux voitures
        self._draw_active_effects(model)


    def _draw_collision_debug(self, model: GameModel) -> None:
        """Dessine les hitboxes : rouge pour les obstacles, vert pour les voitures."""
        for obstacle in model.circuit.obstacles:
            if obstacle.collision_type == "circle":
                cx, cy, radius = obstacle.get_collision_circle(TILE_SIZE)
                pygame.draw.circle(self.screen, (255, 40, 40), (cx, cy), radius, 2)
            else:
                pygame.draw.rect(self.screen, (255, 40, 40), obstacle.get_collision_rect(TILE_SIZE), 2)

        for car in model.cars:
            _, rect = car.get_rotated_sprite()
            pygame.draw.rect(self.screen, (40, 255, 80), rect, 2)

    def _draw_decorations(self, model: GameModel) -> None:
        """Affiche les decors visuels et les obstacles du circuit."""
        for decor in getattr(model.circuit, "decorations", []):
            if not getattr(decor, "visible", True):
                continue

            image_path = decor.image_path

            if image_path not in self.decor_images:
                try:
                    full_image_path = self.project_dir / image_path
                    image = pygame.image.load(str(full_image_path)).convert_alpha()
                    image = pygame.transform.smoothscale(image, (decor.width, decor.height))
                    self.decor_images[image_path] = image
                except (pygame.error, FileNotFoundError):
                    print(f"Impossible de charger le decor : {image_path}")
                    continue

            x, y = decor.pixel_position(TILE_SIZE)

            # Rapproche les murs des bords de la route.
            if decor.name == "Wall_h_result":
                offsets_y = {0: 9, 3: -8, 7: 9, 10: -8}
                y += offsets_y.get(decor.row, 0)

            elif decor.name == "Wall_V_result":
                offsets_x = {2: 23, 5: -23, 10: 23, 13: -23}
                x += offsets_x.get(decor.col, 0)

            self.screen.blit(self.decor_images[image_path], (x, y))


    def _draw_starting_blocks(self, model: GameModel) -> None:
        """Affiche les positions de depart des joueurs."""

        size = self.marker_size

        for block in model.circuit.starting_blocks:

            x = block.col * TILE_SIZE + (TILE_SIZE - size) // 2
            y = block.row * TILE_SIZE + (TILE_SIZE - size) // 2

            rect = pygame.Rect(x, y, size, size)

            color = (50, 120, 255) if block.player_id == 1 else (255, 70, 70)

            pygame.draw.rect(self.screen, color, rect, border_radius=3)

            text = pygame.font.SysFont("Arial", 10, bold=True).render(str(block.player_id), True, (255, 255, 255))

            self.screen.blit(text, text.get_rect(center=rect.center))

    def _draw_checkpoints(self, model: GameModel) -> None:
        """Affiche les drapeaux des checkpoints avec un mat plus haut."""

        flag_width = self.marker_size
        flag_height = 30
        pole_height = 75
        coordinator = model.race_coordinator

        for checkpoint in model.circuit.checkpoints:

            if coordinator is not None:
                if not coordinator.is_checkpoint_visible(checkpoint):
                    continue

            center_x = checkpoint.col * TILE_SIZE + TILE_SIZE // 2
            center_y = checkpoint.row * TILE_SIZE + TILE_SIZE // 2

            pole_x = center_x - flag_width // 2
            pole_top = center_y - pole_height // 2

            pygame.draw.line(self.screen, (35, 35, 35), (pole_x, pole_top), (pole_x, pole_top + pole_height), 3)

            points = [
                (pole_x, pole_top),
                (pole_x + flag_width, pole_top),
                (pole_x + flag_width - 2, pole_top + flag_height),
                (pole_x, pole_top + flag_height)
            ]

            pygame.draw.polygon(self.screen, (255, 210, 0), points)

            text = pygame.font.SysFont("Arial", 10, bold=True).render(str(checkpoint.checkpoint_id), True, (30, 30, 30))

            self.screen.blit(text, text.get_rect(center=(pole_x + flag_width // 2, pole_top + flag_height // 2)))

    def _draw_boosts(self, model: GameModel) -> None:
        """Affiche les boosts en 50 x 50 pixels."""

        original_image = self.item_images.get("boost")

        if original_image is None:
            return

        size = self.marker_size

        image = pygame.transform.smoothscale(original_image, (size, size))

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

            rect = pygame.Rect(center_x - size // 2, center_y - size // 2, size, size)

            pygame.draw.rect(self.screen, (255, 170, 0), rect, border_radius=3)
            pygame.draw.rect(self.screen, (255, 230, 80), rect, 1, border_radius=3)

            text = pygame.font.SysFont("Arial", 14, bold=True).render("?", True, (255, 255, 255))

            self.screen.blit(text, text.get_rect(center=rect.center))

    def _draw_placed_items(self, model: GameModel) -> None:
        """Affiche les objets poses sur le circuit en petite taille."""

        # Les objets au sol sont plus grands que les blocs d'inventaire
        # pour etre reperables pendant la conduite.
        size = 48

        for item in getattr(model, "placed_items", []):

            item_type = item.item_type.lower()

            if item_type == "explosion":
                progress = 1 - (item.timer / 18)
                radius = int(12 + progress * 58)
                pygame.draw.circle(self.screen, (255, 95, 25), (int(item.x), int(item.y)), radius, 5)
                pygame.draw.circle(self.screen, (255, 220, 80), (int(item.x), int(item.y)), max(4, radius // 2), 3)
                continue

            original_image = self.item_images.get(item_type)

            if original_image is None:
                continue

            image = pygame.transform.smoothscale(original_image, (size, size))

            rect = image.get_rect(center=(int(item.x), int(item.y)))

            self.screen.blit(image, rect)

            # Petit contour lumineux pour distinguer les objets du decor.
            if item_type == "banane":
                pygame.draw.circle(self.screen, (255, 220, 40), rect.center, size // 2 + 3, 2)
            elif item_type == "bombe":
                pygame.draw.circle(self.screen, (255, 75, 45), rect.center, size // 2 + 4, 2)
                # Le nombre indique le temps restant avant l'explosion.
                seconds = max(0, item.timer) / 60
                countdown = self.small_font.render(f"{seconds:.1f}", True, (255, 245, 220))
                countdown_rect = countdown.get_rect(center=(rect.centerx, rect.top - 9))
                self.screen.blit(countdown, countdown_rect)
            elif item_type == "carapace_bleue":
                pygame.draw.circle(self.screen, (70, 170, 255), rect.center, size // 2 + 4, 2)

    def _draw_transparent_panel(self, rect: pygame.Rect, border_color, alpha: int = 155, border_width: int = 2, radius: int = 8) -> None:
        """Dessine un panneau semi-transparent qui laisse voir le terrain."""
        panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(panel, (*COLOR_PANEL[:3], alpha), panel.get_rect(), border_radius=radius)
        pygame.draw.rect(panel, (*border_color[:3], 220), panel.get_rect(), border_width, border_radius=radius)
        self.screen.blit(panel, rect.topleft)

    def _draw_item_hud(self, model: GameModel) -> None:
        """Affiche l'objet et la touche d'utilisation de chaque joueur."""

        held_items = getattr(model, "held_items", {})

        for player_id in [1, 2]:

            panel_width = 170
            panel_height = 108
            x = WINDOW_WIDTH - panel_width - 10 if player_id == 1 else 10

            rect = pygame.Rect(x, 10, panel_width, panel_height)

            color = (50, 120, 255) if player_id == 1 else (180, 55, 55)
            self._draw_transparent_panel(rect, color, alpha=145)

            title = self.small_font.render(f"JOUEUR {player_id}", True, COLOR_TEXT)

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

            instruction = self.small_font.render(f"{key} : utiliser l'effet", True, COLOR_TEXT)
            recovery_key = "R" if player_id == 1 else "Backspace"
            recovery = self.small_font.render(f"{recovery_key} : debloquer", True, (255, 220, 90))

            self.screen.blit(instruction, (rect.x + 8, rect.y + 61))
            self.screen.blit(recovery, (rect.x + 8, rect.y + 83))

    def _draw_finish_line(self, model: GameModel) -> None:
        """Affiche un petit drapeau a damier."""

        finish_line = model.circuit.finish_line

        if finish_line is None:
            return

        center_x = finish_line.col * TILE_SIZE + TILE_SIZE // 2
        center_y = finish_line.row * TILE_SIZE + TILE_SIZE // 2

        pole_x = center_x - 25
        pole_top = center_y - 42
        pole_bottom = center_y + 42

        pygame.draw.line(self.screen, (0, 0, 0), (pole_x, pole_top), (pole_x, pole_bottom), 2)

        # Drapeau a damier de 50 x 30 pixels, fixe en haut du mat.
        square_size = 10

        for row in range(3):
            for col in range(5):
                color = ((255, 255, 255) if (row + col) % 2 == 0 else (0, 0, 0))
                rect = pygame.Rect(pole_x + col * square_size, pole_top + row * square_size, square_size, square_size)
                pygame.draw.rect(self.screen, color, rect)
    

    def _draw_player_progress(self, model: GameModel) -> None:
        """Affiche le prochain checkpoint de chaque joueur."""
        coordinator = model.race_coordinator
        if coordinator is None:
            return

        for player_id in [1, 2]:
            width = 180
            height = 48

            x = WINDOW_WIDTH - width - 10 if player_id == 1 else 10
            y = 125

            color = (50, 120, 255) if player_id == 1 else (210, 65, 65)

            rect = pygame.Rect(x, y, width, height)

            # Panneau plus transparent et contour plus discret.
            self._draw_transparent_panel(rect,color,alpha=95,border_width=1,radius=7)

            # Affichage du prochain checkpoint.
            next_checkpoint = coordinator.get_next_checkpoint(player_id)

            if next_checkpoint is None:
                checkpoint_label = "Checkpoint : termine"
            else:
                checkpoint_label = f"Prochain : CP {next_checkpoint.checkpoint_id}"

            cp_text = self.small_font.render(checkpoint_label,True,COLOR_ACCENT)

            self.screen.blit(cp_text, (x + 10, y + 14))

            # Affichage facultatif du dernier message.
            message = model.player_messages.get(player_id, "")

            if message:
                message_text = self.small_font.render(message,True, (120, 255, 150))
                # Le message n'est pas affiché dans ce petit panneau
                # pour éviter de cacher le circuit.


    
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


    def _get_car_preview(self, spec: CarSpec) -> pygame.Surface:
        """
        Charge (une seule fois) l'image agrandie d'une voiture.
        """
        #elle est appélée par _draw_car_selection pour afficher les voitures dans le menu de sélection
        if spec.image_path not in self.car_previews:
            image_path = Path(spec.image_path)
            if not image_path.is_absolute():
                image_path = self.project_dir / image_path
            image = pygame.image.load(str(image_path)).convert_alpha()
            self.car_previews[spec.image_path] = pygame.transform.smoothscale(
                image, (CAR_WIDTH * 3, CAR_HEIGHT * 3)
            )
        return self.car_previews[spec.image_path]

    def _draw_stat_bar(self, label: str, ratio: float, x: int, y: int, width: int = 200) -> None:
        """
        Dessine une barre de caracteristique (ratio entre 0 et 1).
        """
        # elle est appélée par _draw_car_selection pour afficher les barres de stats des voitures dans le menu de sélection
        text = self.small_font.render(label, True, COLOR_TEXT)
        self.screen.blit(text, (x, y))

        bar = pygame.Rect(x + 150, y + 4, width, 12)
        pygame.draw.rect(self.screen, COLOR_BG, bar, border_radius=6)

        filled = pygame.Rect(bar.x, bar.y, int(width * ratio), bar.height)
        pygame.draw.rect(self.screen, COLOR_ACCENT, filled, border_radius=6)

    def _draw_car_selection(self, model: GameModel) -> None:
        """
        Affiche le choix de voiture des deux joueurs.
        """

        cx = WINDOW_WIDTH // 2

        title = self.title_font.render(
            "Choisissez votre voiture",
            True,
            COLOR_ACCENT
        )
        self.screen.blit(title, title.get_rect(center=(cx, 55)))

        # Valeurs de reference pour normaliser les barres
        max_acc = max(s.acceleration for s in CAR_SPECS)
        max_hdl = max(s.handling for s in CAR_SPECS)
        min_drag = min(s.drag for s in CAR_SPECS)

        controls = {
            1: f"{model.player_names[1]}  (fleches gauche/droite)",
            2: f"{model.player_names[2]}  (Q / D)"
        }

        panel_w, panel_h = 440, 540

        for player_id in (1, 2):

            index = model.car_choices[player_id]
            spec = CAR_SPECS[index]

            x = 60 if player_id == 1 else WINDOW_WIDTH - 60 - panel_w
            panel = pygame.Rect(x, 100, panel_w, panel_h)

            pygame.draw.rect(
                self.screen, COLOR_PANEL, panel, border_radius=12
            )
            pygame.draw.rect(
                self.screen, COLOR_ACCENT, panel, 2, border_radius=12
            )

            header = self.font.render(
                controls[player_id], True, COLOR_ACCENT
            )
            self.screen.blit(
                header, header.get_rect(center=(panel.centerx, panel.y + 35))
            )

            preview = self._get_car_preview(spec)
            self.screen.blit(
                preview, preview.get_rect(center=(panel.centerx, panel.y + 160))
            )

            name = self.title_font.render(
                f"<  {spec.name}  >", True, COLOR_TEXT
            )
            self.screen.blit(
                name, name.get_rect(center=(panel.centerx, panel.y + 290))
            )

            counter = self.small_font.render(
                f"{index + 1} / {len(CAR_SPECS)}", True, COLOR_TEXT
            )
            self.screen.blit(
                counter, counter.get_rect(center=(panel.centerx, panel.y + 325))
            )

            stats = [
                ("Acceleration", spec.acceleration / max_acc),
                ("Maniabilite", spec.handling / max_hdl),
                ("Aerodynamisme", min_drag / spec.drag),
            ]

            for i, (label, ratio) in enumerate(stats):
                self._draw_stat_bar(
                    label, ratio, panel.x + 40, panel.y + 370 + i * 40
                )

            speed = self.small_font.render(
                f"Vitesse max approx. : {spec.top_speed():.1f}",
                True,
                COLOR_TEXT
            )
            self.screen.blit(speed, (panel.x + 40, panel.y + 495))

        hint = self.small_font.render(
            "Entree : lancer la course   |   Echap : retour",
            True,
            COLOR_TEXT
        )
        self.screen.blit(
            hint, hint.get_rect(center=(cx, self.screen.get_height() - 40))
        )

    def _draw_track_selection(self, model: GameModel) -> None:
        """Affiche les circuits dans une grille de cinq colonnes et quatre rangees."""
        cx = WINDOW_WIDTH // 2
        screen_height = self.screen.get_height()

        title = self.title_font.render("Choisissez votre circuit", True, COLOR_ACCENT)
        self.screen.blit(title, title.get_rect(center=(cx, 48)))

        if not model.tracks:
            text = self.font.render("Aucun circuit disponible", True, COLOR_TEXT)
            self.screen.blit(text, text.get_rect(center=(cx, 200)))
            return

        columns = 5
        card_width = 184
        card_height = 76
        horizontal_gap = 10
        vertical_gap = 10
        total_width = columns * card_width + (columns - 1) * horizontal_gap
        start_x = (WINDOW_WIDTH - total_width) // 2
        start_y = 91

        for i, track_data in enumerate(model.tracks):
            row = i // columns
            column = i % columns
            x = start_x + column * (card_width + horizontal_gap)
            y = start_y + row * (card_height + vertical_gap)
            rect = pygame.Rect(x, y, card_width, card_height)
            selected = i == model.selected_track

            background = (70, 70, 100) if selected else COLOR_PANEL
            border = COLOR_ACCENT if selected else COLOR_PANEL_BORDER
            text_color = COLOR_ACCENT if selected else COLOR_TEXT

            pygame.draw.rect(self.screen, background, rect, border_radius=9)
            pygame.draw.rect(self.screen, border, rect, 3 if selected else 2, border_radius=9)

            name = track_data["name"]
            if len(name) > 19:
                name = name[:17] + ".."
            name_surface = self.small_font.render(name, True, text_color)
            self.screen.blit(name_surface, name_surface.get_rect(center=(rect.centerx, y + 25)))

            detail = f"Niveau {track_data.get('level', '?')} - {track_data.get('difficulty', '')}"
            if len(detail) > 25:
                detail = detail[:23] + ".."
            detail_surface = pygame.font.SysFont("Arial", 13).render(detail, True, COLOR_TEXT)
            self.screen.blit(detail_surface, detail_surface.get_rect(center=(rect.centerx, y + 54)))

        # Panneau des commandes conserve en bas de l'ecran.
        panel_height = 205
        panel_y = screen_height - panel_height - 10
        panel = pygame.Rect(15, panel_y, WINDOW_WIDTH - 30, panel_height)
        pygame.draw.rect(self.screen, COLOR_PANEL, panel, border_radius=10)
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, panel, 2, border_radius=10)

        controls_title = self.font.render("COMMANDES DES JOUEURS", True, COLOR_ACCENT)
        self.screen.blit(controls_title, controls_title.get_rect(center=(cx, panel_y + 19)))

        player1_controls = [
            "JOUEUR 1", "Fleche haut : accelerer", "Fleche bas : reculer",
            "Fleches gauche/droite : tourner", "Ctrl droit : freiner", "M : utiliser un objet",
            "Backspace : débloquer", "Shift droit : déraper"
        ]
        player2_controls = [
            "JOUEUR 2", "Z : accelerer", "S : reculer", "Q / D : tourner",
            "Ctrl gauche : freiner", "F : utiliser un objet", "R : débloquer",
            "Shift gauche : déraper"
        ]

        # Les commandes sont espacees de 19 pixels pour rester lisibles.
        for player_index, controls in enumerate([player1_controls, player2_controls]):
            x = WINDOW_WIDTH // 2 * player_index + 25
            for j, instruction in enumerate(controls):
                color = COLOR_ACCENT if j == 0 else COLOR_TEXT
                text = self.small_font.render(instruction, True, color)
                self.screen.blit(text, (x, panel_y + 40 + j * 19))

        footer = self.small_font.render("Fleches : choisir | Entree : jouer | Echap : retour", True, COLOR_ACCENT)
        self.screen.blit(footer, footer.get_rect(center=(cx, panel_y - 12)))

    
    def _draw_name_entry(self, model: GameModel) -> None:
        """Affiche la saisie des noms des deux joueurs."""
        cx = WINDOW_WIDTH // 2
        title = self.title_font.render("Entrez vos noms", True, COLOR_ACCENT)
        self.screen.blit(title, title.get_rect(center=(cx, 125)))

        instructions = ["Tab : changer de joueur | Retour arriere : effacer | Entree : Validation du nom"]
        
        for i, line in enumerate(instructions):
            surface = self.small_font.render(line, True, COLOR_TEXT)
            self.screen.blit(surface, surface.get_rect(center=(cx, 205 + i * 34)))

        for player_id, y in ((1, 350), (2, 455)):
            active = model.active_name_player == player_id
            rect = pygame.Rect(cx - 260, y, 520, 68)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=10)
            pygame.draw.rect(self.screen, COLOR_ACCENT if active else COLOR_PANEL_BORDER,
                             rect, 3 if active else 2, border_radius=10)
            label = f"JOUEUR {player_id} : {model.player_names[player_id]}"
            if active:
                label += "_"
            text = self.font.render(label, True, COLOR_TEXT)
            self.screen.blit(text, text.get_rect(center=rect.center))

        footer = self.small_font.render("Entree apres le nom du joueur 2 : continuer vers le choix des voitures", True, COLOR_ACCENT)
        self.screen.blit(footer, footer.get_rect(center=(cx, 620)))

    def _draw_session_result(self, model: GameModel) -> None:
        """Affiche le classement cumule de toute la session avant fermeture."""
        self._draw_result_background()
        panel = pygame.Rect(WINDOW_WIDTH // 2 - 360, 175, 720, 420)
        pygame.draw.rect(self.screen, (25, 35, 55), panel, border_radius=20)
        pygame.draw.rect(self.screen, COLOR_ACCENT, panel, 4, border_radius=20)

        title = pygame.font.SysFont("Arial", 46, bold=True).render("SCORE FINAL DE LA SESSION", True, COLOR_ACCENT)
        self.screen.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, 235)))

        p1 = f"{model.player_names[1]} : {model.total_scores[1]} victoire(s)"
        p2 = f"{model.player_names[2]} : {model.total_scores[2]} victoire(s)"
        for text, y in ((p1, 335), (p2, 405)):
            surface = self.font.render(text, True, COLOR_TEXT)
            self.screen.blit(surface, surface.get_rect(center=(WINDOW_WIDTH // 2, y)))

        if model.total_scores[1] > model.total_scores[2]:
            result = f"VAINQUEUR : {model.player_names[1]}"
        elif model.total_scores[2] > model.total_scores[1]:
            result = f"VAINQUEUR : {model.player_names[2]}"
        else:
            result = "EGALITE !"
        winner = pygame.font.SysFont("Arial", 38, bold=True).render(result, True, COLOR_ACCENT)
        self.screen.blit(winner, winner.get_rect(center=(WINDOW_WIDTH // 2, 495)))

        instruction = self.small_font.render("Appuyez sur Echap ou Entree pour fermer le jeu", True, COLOR_TEXT)
        self.screen.blit(instruction, instruction.get_rect(center=(WINDOW_WIDTH // 2, 550)))

    def _draw_round_result(self, model: GameModel) -> None:
        """Affiche le vainqueur de la manche sur un ecran central."""
        self._draw_result_background()
        winner = model.round_winner
        panel = pygame.Rect(WINDOW_WIDTH // 2 - 330, 230, 660, 300)
        pygame.draw.rect(self.screen, (25, 35, 55), panel, border_radius=20)
        pygame.draw.rect(self.screen, COLOR_ACCENT, panel, 4, border_radius=20)

        title = pygame.font.SysFont("Arial", 48, bold=True).render(f"JOUEUR {winner} REMPORTE LE TOUR {model.round_number}", True, COLOR_ACCENT)
        score = pygame.font.SysFont("Arial", 38, bold=True).render(f"{model.round_scores[1]} - {model.round_scores[2]}", True, COLOR_TEXT)
        wait = self.font.render("Prochain tour dans quelques secondes...", True, COLOR_TEXT)
        self.screen.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, 315)))
        self.screen.blit(score, score.get_rect(center=(WINDOW_WIDTH // 2, 395)))
        self.screen.blit(wait, wait.get_rect(center=(WINDOW_WIDTH // 2, 465)))

    def _draw_final_result(self, model: GameModel) -> None:
        """Affiche le gagnant definitif du match."""
        self._draw_result_background()
        panel = pygame.Rect(WINDOW_WIDTH // 2 - 300, 220, 600, 320)
        pygame.draw.rect(self.screen, (25, 35, 55), panel, border_radius=20)
        pygame.draw.rect(self.screen, COLOR_ACCENT, panel, 4, border_radius=20)

        title = pygame.font.SysFont("Arial", 58, bold=True).render("VICTOIRE FINALE !", True, COLOR_ACCENT)
        winner = pygame.font.SysFont("Arial", 54, bold=True).render(f"JOUEUR {model.match_winner}", True, COLOR_TEXT)
        score = self.font.render(f"Score final : {model.round_scores[1]} - {model.round_scores[2]}", True, COLOR_TEXT)
        instruction = self.small_font.render("Entree : rejouer | Echap : retour au menu", True, COLOR_ACCENT)
        self.screen.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, 300)))
        self.screen.blit(winner, winner.get_rect(center=(WINDOW_WIDTH // 2, 390)))
        self.screen.blit(score, score.get_rect(center=(WINDOW_WIDTH // 2, 455)))
        self.screen.blit(instruction, instruction.get_rect(center=(WINDOW_WIDTH // 2, 505)))

    def _draw_result_background(self) -> None:
        overlay = pygame.Surface((WINDOW_WIDTH, self.screen.get_height()), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        self.screen.blit(overlay, (0, 0))

    def _draw_active_effects(self, model: GameModel) -> None:
        """
        Affiche les effets actifs des deux joueurs
        avec leur duree restante.
        """

        for player_id, car in enumerate(model.cars, start=1):

            effects = car.get_active_effects()

            x = WINDOW_WIDTH - 200 if player_id == 1 else 10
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

        # Fond légèrement transparent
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
