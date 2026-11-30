# NodeMCU / ESP8266 Enclosure

**Project:** nodemcu_48x26  |  **Revision:** A  |  **Client:** Sample project
**Date:** 2026-12-01  |  **Units:** mm  |  **Status:** for review, not for production

## Board

- 48.0 x 26.0 mm, 1.6 mm thick
- Tallest component above PCB: 9.0 mm
- 4 mounting holes, 2.2 mm nominal

## Enclosure (external)

| Dimension | Value |
|---|---|
| Width x length x height | 59.8 x 37.8 x 22.1 mm |
| Wall / floor / lid | 2.0 / 1.6 / 2.4 mm |
| Interior height | 18.1 mm |
| PCB standoff height | 4.0 mm |
| Corner radius | 4.0 mm |
| Material volume | 16.8 cm3 |
| Estimated mass (PETG 1.27 g/cm3) | 21 g |

## Cutouts

| ID | Connector | Wall | Opening (mm) | Z centre (mm) |
|---|---|---|---|---|
| A | Micro-USB receptacle | -Y | 8.6 x 3.8 | 7.0 |
| B | JST-PH 2-pin | +Y | 5.6 x 4.1 | 7.4 |

## Hardware

- 4x M3 x 8 self-tapping screw, PCB to standoffs (3.2 mm pilot)
- 4x M3 x 10 socket head cap screw, lid to corner bosses
- 6.2 mm counterbore x 1.8 mm deep

## Print / process notes

- FDM, 0.4 mm nozzle, 0.2 mm layers, 3 perimeters, 4 top/bottom layers
- Base: print open side up, no supports
- Lid: print flat, lip up, no supports
- As-printed tolerance about +/-0.25 mm; 0.20 mm mating clearance on the lip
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
