"""Objects built from tile properties: facings, rotation variants, multi-tile groups, wall edges and corner pieces.

Everything here is derived from the merged `.tiles` properties (`TileDefs.props`), the same data the game uses:

- `Facing` (N/S/E/W) is the side the object's front looks at: a chair's sitter, a locker's doors. The game's
  moveable code agrees: a wall object facing S hangs on its square's north wall
  (`ISMoveableSpriteProps:getWallForFacing`, media/lua/shared/Moveables/ISMoveableSpriteProps.lua).
- Rotations of one object share the tileset, `GroupName` and `CustomName` and differ in `Facing`.
- Multi-tile objects: every cell carries `SpriteGridPos` "x,y" or "x,y,z"; the cells of one object share the
  tileset, `GroupName`, `CustomName` and `Facing`. When a sheet has two objects with the same key, they are split by
  sprite index (a cell position seen twice starts a new object).
"""
import re
from collections import defaultdict

DIRS = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}
OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}
DIR_WORD = {"N": "north", "S": "south", "E": "east", "W": "west"}

# Vanilla tile definitions that give the wrong Facing, checked on the contact sheet (catalog.py sheet crafted_05):
# 18 / 19 show the plain back of the Crude Tall Locker (doors hidden), so they face N / W, not S / E.
FACING_FIX = {
    "crafted_05_18": "N",
    "crafted_05_19": "W",
}

_NUM = re.compile(r"^(.*)_(\d+)$")


def split_name(name):
    """('crafted_05', 17) for 'crafted_05_17'; (name, None) when there is no numeric suffix."""
    m = _NUM.match(name)
    if not m:
        return name, None
    return m.group(1), int(m.group(2))


def facing(name, props):
    """The object's Facing (N/S/E/W) or None, with FACING_FIX applied."""
    f = FACING_FIX.get(name) or props.get("Facing")
    return f if f in DIRS else None


def grid_pos(props):
    """SpriteGridPos as (gx, gy, gz) or None."""
    v = props.get("SpriteGridPos")
    if not v:
        return None
    try:
        parts = [int(p) for p in v.replace(" ", "").split(",")]
    except ValueError:
        return None
    if len(parts) == 2:
        parts.append(0)
    if len(parts) != 3:
        return None
    return tuple(parts)


def pos_text(p):
    """'+1,0' or '+0,0,+1' for a grid offset."""
    s = f"+{p[0]},{p[1]}"
    return s + (f",{p[2]:+d}" if len(p) > 2 and p[2] else "")


def cells_text(cells):
    """'camping_01_15@+0,0 camping_01_14@+1,0 ...' sorted by z, y, x."""
    return " ".join(f"{n}@{pos_text(p)}" for p, n in sorted(cells.items(), key=lambda t: (t[0][2], t[0][1], t[0][0])))


def display_name(props):
    g, c = props.get("GroupName"), props.get("CustomName")
    if g and c:
        return f"{g} {c}"
    return c or g or ""


# ---- wall edges -------------------------------------------------------------------------------------------------

# kinds of edge pieces. Blocking = stops walking between the two squares.
EDGE_KINDS = ("wall", "window", "trans", "tallfence", "lowfence", "doorframe", "door", "collide")
BLOCKING_EDGE = {"wall", "window", "trans", "tallfence", "collide"}
# what counts as "a wall" for furniture placement / wall objects / structure
SOLID_EDGE = {"wall", "window", "trans", "tallfence"}


def edge_pieces(props):
    """Edges a sprite occupies on its own square: list of (side, kind), side 'N' = north edge, 'W' = west edge.

    Door objects (doorN/W) and door frames (DoorWallN/W) pass; walls, window walls, see-through walls and tall
    fences block. Low fences (HoppableN/W) can be vaulted.
    """
    out = []
    for side in ("N", "W"):
        kind = None
        if "GarageDoor" in props and f"door{side}" in props:
            kind = "door"           # closed roller doors carry WallN/W too (walls_garage_02_35), but players open them
        elif f"Hoppable{side}" in props:
            kind = "lowfence"       # low fences carry WallN/W too (walls_exterior_wooden_01_57), but can be vaulted
        elif f"Wall{side}" in props or "WallNW" in props:
            kind = "wall"
        elif f"Window{side}" in props:
            kind = "window"
        elif f"TallHoppable{side}" in props:
            kind = "tallfence"
        elif f"Wall{side}Trans" in props or "WallNWTrans" in props:
            kind = "trans"
        elif f"DoorWall{side}" in props:
            kind = "doorframe"
        elif f"door{side}" in props:
            kind = "door"
        elif f"collide{side}" in props:
            kind = "collide"
        if kind:
            out.append((side, kind))
    return out


