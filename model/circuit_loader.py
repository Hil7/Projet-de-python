"""Chargement et validation des circuits décrits en JSON."""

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
from model.blocks.starting_block import StartingBlock
from model.blocks.checkpoint import Checkpoint
from model.blocks.finish_line import FinishLine
from model.items.it_block import ItemBlock

PROJECT_DIR = Path(__file__).resolve().parent.parent
CIRCUIT_DIR = PROJECT_DIR / "circuit"

TERRAIN_CLASSES = {
    "grass": Grass,
    "road": Road,
    "soil": Soil,
    "ice": Ice,
    "water": Water,
    "void": Void,
    "wall": Wall,
}


def create_terrain(code: str):
    """Crée un terrain à partir de son code dans le fichier JSON.
       
    Args: code(str): Code du terrain dans le fichier JSON.

    Sortie: tuple[Terrain, str]: Instance de la classe de terrain correspondante et chemin de l'image associée

    Raise; ValueError: Si le code de terrain est inconnu ou si la classe Python correspondante n'est pas définie.
    
    """
    if code not in TILE_MAPPING:
        raise ValueError(f"Code de terrain inconnu : {code}")

    terrain_info = TILE_MAPPING[code]
    terrain_type = terrain_info["terrain"]
    if terrain_type not in TERRAIN_CLASSES:
        raise ValueError(f"Classe Python non définie pour le terrain : {terrain_type}")

    return TERRAIN_CLASSES[terrain_type](), terrain_info.get("image")


def create_grid(json_grid: list):
    """Transforme la grille JSON en grille d'objets RoadTile.
    
    Args: json_grid(list): Grille du circuit sous forme de liste de listes de codes de terrain.
    
    Sortie: list[list[RoadTile]]: Grille du circuit sous forme de liste de listes d'objets RoadTile.
    """
    if not isinstance(json_grid, list) or not json_grid:
        raise ValueError("La grille du circuit doit être une liste non vide.")
    if not all(isinstance(row, list) for row in json_grid):
        raise ValueError("Chaque ligne de la grille doit être une liste.")

    cols = len(json_grid[0])
    if cols == 0:
        raise ValueError("La grille du circuit est vide.")
    if any(len(row) != cols for row in json_grid):
        raise ValueError("La grille du circuit n'est pas rectangulaire.")

    grid = []
    for row_index, row in enumerate(json_grid):
        grid_row = []
        for col_index, code in enumerate(row):
            terrain, image_path = create_terrain(code)
            grid_row.append(RoadTile(col=col_index, row=row_index, terrain=terrain, image_path=image_path))
        grid.append(grid_row)
    return grid


def create_blocks(blocks_data: dict):
    """Crée les blocs de départ, checkpoints, arrivée et objets du circuit.
    
    Args: blocks_data(dict): Dictionnaire contenant les données des blocs du circuit.

    Sortie: dict: Dictionnaire contenant les listes de blocs de départ, checkpoints, arrivée et objets.
    """
    blocks_data = blocks_data or {}
    starting_blocks = [
        StartingBlock(col=data["col"], row=data["row"], player_id=data["player"], angle=data.get("angle", 0))
        for data in blocks_data.get("starting_blocks", [])
    ]
    checkpoints = [
        Checkpoint(col=data["col"], row=data["row"], checkpoint_id=data["id"])
        for data in blocks_data.get("checkpoints", [])
    ]

    # Les anciens circuits utilisent un dictionnaire pour l'arrivée ; les plus
    # récents utilisent une liste de cases formant une ligne d'arrivée.
    finish_data = blocks_data.get("finish_line") or []
    if isinstance(finish_data, dict):
        finish_data = [finish_data]
    finish_line = [FinishLine(col=data["col"], row=data["row"]) for data in finish_data]

    item_blocks = [ItemBlock(col=data["col"], row=data["row"]) for data in blocks_data.get("item_blocks", [])]
    return {
        "starting_blocks": starting_blocks,
        "checkpoints": checkpoints,
        "finish_line": finish_line,
        "item_blocks": item_blocks,
    }


def load_circuit(json_path: Path) -> dict:
    """Charge un fichier JSON et construit le circuit correspondant.
    
    Args: json_path(Path): Chemin vers le fichier JSON du circuit

    Sortie: dict: Dictionnaire contenant les informations du circuit et l'objet Circuit

    Raises: ValueError: Si le fichier JSON est mal formé ou si les données sont invalides
            KeyError: Si une information obligatoire est absente du JSON
            json.JSONDecodeError: Si le fichier JSON ne contient pas un JSON valide
            OSError: Si le fichier JSON ne peut pas être ouvert
    """
    json_path = Path(json_path)
    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    name = data["name"]
    level = data["level"]
    difficulty = data["difficulty"]
    laps = data["laps"]
    if type(laps) is not int or laps < 1:
        raise ValueError("Le nombre de tours doit être un entier positif.")

    void_color = data.get("void_color", [0, 0, 0])
    if (
        not isinstance(void_color, list)
        or len(void_color) != 3
        or any(type(value) is not int or not 0 <= value <= 255 for value in void_color)
    ):
        raise ValueError("void_color doit contenir trois entiers entre 0 et 255.")

    grid = create_grid(data["grid"])
    blocks = create_blocks(data.get("blocks", {}))
    circuit = Circuit(grid, blocks=blocks, void_color=void_color, background_path=data.get("background"))
    return {"name": name, "level": level, "difficulty": difficulty, "laps": laps, "circuit": circuit}


def load_all_circuits() -> list:
    """Charge tous les fichiers JSON présents dans le dossier circuit/.
    
    Sorite: list: Liste de dictionnaires contenant les informations et les objets Circuit pour chaque circuit chargé.
    """
    circuits = []
    for json_path in sorted(CIRCUIT_DIR.glob("*.json")):
        try:
            circuits.append(load_circuit(json_path))
        except (ValueError, KeyError, json.JSONDecodeError, OSError) as error:
            print(f"Erreur dans {json_path.name} : {error}")
    return circuits
