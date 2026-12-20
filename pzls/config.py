"""Paths: game install, cache folder, default pack and tile definition lists.

Override the game folder with the PZ_GAME_DIR environment variable. Extra media folders (a mod's ``media/``
with ``texturepacks/*.pack`` and ``*.tiles``) come from the layout file (``"media": [...]``) or ``--media``.
"""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("PZLS_CACHE", REPO / "cache"))

DEFAULT_GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid")


def game_dir():
    return Path(os.environ.get("PZ_GAME_DIR", DEFAULT_GAME))


def game_media():
    return game_dir() / "media"


# World packs in lookup priority (first pack that has a name wins). B42 has 2x packs only.
# Overlays2x reuses the names of real tiles (e.g. appliances_01_0) for its overlay art, so it is last:
# the game draws those textures through the TileOverlay tables, not as the tile itself.
GAME_PACKS = [
    "Tiles2x.floor.pack",
    "Tiles2x.pack",
    "JumboTrees2x.pack",
    "B42ChunkCaching2x.floor.pack",
    "B42ChunkCaching2x.pack",
    "Overlays2x.pack",
]

GAME_TILEDEFS = [
    "tile_definitions/newtiledefinitions.tiles",
    "tile_definitions/tiledefinitions_b42chunkcaching.tiles",
    "tile_definitions/jumbo_trees.tiles",
    "tile_definitions/tiledefinitions_erosion.tiles",
    "tile_definitions/tiledefinitions_noiseworks.patch.tiles",
]


def media_packs(media_dir):
    """Every .pack in <media>/texturepacks (sorted, floor packs first)."""
    tp = Path(media_dir) / "texturepacks"
    if not tp.is_dir():
        return []
    packs = sorted(tp.glob("*.pack"), key=lambda p: (".floor." not in p.name, p.name.lower()))
    return packs


def media_tiledefs(media_dir):
    """Every .tiles file directly in <media> (mods keep theirs there) or in <media>/tile_definitions."""
    m = Path(media_dir)
    out = sorted(m.glob("*.tiles"))
    td = m / "tile_definitions"
    if td.is_dir():
        out += sorted(td.glob("*.tiles"))
    return out
