
import json
from pathlib import Path

from model.circuit import Circuit
from model.road_tile import RoadTile
from model.terrain_map import TILE_MAPPING

from model.grass import Grass
from model.road import Road
from model.soil import Soil
from model.ice import Ice
from model.water import Water
from model.void import Void
from model.wall import Wall

from model.blocks.Startpoint import StartingBlock
from model.blocks.checkpoint import Checkpoint
from model.blocks.FinishLine import FinishLine
from model.items.it_block import ItemBlock


# Chemin vers le dossier des circuits
PROJECT_DIR = Path(__file__).resolve().parent.parent
CIRCUIT_DIR = PROJECT_DIR / "circuit"


# Associe chaque type de terrain a sa classe Python
TERRAIN_CLASSES = {
    "grass": Grass,
    "road": Road,
    "soil": Soil,
    "ice": Ice,
    "water": Water,
    "void": Void,
    "wall": Wall
}


def create_terrain(code):
    """
    Cree un terrain a partir du code present dans le JSON.
    """

    if code not in TILE_MAPPING:
        raise ValueError(f"Code de terrain inconnu : {code}")

    terrain_info = TILE_MAPPING[code]
    terrain_type = terrain_info["terrain"]
    image_path = terrain_info.get("image")

    if terrain_type not in TERRAIN_CLASSES:
        raise ValueError(
            f"Classe Python non definie pour le terrain : {terrain_type}"
        )

    terrain = TERRAIN_CLASSES[terrain_type]()

    return terrain, image_path


def create_grid(json_grid):
    """
    Transforme la grille du JSON en grille d'objets RoadTile.
    """

    if not json_grid:
        raise ValueError("La grille du circuit est vide.")

    if not isinstance(json_grid, list):
        raise ValueError("La grille doit etre une liste.")

    if not all(isinstance(row, list) for row in json_grid):
        raise ValueError("Chaque ligne de la grille doit etre une liste.")

    cols = len(json_grid[0])

    if cols == 0:
        raise ValueError("La grille du circuit est vide.")

    for row in json_grid:
        if len(row) != cols:
            raise ValueError("La grille du circuit n'est pas rectangulaire.")

    grid = []

    for row_index, row in enumerate(json_grid):
        grid_row = []

        for col_index, code in enumerate(row):
            terrain, image_path = create_terrain(code)

            tile = RoadTile(
                col=col_index,
                row=row_index,
                terrain=terrain,
                image_path=image_path
            )

            grid_row.append(tile)

        grid.append(grid_row)

    return grid


def create_blocks(blocks_data):
    """
    Cree les blocs a partir des informations du JSON.
    """

    blocks_data = blocks_data or {}

    starting_blocks = []
    checkpoints = []
    finish_line = None
    item_blocks = []

    # Blocs de depart
    for block_data in blocks_data.get("starting_blocks", []):
        starting_block = StartingBlock(
            col=block_data["col"],
            row=block_data["row"],
            player_id=block_data["player"]
        )

        starting_blocks.append(starting_block)

    # Checkpoints
    for checkpoint_data in blocks_data.get("checkpoints", []):
        checkpoint = Checkpoint(
            col=checkpoint_data["col"],
            row=checkpoint_data["row"],
            checkpoint_id=checkpoint_data["id"]
        )

        checkpoints.append(checkpoint)

    # Ligne d'arrivee
    finish_data = blocks_data.get("finish_line")

    if finish_data is not None:
        finish_line = FinishLine(
            col=finish_data["col"],
            row=finish_data["row"]
        )

    # Blocs d'objets
    for item_data in blocks_data.get("item_blocks", []):
        item_block = ItemBlock(
            col=item_data["col"],
            row=item_data["row"]
        )

        item_blocks.append(item_block)

    return {
        "starting_blocks": starting_blocks,
        "checkpoints": checkpoints,
        "finish_line": finish_line,
        "item_blocks": item_blocks
    }


def load_circuit(json_path):
    """
    Charge un fichier JSON et construit un circuit.
    """

    json_path = Path(json_path)

    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    # Informations generales du circuit
    name = data["name"]
    level = data["level"]
    difficulty = data["difficulty"]
    laps = data["laps"]

    if type(laps) is not int or laps < 1:
        raise ValueError(
            "Le nombre de tours doit etre un entier positif."
        )

    # Couleur des cases vides
    void_color = data.get("void_color", [0, 0, 0])
    background_path = data.get("background")

    if (
        not isinstance(void_color, list)
        or len(void_color) != 3
        or any(
            type(value) is not int or not 0 <= value <= 255
            for value in void_color
        )
    ):
        raise ValueError(
            "void_color doit contenir trois entiers entre 0 et 255."
        )

    # Creation de la grille
    grid = create_grid(data["grid"])

    # Creation des blocs
    blocks = create_blocks(data.get("blocks", {}))

    # Creation du circuit
    circuit = Circuit(
        grid,
        blocks=blocks,
        void_color=void_color,
        background_path=background_path
    )

    return {
        "name": name,
        "level": level,
        "difficulty": difficulty,
        "laps": laps,
        "circuit": circuit
    }


def load_all_circuits():
    """
    Detecte et charge automatiquement tous les fichiers JSON
    presents dans le dossier circuit/.
    """

    circuits = []

    json_files = sorted(CIRCUIT_DIR.glob("*.json"))

    for json_path in json_files:
        try:
            circuit_data = load_circuit(json_path)
            circuits.append(circuit_data)

        except (ValueError, KeyError, json.JSONDecodeError, OSError) as error:
            print(f"Erreur dans {json_path.name} : {error}")

    return circuits
