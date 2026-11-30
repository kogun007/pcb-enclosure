# Raspberry Pi 4 / 5 Enclosure

**Project:** rpi_85x56  |  **Revision:** A  |  **Client:** Sample project
**Date:** 2026-12-01  |  **Units:** mm  |  **Status:** for review, not for production

## Board

- 85.0 x 56.0 mm, 1.6 mm thick
- Tallest component above PCB: 18.0 mm
- 4 mounting holes, 3.2 mm nominal

## Enclosure (external)

| Dimension | Value |
|---|---|
| Width x length x height | 98.6 x 69.6 x 34.1 mm |
| Wall / floor / lid | 2.4 / 2.0 / 3.0 mm |
| Interior height | 29.1 mm |
| PCB standoff height | 5.0 mm |
| Corner radius | 6.0 mm |
| Material volume | 58.5 cm3 |
| Estimated mass (PETG 1.27 g/cm3) | 74 g |

## Cutouts

| ID | Connector | Wall | Opening (mm) | Z centre (mm) |
|---|---|---|---|---|
| A | USB-C receptacle | -X | 9.8 x 4.4 | 8.2 |
| B | Micro-HDMI | -X | 7.8 x 4.0 | 8.2 |
| C | RJ45 jack | +X | 16.8 x 14.3 | 14.0 |
| D | USB-A receptacle | +X | 14.8 x 7.3 | 16.0 |
| E | USB-A receptacle | +X | 14.8 x 7.3 | 8.0 |
| F | SMA bulkhead | +Y | 7.2 x 7.2 | 10.0 |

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
