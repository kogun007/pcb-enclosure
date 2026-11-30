# Parametric PCB enclosure generator

Two-piece electronics enclosure (base + screwed lid) generated from a JSON
board description with [build123d](https://build123d.readthedocs.io/). One
command produces a production-style package: STEP, STL, DXF, a dimensioned A3
drawing, render previews and a spec sheet.

```
configs/esp32_80x50.json  ->  out/esp32_80x50/
                                assembly.step  base.step  lid.step
                                base.stl  lid.stl
                                base_outline.dxf
                                drawing.pdf  drawing.png
                                preview.png  exploded.png
                                spec_sheet.md
```

## Setup

Python 3.11–3.14 is required (`build123d` ships OCP wheels for all four).

```powershell
cd cad
uv venv .venv
uv pip install --python .venv\Scripts\python.exe build123d matplotlib
```

Without `uv`:

```powershell
cd cad
py -3.13 -m venv .venv
.\.venv\Scripts\pip install build123d matplotlib
```

Run everything from inside `cad/` so the `enclosure` package is importable.

## Use

```powershell
.\.venv\Scripts\python.exe -m enclosure -c configs/esp32_80x50.json
.\.venv\Scripts\python.exe -m enclosure -c configs/rpi_85x56.json -o out/pi
.\.venv\Scripts\python.exe -m enclosure --list-connectors
.\.venv\Scripts\python.exe -m enclosure -c configs/esp32_80x50.json --check
```

Options: `--no-preview`, `--no-drawing`, `--explode <mm>`, `-q`.

A full run is about 6–8 seconds per enclosure on a laptop.

## Config file

```jsonc
{
  "name": "esp32_80x50",          // used for the output folder and title block
  "title": "ESP32 DevKit Enclosure",
  "revision": "A",
  "client": "Acme Robotics",
  "author": "K. Sharma",

  "board": {
    "width": 80.0,                // X
    "length": 50.0,               // Y
    "thickness": 1.6,
    "component_height": 14.0,     // tallest part above the PCB top face
    "hole_diameter": 3.2,         // nominal, for reference only
    "mounting_holes": [[-35, -20], [35, -20], [35, 20], [-35, 20]]
  },

  "enclosure": {
    "wall": 2.4, "floor": 2.0,
    "side_clearance": 2.0,        // minimum board-to-wall gap
    "top_clearance": 1.5,         // components to underside of the lid lip
    "corner_radius": 6.0,
    "standoff_height": 5.0,
    "standoff_diameter": 6.5,
    "screw_pilot_diameter": 2.5,  // M3 self-tapping
    "pilot_depth": 6.0,
    "lid_thickness": 3.0,
    "lid_lip_height": 2.5,
    "lid_lip_thickness": 1.8,
    "lid_fit_clearance": 0.25,
    "lid_screw_diameter": 3.4,    // M3 clearance
    "lid_counterbore_diameter": 6.2,
    "lid_counterbore_depth": 1.8,
    "corner_bosses": true,
    "corner_boss_diameter": 4.6,
    "cutout_clearance": 0.3       // added all round every opening
  },

  "cutouts": [
    { "kind": "usb_c", "wall": "-X", "offset": 0 },
    { "kind": "barrel_5_5", "wall": "+X", "offset": 0, "z": 7.0 },
    { "kind": "jst_xh_2", "wall": "+Y", "offset": 28.0 },
    { "kind": "push_button_16", "wall": "+Y", "offset": -28.0, "z": 12.0 }
  ]
}
```

`wall` accepts `+X`, `-X`, `+Y`, `-Y` (or right/left/back/front).
`offset` is measured from the wall centre along the wall.
`z` is the opening centre above the **interior floor**; leave it out for
board-mounted connectors and it is derived from the PCB top face.
Run `--list-connectors` for the built-in library (USB-C, micro-USB, HDMI, RJ45,
DB9, JST, barrel jacks, SMA, M12, PG glands, buttons, rocker, OLED window).

## How the geometry is derived

* Board centred at the origin, `z = 0` at the interior floor.
* `interior = board + 2 x gap`, where `gap` grows to at least
  `1.75 x boss radius + 0.4 mm` when corner bosses are enabled, so the lid
  screws never land inside the PCB footprint.
* `interior_height = standoff + PCB + component_height + top_clearance + lip_height`,
  so the lid lip cannot crush tall components.
* The lid lip is a ring, notched at the four corner bosses; the lid seats on the
  boss tops and is held by four M3 screws with counterbores.
* PCB standoffs and boss pilots are blind holes opening upward, so the base
  prints without supports.

## Validation

Every build runs `Spec.validate()` first. It raises on non-printable walls,
cutouts that fall outside the cavity, mounting holes outside the board,
holes that collide with corner bosses, and a lip that leaves no opening. It
returns warnings for near-misses (e.g. a cutout close to a standoff).

## Drawing

`drawing.pdf` is an A3 sheet with a dimensioned top view, a front view, an
isometric render, a cutout schedule, design/print notes, and a title block
marked *FOR REVIEW*. The views are generated from the same numbers as the
B-rep, so they cannot drift apart.

## Deliberate limits (v0.1)

* No top-face cutouts (displays, buttons on the lid) and no vents yet.
* No snap-fit, gasket groove, mounting flanges, or embossed text.
* The drawing is parametric line work, not a true projected/HLR drawing.
* Mating tolerances are rules of thumb for FDM; verify on the real printer
  before quoting a production run.
* Only the base outline is exported to DXF, not flat patterns for every face.

## Roadmap

1. Top-face features: vents, display windows, button plungers.
2. Gasket groove + IP-rated lid variant.
3. Wall-mount / DIN-rail flanges.
4. True hidden-line projection for the drawing views.
5. Text embossing (project name / revision on the lid underside).
6. A `--batch` mode that builds every config in `configs/`.

## Using it commercially

The per-job loop is: copy a config, change the board dimensions and hole
pattern, add the client's connectors, run the generator, send `preview.png` +
`drawing.pdf` as the proposal attachment. Revisions are a config edit plus a
re-run, which is the actual selling point — not the modelling itself.