def is_edge_sprite(props):
    return bool(edge_pieces(props)) or "WallSE" in props


# ---- object classes used by the linter -------------------------------------------------------------------------

SEAT_NAMES = {"chair", "chairs", "stool", "bench", "seat", "couch", "sofa", "pew", "armchair", "recliner"}


def is_seat(props):
    if any(k in props for k in ("chairN", "chairS", "chairE", "chairW")) or "SeatMaterial" in props:
        return True
    return (props.get("CustomName") or "").lower() in SEAT_NAMES


def is_table(props):
    if "IsTable" in props and "container" not in props:
        return True
    cn = (props.get("CustomName") or "").lower()
    return cn in ("table", "desk") or (props.get("GroupName") or "").lower().endswith("table")


def is_solid(props):
    return "solid" in props or "solidtrans" in props


def is_wall_mounted(props):
    """Hangs on a wall (needs one): attachedN/W/E/S, or a WallObject / WallOverlay moveable."""
    if is_edge_sprite(props):
        return False
    if any(k in props for k in ("attachedN", "attachedW", "attachedE", "attachedS")):
        return True
    return props.get("MoveType") in ("WallObject", "WallOverlay")


def mount_side(name, props):
    """Which wall a wall-mounted sprite needs, as the side of its own square it hangs on (N/S/E/W) or None.

    A `MoveType = WallObject` with a Facing hangs opposite its Facing whatever its attached* flag says: vanilla
    places wall objects by Facing only (ISMoveableSpriteProps:getWallForFacing: facing N -> the north wall of the
    square south of it). Some tiles disagree, e.g. the outdoor wall lamps lighting_outdoor_01_28 / _30 face N but
    carry attachedW; their art sits on the south edge."""
    f = facing(name, props)
    if f and props.get("MoveType") == "WallObject":
        return OPP[f]
    for flag, side in (("attachedN", "N"), ("attachedW", "W"), ("attachedE", "E"), ("attachedS", "S")):
        if flag in props:
            return side
    if f:
        return OPP[f]           # faces S -> hangs on its north wall (getWallForFacing)
    return None


# containers that have no front (crates, bins, fires, stashes) are not checked for facing
_NO_FRONT_CONTAINERS = {"crate", "militarycrate", "smallcrate", "cardboardbox", "smallbox", "campfire", "logs",
                        "plankstash", "bin", "dumpster", "composter", "trough", "tent", "shelter", "coffin",
                        "fireplace", "brazier", "barbecue", "stonefurnace", "postbox"}
_FRONT_NAMES = {"locker", "lockers", "shelves", "shelf", "wardrobe", "fridge", "freezer", "dresser", "bookcase",
                "cabinet", "cupboard", "stove", "oven", "vending", "machine", "tool cabinet", "counter", "display",
                "rack"}


def has_front(name, props):
    """Furniture whose front must stay free and that normally stands with its back to a wall."""
    if not facing(name, props) or is_seat(props) or is_table(props) or "IsTableTop" in props or "bed" in props:
        return False
    if is_wall_mounted(props) and not is_solid(props):
        return False
    c = props.get("container")
    if c:
        return c not in _NO_FRONT_CONTAINERS
    cn = (props.get("CustomName") or "").lower()
    return cn in _FRONT_NAMES or props.get("IsoType") in ("IsoStove", "IsoFireplace", "IsoTelevision")


def is_tall(props):
    """Stands on the floor and is not low (lockers, wardrobes, tall shelves): these go with the back to a wall."""
    return "IsLow" not in props and "IsTable" not in props and "IsTableTop" not in props


# ---- index ------------------------------------------------------------------------------------------------------

