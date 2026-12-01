
import json
from pathlib import Path

from model.circuit import Circuit
from model.road_tile import RoadTile
from model.terrain_map import TILE_MAPPING
#from model.decor_map import DECOR_MAPPING
#from model.decor import Decor
#from model.obstacle import Obstacle

from model.grass import Grass
from model.road import Road
#from model.dirt import Dirt
from model.ice import Ice
#from model.rock import Rock
from model.water import Water
from model.void import Void

from model.blocks.Startpoint import StartingBlock
from model.blocks.checkpoint import Checkpoint
from model.blocks.FinishLine import FinishLine
#from model.blocks.boost import Boost
from model.items.it_block import ItemBlock
from model.wall import Wall


# Chemins vers les dossiers du projet
PROJECT_DIR = Path(__file__).resolve().parent.parent
CIRCUIT_DIR = PROJECT_DIR / "circuit"
DECOR_DIR = PROJECT_DIR / "decors"
OBSTACLE_DIR = PROJECT_DIR / "obstacles"


# Associe chaque type de terrain a sa classe Python
TERRAIN_CLASSES = {
    "grass": Grass,
    "road": Road,
    #"soil": Dirt,
    "ice": Ice,
    #"rocky": Rock,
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

    cols = len(json_grid[0])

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

    if not blocks_data:
        return {
            "starting_blocks": [],
            "checkpoints": [],
            "finish_line": None,
            "boosts": [],
            "item_blocks": []
        }

    starting_blocks = []
    checkpoints = []
    finish_line = None
    boosts = []
    item_blocks = []

    # Blocs de depart
    for block_data in blocks_data.get("starting_blocks", []):
        starting_block = StartingBlock(
            col=block_data["col"],
            row=block_data["row"],
            player_id=block_data["player"],
            angle=block_data.get("angle", 0)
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

    # Boosts
    for boost_data in blocks_data.get("boosts", []):
        boost = Boost(
            col=boost_data["col"],
            row=boost_data["row"],
            power=boost_data.get("power", 0.15),
            duration=boost_data.get("duration", 180)
        )

        boosts.append(boost)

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
        "boosts": boosts,
        "item_blocks": item_blocks
    }


def create_decorations(decorations_data):
    """
    Cree les decors visuels et les obstacles declares dans le JSON.
    """

    decorations = []

    for decor_data in decorations_data or []:
        code = decor_data["code"]

        if code not in DECOR_MAPPING:
            raise ValueError(f"Code de decor inconnu : {code}")

        info = DECOR_MAPPING[code]

        width = decor_data.get("width", info.get("width", 64))
        height = decor_data.get("height", info.get("height", 64))

        common_args = {
            "col": decor_data["col"],
            "row": decor_data["row"],
            "image_path": info["image"],
            "name": info["name"],
            "width": width,
            "height": height
        }

        if info["type"] == "obstacle":
            collision_data = decor_data.get("collision", {})
            collision_info = info.get("collision", {})

            decor = Obstacle(
                **common_args,
                collision_width=collision_data.get(
                    "width",
                    decor_data.get(
                        "collision_width",
                        collision_info.get("width", width)
                    )
                ),
                collision_height=collision_data.get(
                    "height",
                    decor_data.get(
                        "collision_height",
                        collision_info.get("height", height)
                    )
                ),
                collision_type=collision_info.get("type", "rect"),
                collision_radius=collision_info.get("radius"),
                offset_x=collision_data.get("offset_x", 0),
                offset_y=collision_data.get("offset_y", 0)
            )

        else:
            decor = Decor(**common_args)

        decor.visible = decor_data.get("visible", True)
        decorations.append(decor)

    return decorations


def load_circuit(json_path):
    """
    Charge un fichier JSON et construit un circuit.
    """

    json_path = Path(json_path)

    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    name = data["name"]
    level = data["level"]
    difficulty = data["difficulty"]
    laps = data["laps"]
    if type(laps) is not int or laps < 1:
        raise ValueError("Le nombre de tours doit etre un entier positif.")

    # Couleur des cases vides
    void_color = data.get("void_color", [0, 0, 0])
    background_path = data.get("background")

    if (
        not isinstance(void_color, list)
        or len(void_color) != 3
        or any(
            not isinstance(value, int) or not 0 <= value <= 255
            for value in void_color
        )
    ):
        raise ValueError(
            "void_color doit contenir trois entiers entre 0 et 255."
        )

    # Grille et blocs
    grid = create_grid(data["grid"])
    blocks = create_blocks(data.get("blocks", {}))

    # Decors directement declares dans le circuit
    decorations = create_decorations(data.get("decor", []))

    # Chargement des fichiers de decors et obstacles associes
    if json_path.stem.startswith("C_"):
        circuit_number = json_path.stem.split("_")[-1]

        decor_json = DECOR_DIR / f"D{circuit_number}.json"
        obstacle_json = OBSTACLE_DIR / f"O_{circuit_number}.json"

        if decor_json.exists():
            with open(decor_json, "r", encoding="utf-8") as file:
                decor_data = json.load(file)

            decorations.extend(
                create_decorations(
                    decor_data.get("decorations", [])
                )
            )

        if obstacle_json.exists():
            with open(obstacle_json, "r", encoding="utf-8") as file:
                obstacle_data = json.load(file)

            obstacle_entries = obstacle_data.get("obstacles", [])

            for entry in obstacle_entries:
                code = entry["code"]

                if code not in DECOR_MAPPING:
                    raise ValueError(
                        f"Code d'obstacle inconnu : {code}"
                    )

                if DECOR_MAPPING[code]["type"] != "obstacle":
                    raise ValueError(
                        f"Le code {code} n'est pas defini comme obstacle."
                    )

            decorations.extend(
                create_decorations(obstacle_entries)
            )

    # Creation du circuit
    circuit = Circuit(
        grid,
        blocks=blocks,
        #decorations=decorations,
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
