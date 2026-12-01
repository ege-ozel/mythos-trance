"""One JSON per god says which layers exist; the shared template says how to ask for them."""
import json
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GODS = Path(__file__).parent / "gods"
TEMPLATE = json.loads((Path(__file__).parent / "template.json").read_text(encoding="utf-8"))
# The colour a prompt must name, so that visualizer.assets can key the picture.
_SCREEN = {"opaque": "", "black": "#000000", "green": "#00FF00"}
_KEYS = ("slug", "name", "cover", "canvas", "layers")
_SAFE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


@dataclass(frozen=True)
class LayerSpec:
    role: str  # a role of the template
    name: str  # layer name in the scene
    file: str  # file name under art/katmanlar/<slug>/
    key: str  # opaque, black or green
    what: str  # what the picture shows
    background: str  # the sentence about the background
    avoid: str = ""  # what must not be in the picture


@dataclass(frozen=True)
class God:
    slug: str
    name: str
    cover: Path
    canvas: tuple
    layers: tuple  # back to front
    scene: dict  # values that replace the template's scene defaults

    @property
    def layers_dir(self) -> Path:
        return ROOT / "art" / "katmanlar" / self.slug

    def prompt(self, layer: LayerSpec) -> str:
        """One line, because a line break would send a chat message early."""
        parts = (TEMPLATE["common"], "Layer: " + layer.what, layer.background, layer.avoid)
        return " ".join(" ".join(part.split()) for part in parts if part.strip())


def find_manifest(god: str) -> Path:
    """A path to a JSON file, or the slug of one in gods/."""
    return Path(god) if str(god).endswith(".json") else GODS / f"{god}.json"


def load_god(path: Path) -> God:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"manifest not found: {path}")
    config = json.loads(path.read_text(encoding="utf-8"))
    for key in _KEYS:
        if key not in config:
            raise ValueError(f"{path.name}: missing key '{key}'")
    if not _SAFE.fullmatch(config["slug"]):
        raise ValueError(f"{path.name}: slug may hold only a-z, 0-9 and single dashes")

    layers, names = [], set()
    for number, entry in enumerate(config["layers"], 1):
        for key in ("role", "name", "what"):
            if key not in entry:
                raise ValueError(f"{path.name}: layer {number} missing key '{key}'")
        role, name = entry["role"], entry["name"]
        if role not in TEMPLATE["roles"]:
            raise ValueError(f"{path.name}: unknown role '{role}'")
        if name in names or name == "semboller":
            raise ValueError(f"{path.name}: layer name '{name}' is already taken")
        if not _SAFE.fullmatch(name):
            raise ValueError(f"{path.name}: layer name '{name}' may hold only a-z, 0-9 and dashes")
        names.add(name)
        template = TEMPLATE["roles"][role]
        key = template["key"]
        spec = LayerSpec(role, name, f"{number:02d}-{name}.png", key, entry["what"],
                         entry.get("background", template["background"]), entry.get("avoid", ""))
        if _SCREEN[key] not in f"{spec.what} {spec.background}":
            raise ValueError(f"{path.name}: layer '{name}' must ask for {_SCREEN[key]}")
        layers.append(spec)

    return God(config["slug"], config["name"], ROOT / config["cover"], tuple(config["canvas"]),
               tuple(layers), config.get("scene", {}))
