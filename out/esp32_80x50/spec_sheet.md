# ESP32 DevKit Enclosure

**Project:** esp32_80x50  |  **Revision:** A  |  **Client:** Sample project
**Date:** 2026-12-01  |  **Units:** mm  |  **Status:** for review, not for production

## Board

- 80.0 x 50.0 mm, 1.6 mm thick
- Tallest component above PCB: 14.0 mm
- 4 mounting holes, 3.2 mm nominal

## Enclosure (external)

| Dimension | Value |
|---|---|
| Width x length x height | 93.6 x 63.6 x 29.6 mm |
| Wall / floor / lid | 2.4 / 2.0 / 3.0 mm |
| Interior height | 24.6 mm |
| PCB standoff height | 5.0 mm |
| Corner radius | 6.0 mm |
| Material volume | 49.1 cm3 |
| Estimated mass (PETG 1.27 g/cm3) | 62 g |

## Cutouts

| ID | Connector | Wall | Opening (mm) | Z centre (mm) |
|---|---|---|---|---|
| A | USB-C receptacle | -X | 9.6 x 4.2 | 8.2 |
| B | DC barrel jack 5.5 x 2.1 | +X | 10.1 x 10.1 | 7.0 |
| C | JST-XH 2-pin | +Y | 6.8 x 5.1 | 8.6 |
| D | Push button, 16 mm | +Y | 16.8 x 16.8 | 12.0 |

## Hardware

- 4x M3 x 8 self-tapping screw, PCB to standoffs (4.2 mm pilot)
- 4x M3 x 10 socket head cap screw, lid to corner bosses
- 6.2 mm counterbore x 1.8 mm deep

## Print / process notes

- FDM, 0.4 mm nozzle, 0.2 mm layers, 3 perimeters, 4 top/bottom layers
- Base: print open side up, no supports
- Lid: print flat, lip up, no supports
- As-printed tolerance about +/-0.25 mm; 0.25 mm mating clearance on the lip
- For injection moulding add 1-2 deg draft and re-check wall thickness

## Files

- `assembly.step`, `base.step`, `lid.step` - solid models
- `base.stl`, `lid.stl` - print files
- `base_outline.dxf` - 2D outline, standoffs and holes
- `drawing.pdf`, `drawing.png` - dimensioned A3 sheet
- `preview.png`, `exploded.png` - render previews
- `spec_sheet.md` - this document

## Checks

- none
