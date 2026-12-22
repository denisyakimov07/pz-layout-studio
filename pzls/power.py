"""Generator power and lights: the layout's `power` section (docs/layout.md) and the vanilla rules behind it.

    "power": {"generators": [{"x": 8039, "y": 11792, "z": 0, "facing": "W", "item": "Base.Generator_Yellow"}],
              "campfires":  [{"x": 8020, "y": 11808, "z": 0}]}

Vanilla Build 42 facts the studio relies on:

- A running generator powers every square whose centre lies at most GEN_RANGE (20) squares from the generator
  square's centre (straight line) and at most GEN_LEVELS (3) levels above or below it. Ranges of several generators
  may overlap.
- Its exhaust (carbon monoxide) is harmless only on an exterior square: no room, and no floor or rain-blocking tile
  above it on any level. A pad must be open air: no roof, deck or awning over it, not inside a closed building. Fences
  and low walls round a pad are fine. The one exception is a 1x1 shed of its own with a door: the game makes it a
  separate building, so only the shed is toxic, as long as 1 free square lies between it and every other building.
- A running generator makes noise (radius 20) that draws zombies.
- Lights with the `streetlight` flag (the street lamp posts, e.g. lighting_outdoor_01_3) never take generator
  power. Every other `lightswitch` object does: lamps on pillars, flood lights, wall lamps, lit signs, neon.

Generators and campfires are NOT layout objects: the game bridge builds them from this section (SafeTown 0.9.15+,
docs/game-bridge.md). The renderer and the linter turn them into ordinary objects with power_entries().
"""
import math

GEN_RANGE = 20
GEN_LEVELS = 3
DEFAULT_ITEM = "Base.Generator_Yellow"
FACINGS = ("N", "E", "S", "W")
CAMPFIRE_LIT = "camping_01_5"           # the burning campfire tile (camping_01_6 = cold)
# vanilla appliances_misc_01 (CustomItem + Facing); used when the tile definitions are not loaded
GEN_SPRITES = {
    "Base.Generator": {"E": "appliances_misc_01_0", "S": "appliances_misc_01_1", "W": "appliances_misc_01_2",
                       "N": "appliances_misc_01_3"},
    "Base.Generator_Old": {"E": "appliances_misc_01_4", "S": "appliances_misc_01_5", "W": "appliances_misc_01_6",
                           "N": "appliances_misc_01_7"},
    "Base.Generator_Yellow": {"E": "appliances_misc_01_8", "S": "appliances_misc_01_9", "W": "appliances_misc_01_10",
                              "N": "appliances_misc_01_11"},
    "Base.Generator_Blue": {"S": "appliances_misc_01_12", "E": "appliances_misc_01_13", "N": "appliances_misc_01_14",
                            "W": "appliances_misc_01_15"},
}
_GEN_CACHE = {}                         # id(TileDefs) -> {(CustomItem, Facing): sprite}


def is_generator(props):
    return props.get("CustomName") == "Generator" or "Generator" in str(props.get("CustomItem", ""))


def is_campfire(props):
    return props.get("CustomName") == "Campfire" or props.get("container") == "campfire"


def is_streetlight(props):
    return "streetlight" in props


def is_powered_light(props):
    """A light that a generator can switch on: any `lightswitch` object except street lights."""
    return "lightswitch" in props and "streetlight" not in props


def _gen_index(tiledefs):
    key = id(tiledefs)
    ix = _GEN_CACHE.get(key)
    if ix is None:
        ix = {}
        for name, props in getattr(tiledefs, "props", {}).items():
            if props and props.get("CustomName") == "Generator" and props.get("CustomItem"):
                ix.setdefault((props["CustomItem"], props.get("Facing")), name)
        _GEN_CACHE[key] = ix
    return ix


def generator_sprite(item, facing, tiledefs=None):
    """The world sprite of a generator item turned to `facing` (N/E/S/W), or None when unknown."""
    if tiledefs is not None:
        s = _gen_index(tiledefs).get((item, facing))
        if s:
            return s
    return GEN_SPRITES.get(item, {}).get(facing)


def section(layout):
    """(generators, campfires) of a validated layout (empty lists when there is no `power`)."""
    p = layout.get("power") or {}
    return p.get("generators") or [], p.get("campfires") or []


def power_entries(layout, tiledefs=None):
    """The `power` section as ordinary placed objects (render / lint): one entry per generator and campfire, with
    `src` = "power.generators[i]" / "power.campfires[i]". An unknown generator item gets a sprite name that renders
    magenta."""
    gens, fires = section(layout)
    out = []
    for i, g in enumerate(gens):
        spr = generator_sprite(g["item"], g["facing"], tiledefs) or f"unknown_generator_{g['item']}_{g['facing']}"
        out.append({"x": g["x"], "y": g["y"], "z": g["z"], "sprite": spr, "layer": "object",
                    "note": g.get("note") or f"generator {i + 1} (faces {g['facing']})", "src": f"power.generators[{i}]"})
    for i, c in enumerate(fires):
        out.append({"x": c["x"], "y": c["y"], "z": c["z"], "sprite": CAMPFIRE_LIT, "layer": "object",
                    "note": c.get("note") or f"campfire {i + 1} (lit)", "src": f"power.campfires[{i}]"})
    return out


def powers(g, x, y, z):
    """True when generator g (dict with x, y, z) powers square (x, y, z)."""
    if abs(z - g["z"]) > GEN_LEVELS:
        return False
    dx, dy = x - g["x"], y - g["y"]
    return dx * dx + dy * dy <= GEN_RANGE * GEN_RANGE


def powered_by(gens, x, y, z):
    """Indexes of the generators that power square (x, y, z)."""
    return [i for i, g in enumerate(gens) if powers(g, x, y, z)]


def nearest(gens, x, y, z):
    """(index, distance) of the nearest generator within GEN_LEVELS levels, or None."""
    best = None
    for i, g in enumerate(gens):
        if abs(z - g["z"]) > GEN_LEVELS:
            continue
        d = math.hypot(x - g["x"], y - g["y"])
        if best is None or d < best[1]:
            best = (i, d)
    return best
