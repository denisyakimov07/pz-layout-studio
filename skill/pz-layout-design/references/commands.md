# Layout Studio commands (cheat sheet)

Run from `C:\Users\Denis\Desktop\Clode_local\pz-layout-studio` with `.venv\Scripts\python` (PowerShell) or
`.venv/Scripts/python` (Git Bash). Output PNGs go to `renders\` (git-ignored: they contain game art). Read every
PNG you make with the Read tool.

## Find sprites

```powershell
python catalog.py search locker Facing=S                 # words match name / CustomName / GroupName / MaterialType
python catalog.py search WallN: garage                   # 'Prop:' = has property, 'Prop=v' = value
python catalog.py search FenceTypeLow=Sandbag
python catalog.py info crafted_05_16 camping_01_12       # all properties, pack, frame offset
python catalog.py sheets garage                          # tilesheet names containing 'garage'
python catalog.py sheet walls_garage_01 -o renders\sheets\walls_garage_01.png
#   every tile on its diamond: yellow = north edge, cyan = west edge, F<facing>, g<SpriteGridPos>, C = container
python catalog.py variants crafted_05_17                 # all rotations (+ every cell of multi-tile objects)
python catalog.py variants camping_04_0 -o renders\var_tent.png   # rotations assembled, red arrow = facing
python catalog.py --media <mod>\42\media search st_      # include a mod's packs + .tiles
```

## Render

```powershell
python render.py layouts\x.json -o renders\overview.png --scale 0.25 --grid 10         # whole area
python render.py layouts\x.json -o renders\hq.png --bounds 8057,11792,8083,11819 --scale 0.5 --grid 5
python render.py layouts\x.json -o renders\hq_in.png --bounds 8057,11792,8083,11819 --z 0 --walls cut
#   --z all | N (levels 0..N) | =N (only N) | A-B      --walls full | cut | ghost
#   --at PX,PY prints the square under a pixel of the output     --no-zones --no-labels --no-title --margin N
python render.py layouts\x.json -o renders\power.png --scale 0.28 --power
#   generator coverage: yellow = powered, red = no power, 20-square range per generator, every light ringed
```

## Lint

```powershell
python lint.py layouts\x.json                                     # findings + summary, exit 1 on errors
python lint.py layouts\x.json -q                                  # summary only
python lint.py layouts\x.json --bounds 8057,11795,8084,11820 --png renders\hq_lint.png --z 0
python lint.py layouts\x.json --rules multitile,facing,wallmount --min-severity warn
python lint.py layouts\x.json --json renders\report.json
```

Rules: `multitile facing wallmount overlap support walls reach power light bounds sprite` (docs/lint.md).
`power`: generators / campfires only in the `power` section, generator pads in the open air, or in a 1x1 shed
with a door and 8 free squares around it (quiet generators need SafeTown 0.9.21+); `light`: no `streetlight` posts, every lamp within 20 squares and 3 levels of a generator. Each finding prints
`id severity rule x,y,z sprite: message` and a `fix:` line with the sprite and square to use.

## Layout JSON in one screen (docs/layout.md)

```json
{
  "format": "pzls-layout/1", "name": "...", "media": [], "bounds": {"x1": 0, "y1": 0, "x2": 40, "y2": 30},
  "zones":   [{"name": "HQ", "x1": 20, "y1": 5, "x2": 35, "y2": 15}],
  "labels":  [{"x": 2, "y": 6, "text": "firearms"}],
  "anchors": [{"name": "gate", "x": 10, "y": -1, "role": "gate"}, {"name": "counter", "x": 3, "y": 6, "role": "use"}],
  "fills":   [{"x1": 0, "y1": 0, "x2": 40, "y2": 30, "z": 0, "sprite": "blends_street_01_86"}],
  "entries": [{"x": 20, "y": 5, "z": 0, "sprite": "walls_garage_01_38", "note": "HQ NW corner"}],
  "power":   {"generators": [{"x": 30, "y": 20, "facing": "E", "item": "Base.Generator_Yellow"}],
              "campfires": [{"x": 12, "y": 14}]}
}
```

- Last floor of a square wins (fills first, then entries). Walls before objects inside a square; objects in list
  order (merchandise overlays after their counter).
- Room x1..x2, y1..y2: WallN on rows y1 and y2+1, WallW on columns x1 and x2+1, one NW corner piece on (x1, y1),
  one WallSE post on (x2+1, y2+1). Upper floor / roof: exactly x1..x2, y1..y2.

## Tests

```powershell
python -m pytest -q          # synthetic tests + checks on the installed game (skipped without it)
```
