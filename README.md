# Spark16 — Modular 3D-Printable Cluster Rack for 16× NVIDIA DGX Spark + 4× MikroTik CRS804

<p align="center">
  <img src="SparkStack_16x_4CRS804_Print_Package/renders_and_drawings/render_01_hero_cluster_perspective.png" alt="Spark16 Hero Perspective" width="100%">
</p>

A uniform-roofline, zero-support, 3D-printable desktop cluster rack engineered for **16× NVIDIA DGX Spark** nodes (`4 × 4` columns) and **4× MikroTik CRS804-4DDQ-hRM** 400G switches (`1 × 4` center spine), extending the architectural design language and joint geometry of [**Enntity/sparkstack** (v3.0)](https://github.com/Enntity/sparkstack).

Every single printed component fits inside **`247.0 × 225.5 × 87.0 mm`** — 100% printable on standard **`256 × 256 mm`** enclosed FDM build plates (Bambu Lab P1S / X1C / X1E / H2D, Voron, Prusa, etc.) in **ASA** or **ABS** with **zero supports required**.

---

## Architecture Overview

- **Uniform `334.4 mm` Flat-Roofline Monolith (`4 + 4 + [4×CRS804] + 4 + 4`):**
  - **Columns 1, 2, 4, 5:** Four 4-high `SparkStack` columns (`4 × 4 = 16` DGX Spark bays, `334.4 mm` top height)
  - **Column 3 (Center Network Spine):** Four-high `SwitchStack` column housing up to **4× MikroTik CRS804-4DDQ-hRM** (`16× 400G QSFP56-DD` = `32× 200G` breakout links — supporting full dual-rail `2×200G` fabric or Leaf-Spine across all 16 nodes), sharing the exact `76.0 mm` vertical tier rhythm and `334.4 mm` roofline
- **Closed Portal-Frame Rigidity:** Adjacent columns lock together at the bottom via **8× Base Bridge Clips** (`8.0 mm` architectural shadow gap, flush front facade) and at the `334.4 mm` roofline via **8× Top-Cap U-Ties**, uniting all 5 towers into one rigid frame.
- **Hidden Rear Power-Brick Courtyards:** Because the central CRS804 spine (`442 mm` deep) extends `237 mm` deeper than the flanking Spark columns (`205 mm` deep), it creates two concealed rear courtyards behind Columns 1–2 and 4–5: a `93 mm` open exhaust plenum behind the Spark heatsinks, followed by **4× vertical 4-bay convection docks (16 slots total)** hiding all **16× 240W power bricks** out of sight from the front.
- **Toolless Hot-Slide Expansion & Maintenance:** Lifting any individual DGX Spark or CRS804 switch `6 mm` clears its front corner stops, allowing drop-in expansion (e.g. starting with 15 Sparks + 2 CRS804s and sliding in additional units later) without unstacking upper tiers or top ties.

| Rear Courtyard & 4× CRS804 Hot-Swap Spine | 4-Tier SwitchStack Structure & Flush Cap |
| :---: | :---: |
| ![](SparkStack_16x_4CRS804_Print_Package/renders_and_drawings/render_02_rear_courtyard_perspective.png) | ![](SparkStack_16x_4CRS804_Print_Package/renders_and_drawings/render_03_center_spine_4x_crs804_detail.png) |

| Orthographic Elevation & Plan Blueprint (mm) | Complete Printable STL Catalog |
| :---: | :---: |
| ![](SparkStack_16x_4CRS804_Print_Package/renders_and_drawings/render_04_engineering_blueprint_mm.png) | ![](SparkStack_16x_4CRS804_Print_Package/renders_and_drawings/render_05_printable_parts_catalog.png) |

---

## Ready-to-Print Package

All ready-to-slice files and production sheets live in [`SparkStack_16x_4CRS804_Print_Package/`](SparkStack_16x_4CRS804_Print_Package/) and are also bundled in [`SparkStack_16x_4CRS804_Studio_Upload.zip`](SparkStack_16x_4CRS804_Studio_Upload.zip):

- **`stl/`** — 17 watertight, single-shell binary STLs (`1 unit = 1.0 mm`)
- **`3mf/`** — 17 pre-centered `3MF` files ready for Bambu Studio / OrcaSlicer (`256 × 256 mm` plate safe zone)
- **`PRINT_ORDER_SHEET_FOR_STUDIO.md`** — Turnkey print specification & calibration checklist for 3D print farms
- **`bom_print_list.csv`** — Spreadsheet BOM with quantities, bounding boxes, slicer settings, and filament mass estimates
- **`ASSEMBLY_AND_HARDWARE_GUIDE_CN.md`** — Step-by-step assembly, optional M3 pin list, and cable/power routing guide

### Bill of Materials (90 Printed Pieces Total, ~5.19 kg ASA)

| ID | File (`stl/` & `3mf/`) | Qty | Dimensions `X × Y × Z` (mm) | Est. Unit (ASA) | Subtotal | Notes |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `00a` | `00a_calibration_coupon_spark_joint` | **2** | `22.0 × 22.0 × 39.0` | 8.1 g | 16.2 g | **Print first:** Spark tenon/socket crush-rib fit coupon |
| `00b` | `00b_calibration_coupon_crs804_dovetail` | **2** | `16.6 × 28.5 × 39.0` | 6.8 g | 13.6 g | **Print first:** CRS804 Z-dovetail + tenon fit coupon |
| `01` | `01_spark_base` | **4** | `205.0 × 205.0 × 21.0` | 98.0 g | 392.0 g | SparkStack v3.0 Base (Cols 1, 2, 4, 5) |
| `02` | `02_spark_tier_pinned` | **16** | `200.0 × 200.0 × 87.0` | 131.6 g | 2,105.6 g | SparkStack v3.0 Tier with M3 pin bore (`4 × 4` bays) |
| `03` | `03_spark_cap` | **4** | `196.0 × 196.0 × 20.4` | 143.3 g | 573.2 g | SparkStack v3.0 Top Cap (Cols 1, 2, 4, 5) |
| `04` | `04_crs804_base_front` | **1** | `247.0 × 225.5 × 21.0` | 78.4 g | 78.4 g | SwitchStack Base — Front Half |
| `05` | `05_crs804_base_rear` | **1** | `247.0 × 221.0 × 21.0` | 77.4 g | 77.4 g | SwitchStack Base — Rear Half |
| `06` | `06_crs804_tier_front` | **4** | `245.6 × 223.0 × 87.0` | 105.5 g | 422.0 g | SwitchStack CRS804 Tier — Front Half (`4×` switches) |
| `07` | `07_crs804_tier_rear` | **4** | `245.6 × 218.5 × 87.0` | 98.6 g | 394.4 g | SwitchStack CRS804 Tier — Rear Half (`4×` switches) |
| `08` | `08_crs804_cap_front_flush` | **1** | `245.6 × 218.5 × 20.4` | 133.9 g | 133.9 g | Flush SwitchStack Front Top Cap (`SwitchStack`) |
| `09` | `09_crs804_cap_rear` | **1** | `245.6 × 218.5 × 20.4` | 133.4 g | 133.4 g | Ventilated SwitchStack Rear Top Cap |
| `10` | `10_base_bridge_clip` | **8** | `66.0 × 21.0 × 7.5` | 3.0 g | 24.0 g | Bottom inter-column `8.0 mm` gap & flush-facade clip |
| `11` | `11_leveling_foot_puck` | **10** | `19.0 × 19.0 × 4.8` | 0.7 g | 7.0 g | `2.5 mm` leveling foot puck for outer/rear base sockets |
| `12` | `12_top_cap_tie_spark_to_spark` | **4** | `51.9 × 18.0 × 10.2` | 3.6 g | 14.4 g | Roofline top-cap U-tie (Col 1↔2 & Col 4↔5) |
| `13` | `13_top_cap_tie_spark_to_crs804` | **4** | `48.1 × 18.0 × 10.2` | 3.2 g | 12.8 g | Roofline top-cap U-tie (Col 2↔3 & Col 3↔4) |
| `14` | `14_post_cable_clip` | **20** | `23.0 × 37.5 × 14.0` | 3.8 g | 76.0 g | Snap-on rear post DAC + USB-C cable organizer clip |
| `15` | `15_power_brick_dock_4x` | **4** | `196.0 × 134.0 × 54.0` | 178.4 g | 713.6 g | 4-bay vertical convection dock for 240W bricks (16 slots) |

---

## Printing & Slicer Requirements

- **Material:** **ASA** (recommended) or **ABS** in an enclosed chamber (`100–105 °C` textured PEI bed, `250–255 °C` nozzle, `10–15%` fan, `5 mm` outer brim on large frames). High-temp **PETG / PETG-CF** is also supported. **Do not use PLA** (sustained cluster exhaust heat causes PLA creep).
- **Process:** `0.4 mm` nozzle, `0.20 mm` layer height, **`4 wall loops`**, `5 top / 5 bottom` layers, **`25–30% Gyroid` infill**, **`Supports = OFF`**.
- **Step-Zero Calibration:** Print 2× `00a` and 2× `00b` (~30 g total) first to verify vertical press-fit crush ribs and vertical Z-dovetail slide clearance on your printer/filament before running the full batch.

---

## Rebuilding From Parametric Source

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 1. Generate all STLs, 3MFs, CSV, and BOM manifest
.venv/bin/python generate_cluster_rack.py

# 2. Validate 100% closed, watertight, single-shell STL topology
.venv/bin/python validate_stl.py SparkStack_16x_4CRS804_Print_Package/stl/*.stl

# 3. Run 3D boolean interference/overhang audit and regenerate renders
.venv/bin/python verify_and_render.py
```

---

## Credits & License

- Derived from and mechanically compatible with [**Enntity/sparkstack**](https://github.com/Enntity/sparkstack) (v3.0), which provides the core DGX Spark base, pinned tier, top cap, slicer profiles, and STL watertightness validator (`upstream_sparkstack_v3/`).
- Released under the same [**CC BY-NC-SA 4.0**](LICENSE) license (Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International).
- Independent community accessory; not affiliated with, endorsed by, or sponsored by NVIDIA Corporation or MikroTik.
