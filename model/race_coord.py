
class RaceCoordinator:
    """
    Gere l'etat de la course :
    - Validation des checkpoints
    - Comptage des tours
    - Determination du vainqueur
    """

    def __init__(self, checkpoints, total_laps, player_ids=(1, 2)):

        # Nombre de tours necessaires pour gagner
        self.total_laps = total_laps

        # Checkpoints a franchir dans l'ordre
        self.checkpoints = sorted(
            checkpoints,
            key=lambda checkpoint: checkpoint.checkpoint_id
        )

        # Informations de chaque joueur
        self.players = {}

        for player_id in player_ids:
            self.players[player_id] = {
                "laps_completed": 0,
                "next_checkpoint": 0
            }

        # Aucun vainqueur au debut de la course
        self.winner = None

    def handle_block(self, player_id, block_type, block):
        """
        Traite le passage d'un joueur sur un bloc.

        Retourne le type d'evenement produit,
        ou None si le passage n'est pas valide.
        """

        if player_id not in self.players:
            return None

        if self.winner is not None:
            return None

        if block_type == "checkpoint":
            return self.validate_checkpoint(player_id, block)

        if block_type == "finish_line":
            return self.cross_finish_line(player_id)

        return None

    def validate_checkpoint(self, player_id, checkpoint):
        """
        Verifie si le checkpoint franchi est le prochain attendu.
        """

        player = self.players[player_id]

        index = player["next_checkpoint"]

        # Tous les checkpoints ont deja ete valides
        if index >= len(self.checkpoints):
            return None

        expected_checkpoint = self.checkpoints[index]

        # Verifie que le checkpoint est dans le bon ordre
        if checkpoint.checkpoint_id != expected_checkpoint.checkpoint_id:
            return None

        # Passe au checkpoint suivant
        player["next_checkpoint"] += 1

        return "checkpoint_validated"

    def cross_finish_line(self, player_id):
        """
        Valide un tour si tous les checkpoints ont ete franchis.
        """

        player = self.players[player_id]

        # Verifie que tous les checkpoints sont valides
        if player["next_checkpoint"] != len(self.checkpoints):
            return None

        # Ajoute un tour
        player["laps_completed"] += 1

        # Reinitialise les checkpoints pour le tour suivant
        player["next_checkpoint"] = 0

        # Verifie si le joueur a gagne
        if player["laps_completed"] >= self.total_laps:
            self.winner = player_id
            return "winner"

        return "lap_completed"

    def get_laps(self, player_id):
        """
        Retourne le nombre de tours effectues par un joueur.
        """
        return self.players[player_id]["laps_completed"]

    def get_next_checkpoint(self, player_id):
        """
        Retourne le prochain checkpoint a franchir.
        """
        index = self.players[player_id]["next_checkpoint"]

        if index >= len(self.checkpoints):
            return None

        return self.checkpoints[index]
