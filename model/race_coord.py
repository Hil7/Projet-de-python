class RaceCoordinator:
    """Gère les points de contrôle, les tours et le vainqueur de la course."""

    def __init__(self, checkpoints, total_laps, player_ids=(1, 2)):
        """
        Initialise le coordinateur de course

        Args: checkpoints(list[Checkpoint]): Liste des points de contrôle du circuit.
              total_laps(int): Nombre de tours à compléter pour terminer la course.
              player_ids(tuple[int]): Identifiants des joueurs.

        """
        self.total_laps = total_laps
        self.checkpoints = sorted({checkpoint.checkpoint_id:checkpoint for checkpoint in checkpoints}.values(), key=lambda checkpoint: checkpoint.checkpoint_id)
        self.players = {
            player_id: {"laps_completed": 0, "next_checkpoint": 0, "validated_checkpoints": set()}
            for player_id in player_ids
        }
        self.winner = None

    def handle_block(self, player_id, block_type, block):
        """Traite le passage d un joueur sur un point de contrôle ou l arrivée.
        
        Arg: player_id(int): Identifiant du joueur qui a franchi le bloc.
             block_type(str): Type du bloc franchi ("checkpoint" ou "finish_line").
             block(Block): Instance du bloc franchi (Checkpoint ou FinishLine).
        """
        if player_id not in self.players or self.winner is not None:
            return None
        if block_type == "checkpoint":
            return self.validate_checkpoint(player_id, block)
        if block_type == "finish_line":
            return self.cross_finish_line(player_id)
        return None

    def validate_checkpoint(self, player_id, checkpoint):
        """Valide uniquement le prochain point de contrôle attendu.
        
        Arg: player_id(int): Identifiant du joueur qui a franchi le checkpoint.
             checkpoint(Checkpoint): Instance du checkpoint franchi.
        
        Sortie: str: "checkpoint_validated" si le checkpoint est validé, None sinon.
        """
        player = self.players[player_id]
        index = player["next_checkpoint"]
        if index >= len(self.checkpoints):
            return None
        expected = self.checkpoints[index]
        if checkpoint.checkpoint_id != expected.checkpoint_id:
            return None
        player["next_checkpoint"] += 1
        player["validated_checkpoints"].add(checkpoint.checkpoint_id)
        return "checkpoint_validated"

    def cross_finish_line(self, player_id):
        """Valide un tour si tous les points de contrôle ont été franchis.
        
        Arg: player_id(int): Identifiant du joueur qui a franchi la ligne d'arrivée.
        Sortie: str: "lap_completed" si un tour est validé, "winner" si le joueur a gagné, None sinon.
        """
        player = self.players[player_id]
        if player["next_checkpoint"] != len(self.checkpoints):
            return None
        player["laps_completed"] += 1
        player["next_checkpoint"] = 0
        player["validated_checkpoints"].clear()
        if player["laps_completed"] >= self.total_laps:
            self.winner = player_id
            return "winner"
        return "lap_completed"

    def get_laps(self, player_id):
        """Retourne le nombre de tours terminés par un joueur.
        
        Arg: player_id(int): Identifiant du joueur dont on veut connaître le nombre de tours terminés.
        Sortie: int: Nombre de tours terminés par le joueur.
        """
        return self.players[player_id]["laps_completed"]

    def get_next_checkpoint(self, player_id):
        """Retourne le prochain point de contrôle attendu, s il en reste."
        Arg: player_id(int): Identifiant du joueur dont on veut connaître le prochain point de contrôle.
        Sortie: Checkpoint: Prochain point de contrôle attendu ou None si tous les points
        """
        index = self.players[player_id]["next_checkpoint"]
        if index >= len(self.checkpoints):
            return None
        return self.checkpoints[index]

    def is_checkpoint_visible(self, checkpoint):
        """Le checkpoint reste visible tant qu'un joueur ne l'a pas validé.
        
        Arg: checkpoint(Checkpoint): Instance du checkpoint dont on veut vérifier la visibilité.
        Sortie: bool: True si le checkpoint est visible, False sinon.
        """
        return any(
            checkpoint.checkpoint_id not in player["validated_checkpoints"]
            for player in self.players.values()
        )
