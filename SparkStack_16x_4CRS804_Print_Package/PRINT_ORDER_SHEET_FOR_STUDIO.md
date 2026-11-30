# 3D Print Production Specification & BOM (For Print Studio)

**Project:** Spark16 Cluster Monolith (16× NVIDIA DGX Spark + 4× MikroTik CRS804 Uniform Flat-Roofline Rack)  
**Units:** `1 STL unit = 1.0 mm` (3MF files are also pre-scaled in `millimeter` and pre-centered for `256 × 256 mm` enclosed FDM build plates)  
**Max Part Envelope:** `247.0 × 225.5 × 87.0 mm` (Fits standard `256 × 256 mm` Bambu Lab P1S / X1C / X1E / H2D plates, clearing the `[0..18, 0..28]` front-left cutter zone when shifted +8 mm in Y)  
**Supports Required:** **NONE (`Supports = OFF` on ALL 17 parts)** — all sockets use 45° conical roofs, all horizontal M3 cross-holes use 45° teardrops, and all split joints use vertical Z-extruded dovetails.

---

## 1. Mandatory Step-Zero Calibration (Print Before Full Batch!)

Because the modular stack relies on press-fit crush ribs (`0.10 mm/side` interference) and vertical sliding Z-dovetails (`0.16 mm/side` clearance), **please print ONLY these 4 small test coupons first (~30 g total)** in the chosen filament before launching the production run:

| ID | File (`stl/` or `3mf/`) | Qty | Size (mm) | Verification Check |
| :--- | :--- | :---: | :---: | :--- |
| `00a` | `00a_calibration_coupon_spark_joint` | **2** | `22.0 × 22.0 × 39.0` | Stack the 2 pieces vertically: tenon should press firmly into socket by hand and hold without wobble. |
| `00b` | `00b_calibration_coupon_crs804_dovetail` | **2** | `16.6 × 28.5 × 39.0` | Slide the 2 pieces together vertically along the Z-dovetail AND test-stack vertically. Should slide smoothly by hand with zero play. |

> **Adjustment rule if needed:** If the Z-dovetail or tenon is too tight on your specific filament profile, set **X-Y Hole Compensation = `+0.05 mm`** (or X-Y Contour Compensation = `-0.04 mm`) in Bambu Studio / OrcaSlicer.

---

## 2. Material & Slicer Settings

* **Recommended Material (Primary):** **Matte / Satin ASA** (preferred — low gloss hides layer lines, high heat deflection ~98–105 °C, ~0.6% shrinkage already compensated in CAD clearances) or **ABS**.
  * *Recommended Color Scheme:* Architectural Off-White / Warm Grey (or Matte Charcoal Black) for `01`–`09`, `11`, `14`; Dark Charcoal / Black for `15` (rear power-brick docks); Brass/Gold or matching color for `10`, `12`, `13` (portal-frame bridge clips).
  * *Alternative Material (if non-enclosed farm):* **High-Temp PETG / PETG-CF** *(Do **NOT** use PLA — sustained 80 °C+ AI cluster exhaust will soften and creep PLA under load).*
* **Nozzle:** `0.4 mm`
* **Layer Height:** `0.20 mm` (`0.20 mm` first layer)
* **Wall Loops (Perimeters):** **`4 walls`** (mandatory for column & tenon structural stiffness)
* **Top / Bottom Shell Layers:** `5 top` / `5 bottom` (`1.0 mm` shell)
* **Infill:** **`25% – 30% Gyroid` or `Cubic`**
* **Supports:** **`Disabled / OFF` on every part**
* **Bed Adhesion (ASA / ABS):** Enclosed chamber, `100–105 °C` textured PEI plate, `10–15%` cooling fan, **`5 mm` outer brim** (or mouse-ear brims on corners) for `01`–`09` and `15`. Allow bed to cool below `45 °C` before part removal.

---

## 3. Complete Bill of Materials (90 Printed Pieces Total, ~5.19 kg ASA)

| ID | File Name (`stl/` or `3mf/`) | Qty | Envelope (X × Y × Z mm) | Est. Unit Mass (ASA) | Est. Subtotal | Print Orientation |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `00a` | `00a_calibration_coupon_spark_joint` | **2** | `22.0 × 22.0 × 39.0` | 8.1 g | 16.2 g | As exported (`Z=0` flat on bed) |
| `00b` | `00b_calibration_coupon_crs804_dovetail` | **2** | `16.6 × 28.5 × 39.0` | 6.8 g | 13.6 g | As exported (`Z=0` flat on bed) |
| `01` | `01_spark_base` | **4** | `205.0 × 205.0 × 21.0` | 98.0 g | 392.0 g | As exported (tenons pointing UP) |
| `02` | `02_spark_tier_pinned` | **16** | `200.0 × 200.0 × 87.0` | 131.6 g | 2,105.6 g | As exported (posts & tenons pointing UP) |
| `03` | `03_spark_cap` | **4** | `196.0 × 196.0 × 20.4` | 143.3 g | 573.2 g | As exported (sockets opening DOWN on bed) |
| `04` | `04_crs804_base_front` | **1** | `247.0 × 225.5 × 21.0` | 78.4 g | 78.4 g | As exported (shift Y `+8 mm` on 256 plate) |
| `05` | `05_crs804_base_rear` | **1** | `247.0 × 221.0 × 21.0` | 77.4 g | 77.4 g | As exported (shift Y `+8 mm` on 256 plate) |
| `06` | `06_crs804_tier_front` | **4** | `245.6 × 223.0 × 87.0` | 105.5 g | 422.0 g | As exported (shift Y `+8 mm` on 256 plate) |
| `07` | `07_crs804_tier_rear` | **4** | `245.6 × 218.5 × 87.0` | 98.6 g | 394.4 g | As exported (shift Y `+8 mm` on 256 plate) |
| `08` | `08_crs804_cap_front_flush` | **1** | `245.6 × 218.5 × 20.4` | 133.9 g | 133.9 g | As exported (sockets opening DOWN on bed) |
| `09` | `09_crs804_cap_rear` | **1** | `245.6 × 218.5 × 20.4` | 133.4 g | 133.4 g | As exported |
| `10` | `10_base_bridge_clip` | **8** | `66.0 × 21.0 × 7.5` | 3.0 g | 24.0 g | Batch on 1 plate (`Z=0` flat) |
| `11` | `11_leveling_foot_puck` | **10** | `19.0 × 19.0 × 4.8` | 0.7 g | 7.0 g | Batch on same plate as clips |
| `12` | `12_top_cap_tie_spark_to_spark` | **4** | `51.9 × 18.0 × 10.2` | 3.6 g | 14.4 g | As exported (bridge flat on bed, legs UP) |
| `13` | `13_top_cap_tie_spark_to_crs804` | **4** | `48.1 × 18.0 × 10.2` | 3.2 g | 12.8 g | As exported (bridge flat on bed, legs UP) |
| `14` | `14_post_cable_clip` | **20** | `23.0 × 37.5 × 14.0` | 3.8 g | 76.0 g | Batch on 1 plate (`Z=0` flat) |
| `15` | `15_power_brick_dock_4x` | **4** | `196.0 × 134.0 × 54.0` | 178.4 g | 713.6 g | As exported (fins pointing UP) |
| **TOTAL** | **17 Unique Files** | **90 pcs** | — | — | **~5,188 g (~5.19 kg)** | **~36–39 build plates total** |
