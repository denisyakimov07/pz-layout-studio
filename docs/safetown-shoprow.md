# SafeTown shop row: all shops in one row (stage: detailed concepts)

Two detailed layouts for the SafeTown safe zone, built on the 56 x 56 shell. Concept A (strip mall) is the one the
owner picked; B (boardwalk) is kept as design history.

## Brief (owner, 2026-12-21)

- All 18 shops in ONE row, shop fronts facing east, toward the square and the default camera (the old zone put shops
  on the left and on the right).
- Every other building and the garden on the east side; a marked car park inside the gate.
- Vanilla objects only. Real map references (see [vanilla-refs.md](vanilla-refs.md)).
- Inside every shop a mannequin, dressed to show what the shop sells.
- The yard may grow.

## Concepts (`layouts/safetown/shoprow/`)

| concept | files | idea |
|---|---|---|
| A, strip mall (CHOSEN) | `build_stripmall.py` -> `stripmall.json`, `stripmall_preview.json` | one tan-brick strip mall of 6 units (3 shops each), storefronts on the east wall, awning and sign over every front, then sidewalk, 8 parking stalls and a drive aisle |
| B, boardwalk (history) | `build_boardwalk.py` -> `boardwalk.json`, `boardwalk_preview.json` | six separate shop buildings in one row with an open plank boardwalk, awnings, benches and lamps in front |

A was picked by the owner's choice after seeing the renders; B is not used further. `*_preview.json` adds the real
ground round the site and the mod's own objects and is for rendering only, never apply it in game.

## The 56 x 56 shell

`OutpostX 7992`, `OutpostY 11782`, `OutpostSize 56` (interior 7992-8047 x 11782-11837), built by layout B's
`perimeter()` run on the bigger square (palisade, four corner towers, SE catwalk, defended gate). The gate stays at
x 8017-8021 (`gateStart = floor((56 - 5) / 2) = 25`), so the gate towers, the gate lane and everything outside are
unchanged. Proposed NonPvp zone: 7977..8063 x 11764..11853; the mod's zone, patrol, protectArea and workers.area must
follow. The values are in `mod_config` of the JSON ([layout.md](layout.md)).

## Open points

- A pump with infinite water at 8044,11829 (garden corner): kept, the owner's decision on 2026-12-21.
- Dressing the mannequins needs a SafeTown mod change: the sprite does not carry an outfit, so the mod must read the
  top-level `mannequins` list ([layout.md](layout.md)) and wear the listed vanilla items.
- The "Barrel O' Gun" sign and the vending machines stay unlit by design (street-light flagged vanilla objects take
  no generator power; lint rule `light` warns on them).

## Build, render, lint

```bat
.venv\Scripts\python layouts\safetown\shoprow\build_stripmall.py
.venv\Scripts\python lint.py layouts\safetown\shoprow\stripmall.json
.venv\Scripts\python render.py layouts\safetown\shoprow\stripmall_preview.json -o renders\shoprow\stripmall_overview_game.png --bounds 7984,11772,8056,11846 --scale 0.35 --no-zones --no-labels
.venv\Scripts\python render.py layouts\safetown\shoprow\stripmall_preview.json -o renders\shoprow\stripmall_overview_zones.png --bounds 7984,11772,8056,11846 --scale 0.35 --grid 10 --walls cut
```

Same for `build_boardwalk.py` / `boardwalk*.json`. Renders are gitignored (game art).
