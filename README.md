# Spark16 v2 — Freestanding Modular 3D-Printable Racks with Full ConnectX-7 DAC & 1U C13 PDU System

<p align="center">
  <img src="SparkStack_16x_4CRS804_Print_Package/renders_and_drawings/render_01_hero_cluster_perspective.png" alt="Spark16 v2 Freestanding Multi-Tower System" width="100%">
</p>

A decoupled, freestanding, zero-support 3D-printable cluster rack and cabling/power management system for **16× NVIDIA DGX Spark** nodes and **4× MikroTik CRS804-4DDQ-hRM** 400G switches, built on the architectural design language and joint geometry of [**Enntity/sparkstack** (v3.0)](https://github.com/Enntity/sparkstack).

Unlike rigid bolted walls, **every tower, power-brick dock, and PDU cradle is a 100% independent, self-supporting freestanding module** (`334.4 mm` uniform tower roofline) — place them side-by-side with generous airflow spacing, split them across two sides of a desk, arrange them in two rows, or place the switch tower separately.

Every single printed part fits inside **`247.0 × 225.5 × 87.0 mm`** — 100% printable on standard **`256 × 256 mm`** enclosed FDM build plates (Bambu Lab P1S / X1C / X1E / H2D, Voron, Prusa, etc.) in **ASA** or **ABS** with **zero supports required**.

---

## Independent Modular Units & v2 Cabling/Power Enhancements

- **4× Standalone `SparkStack-4H` Towers (`205 × 205 × 334.4 mm` each):**
  - Each freestanding tower holds **4× NVIDIA DGX Spark** (`4 × 4 = 16` nodes total), resting on `Ø14 mm` corner pads (`< 3.5%` underside intake occlusion) with `31.4°` standalone tipping stability.
- **1× Standalone `SwitchStack-4H` Tower (`247 × 442 × 334.4 mm`):**
  - Holds up to **4× MikroTik CRS804-4DDQ-hRM** (`16× 400G QSFP56-DD` = `32× 200G` breakout ports — supporting full dual-rail `2×200G` fabric or Leaf-Spine across all 16 nodes), sharing the exact `76.0 mm` tier rhythm and `334.4 mm` roofline (`37.3°` lateral / `53.8°` longitudinal tipping stability).
- **8× Multi-Lane ConnectX-7 Rear Post Combs (`11_spark_rear_4way_dac_comb`, 2 per Spark Tower):**
  - Snap onto the rear SparkStack posts to route **4× `Ø9.2 mm` Twinax QSFP56/QSFP112 DAC lanes** plus **2× `Ø6.8 mm` 240W USB-C PD cords** per comb (`32` DAC lanes + `16` USB-C cords across the 4 towers), keeping stiff Twinax cables clear of rear exhaust vents and relieving port strain.
- **8× CRS804 Side R40 DAC Saddles & Breakout-Yoke Cradles (`12_crs804_side_dac_saddle`):**
  - Clip onto the left/right SwitchStack posts (`2` per switch tier) with flared `29 mm` open-top U-saddles to sweep front-plugged `400G QSFP56-DD → 2×200G` breakout DAC trunks cleanly to the rear courtyard above the `35–40 mm` minimum Twinax bend radius, plus an integrated rear `Ø8.8 mm` IEC C13 AC cord clip.
- **4× Precision `Delta ADP-240KB` 4-Bay Convection Docks (`13_adp240kb_brick_dock_4x`):**
  - Paired **1-to-1** with each 4-Spark tower (`16` vertical slots total). Precision `25.4 mm` wide bays hold the `162 × 72 × 23.0 mm` 240W AC/DC bricks upright with dedicated `11.0 mm` twin-wall open air chimneys between adjacent bricks and full front/rear pass-through for IEC C5 AC and USB-C PD plugs.
- **4× Universal 1U IEC C13 Rack PDU Angled Stands (`14_pdu_1u_angled_stand`):**
  - Two pairs of `25°` angled desktop cradles support **2× standard 19-inch 1U (`44.4 mm`) 12-way IEC C13 aluminum PDUs** (`44–58 mm` body depth, optional M4/M5 rack-ear slots) behind the brick docks for clean A/B dual-circuit power distribution (`16× C14→C5` brick jumpers + `8× C14→C13` dual-PSU switch jumpers = `24` outlets total, zero bulky consumer power strips).
- **Toolless Hot-Slide Access:** Lifting any individual DGX Spark or CRS804 switch `6 mm` clears its front corner stops, allowing single-unit front insertion or removal without unstacking upper tiers.

| Standalone Towers & v2 Routing Hardware | Rear Courtyard: DAC Lanes, Brick Docks & Dual 1U C13 PDUs |
| :---: | :---: |
| ![](SparkStack_16x_4CRS804_Print_Package/renders_and_drawings/render_03_standalone_towers_detail.png) | ![](SparkStack_16x_4CRS804_Print_Package/renders_and_drawings/render_02_rear_courtyard_perspective.png) |

| Elevation & Rear Cabling/PDU Blueprint (mm) | Complete 16-Part Printable STL Catalog |
| :---: | :---: |
| ![](SparkStack_16x_4CRS804_Print_Package/renders_and_drawings/render_04_engineering_blueprint_mm.png) | ![](SparkStack_16x_4CRS804_Print_Package/renders_and_drawings/render_05_printable_parts_catalog.png) |

---

## Ready-to-Print Package

All ready-to-slice files and production sheets live in [`SparkStack_16x_4CRS804_Print_Package/`](SparkStack_16x_4CRS804_Print_Package/) and are also bundled in [`SparkStack_16x_4CRS804_Studio_Upload.zip`](SparkStack_16x_4CRS804_Studio_Upload.zip):

- **`stl/`** — 16 watertight, single-shell binary STLs (`1 unit = 1.0 mm`)
- **`3mf/`** — 16 pre-centered `3MF` files ready for Bambu Studio / OrcaSlicer (`256 × 256 mm` plate safe zone)
- **`PRINT_ORDER_SHEET_FOR_STUDIO.md`** — Turnkey print specification & calibration checklist for 3D print farms
- **`bom_print_list.csv`** — Spreadsheet BOM with quantities, bounding boxes, slicer settings, and filament mass estimates
- **`ASSEMBLY_AND_HARDWARE_GUIDE_CN.md`** — Step-by-step assembly, ConnectX-7 DAC routing, and A/B dual-PDU power topology guide

### Bill of Materials (88 Printed Pieces across 16 Unique Files, ~5.87 kg ASA)

| ID | File (`stl/` & `3mf/`) | Qty | Dimensions `X × Y × Z` (mm) | Est. Unit (ASA) | Subtotal | Notes |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `00a` | `00a_calibration_coupon_spark_joint` | **2** | `22.0 × 22.0 × 39.0` | 8.1 g | 16.2 g | **Print first:** Spark tenon/socket crush-rib fit coupon |
| `00b` | `00b_calibration_coupon_crs804_dovetail` | **2** | `16.6 × 28.5 × 39.0` | 6.8 g | 13.6 g | **Print first:** CRS804 Z-dovetail + tenon fit coupon |
| `01` | `01_spark_base` | **4** | `205.0 × 205.0 × 21.0` | 98.0 g | 392.0 g | Standalone SparkStack Base (1 per 4-high Spark tower) |
| `02` | `02_spark_tier_pinned` | **16** | `200.0 × 200.0 × 87.0` | 131.6 g | 2,105.6 g | SparkStack Tier with M3 pin bore (`4 × 4` bays) |
| `03` | `03_spark_cap` | **4** | `196.0 × 196.0 × 20.4` | 143.3 g | 573.2 g | Standalone SparkStack Top Cap (1 per Spark tower) |
| `04` | `04_crs804_base_front` | **1** | `247.0 × 225.5 × 21.0` | 78.4 g | 78.4 g | Standalone SwitchStack Base — Front Half |
| `05` | `05_crs804_base_rear` | **1** | `247.0 × 221.0 × 21.0` | 77.4 g | 77.4 g | Standalone SwitchStack Base — Rear Half |
| `06` | `06_crs804_tier_front` | **4** | `245.6 × 223.0 × 87.0` | 105.5 g | 422.0 g | SwitchStack CRS804 Tier — Front Half (`4×` switches) |
| `07` | `07_crs804_tier_rear` | **4** | `245.6 × 218.5 × 87.0` | 98.6 g | 394.4 g | SwitchStack CRS804 Tier — Rear Half (`4×` switches) |
| `08` | `08_crs804_cap_front_flush` | **1** | `245.6 × 218.5 × 20.4` | 133.9 g | 133.9 g | Flush SwitchStack Front Top Cap (`SwitchStack`) |
| `09` | `09_crs804_cap_rear` | **1** | `245.6 × 218.5 × 20.4` | 133.4 g | 133.4 g | Ventilated SwitchStack Rear Top Cap |
| `10` | `10_standalone_foot_puck` | **24** | `19.0 × 19.0 × 4.8` | 0.7 g | 16.8 g | `2.5 mm` foot pucks (`4` per Spark tower + `8` on Switch tower) |
| `11` | `11_spark_rear_4way_dac_comb` | **8** | `23.2 × 77.6 × 16.0` | 9.2 g | 73.6 g | Multi-lane rear post comb (`4× Ø9.2 mm` DAC + `2×` USB-C; `2`/tower) |
| `12` | `12_crs804_side_dac_saddle` | **8** | `57.2 × 47.0 × 24.0` | 16.3 g | 130.4 g | CRS804 side U-saddle for 400G DAC bend-radius & yoke + C13 clip |
| `13` | `13_adp240kb_brick_dock_4x` | **4** | `184.0 × 144.0 × 60.0` | 234.8 g | 939.2 g | Precision `25.4 mm` 4-bay vertical dock for `ADP-240KB` 240W bricks |
| `14` | `14_pdu_1u_angled_stand` | **4** | `144.0 × 107.6 × 28.0` | 93.6 g | 374.4 g | `25°` angled cradle for universal 1U IEC C13 Rack PDUs (`2` per PDU) |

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