class ObjectIndex:
    """Multi-tile objects, rotation variants and wall corner pieces over a TileDefs."""

    def __init__(self, tiledefs):
        self.td = tiledefs
        self.instance_of = {}     # sprite -> (instance id, (gx, gy, gz))
        self.instances = []       # id -> {"key": (tileset, group, custom, facing), "cells": {pos: sprite}}
        self.rotations = defaultdict(list)   # (tileset, group, custom) -> [sprite or instance id ...]
        self.corner = {}          # (north sprite, west sprite) -> NW corner sprite
        self._build()

    def _build(self):
        by_key = defaultdict(list)
        for name, props in self.td.props.items():
            if "CornerNorthWall" in props and "CornerWestWall" in props:
                self.corner[(props["CornerNorthWall"], props["CornerWestWall"])] = name
            ts, idx = split_name(name)
            if idx is None:
                continue
            g, c = props.get("GroupName"), props.get("CustomName")
            gp = grid_pos(props)
            if gp is not None:
                by_key[(ts, g, c, facing(name, props))].append((idx, name, gp))
        for key, members in by_key.items():
            members.sort()
            cur = None
            for idx, name, gp in members:
                if cur is None or gp in cur["cells"]:
                    cur = {"key": key, "cells": {}}
                    self.instances.append(cur)
                cur["cells"][gp] = name
                self.instance_of[name] = (len(self.instances) - 1, gp)
        # rotations: single sprites and multi-tile instances sharing tileset + names
        seen_inst = set()
        for name, props in self.td.props.items():
            ts, idx = split_name(name)
            if idx is None or not facing(name, props):
                continue
            g, c = props.get("GroupName"), props.get("CustomName")
            if not g and not c:
                continue
            k = (ts, g, c)
            inst = self.instance_of.get(name)
            if inst:
                if inst[0] in seen_inst:
                    continue
                seen_inst.add(inst[0])
                self.rotations[k].append(("multi", inst[0]))
            else:
                self.rotations[k].append(("single", name))

    # -- multi-tile
    def instance(self, sprite):
        """(instance id, cell position) of a multi-tile cell, or None."""
        return self.instance_of.get(sprite)

    def cells(self, iid):
        return self.instances[iid]["cells"]

    def is_multi(self, sprite):
        inst = self.instance_of.get(sprite)
        return bool(inst) and len(self.instances[inst[0]]["cells"]) > 1

    # -- rotations
    def variants(self, sprite):
        """Rotations of the object `sprite` belongs to: list of dicts
        {facing, sprites (list), cells ({pos: sprite} for multi-tile, else None), this (bool)}, sorted N, E, S, W."""
        props = self.td.get(sprite)
        ts, _ = split_name(sprite)
        k = (ts, props.get("GroupName"), props.get("CustomName"))
        own_inst = self.instance_of.get(sprite)
        out = []
        for kind, ref in self.rotations.get(k, []):
            if kind == "single":
                out.append({"facing": facing(ref, self.td.get(ref)), "sprites": [ref], "cells": None,
                            "this": ref == sprite})
            else:
                cells = self.instances[ref]["cells"]
                f = self.instances[ref]["key"][3]
                names = [cells[p] for p in sorted(cells, key=lambda p: (p[2], p[1], p[0]))]
                out.append({"facing": f, "sprites": names, "cells": dict(cells),
                            "this": bool(own_inst) and own_inst[0] == ref})
        if not out and facing(sprite, props):
            out.append({"facing": facing(sprite, props), "sprites": [sprite], "cells": None, "this": True})
        order = {"N": 0, "E": 1, "S": 2, "W": 3}
        out.sort(key=lambda v: (order.get(v["facing"], 9), split_name(v["sprites"][0])[1] or 0))
        return out

    def variant_for(self, sprite, want):
        """The rotation of `sprite` that faces `want`: (sprite name or None, cells or None). For multi-tile objects
        the returned sprite is the cell at the same grid position when it exists, else the 0,0 cell."""
        own = self.instance_of.get(sprite)
        for v in self.variants(sprite):
            if v["facing"] != want:
                continue
            if v["cells"] is None:
                return v["sprites"][0], None
            pos = own[1] if own else (0, 0, 0)
            return v["cells"].get(pos) or v["cells"].get((0, 0, 0)) or v["sprites"][0], v["cells"]
        return None, None

    def describe_variant(self, sprite, want):
        """Fix-hint text: 'use crafted_05_16 (faces S)', or for multi-tile 'use the S-facing cells ...'."""
        s, cells = self.variant_for(sprite, want)
        if not s:
            return None
        if not cells or len(cells) == 1:
            return f"use {s} (faces {want})"
        return f"use the {want}-facing variant: {cells_text(cells)}"

    # -- walls
    def corner_piece(self, north_sprite, west_sprite):
        return self.corner.get((north_sprite, west_sprite))
