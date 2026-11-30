#!/usr/bin/env python3
"""
Full 3D Verification & Studio Renders for Spark16 Freestanding Multi-Tower Edition
==================================================================================
Renders the 5 independent, separated freestanding towers (4x 4-Spark Towers +
1x 4-CRS804 Switch Tower + 4x Independent 4-Brick Docks) with clean breathing room
between every standalone unit.
"""

import glob
import math
import os

from manifold3d import Manifold
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh

import generate_cluster_rack as gcr
from generate_cluster_rack import P, Y_SPLIT, Y_TIER_REAR, Y_BASE_REAR


def check_overhangs(stl_dir):
    print("=== Overhang & Printability Audit (Threshold: >52 deg downward, z > 0.25 mm) ===")
    cos_lim = -math.cos(math.radians(38.0))
    for path in sorted(glob.glob(os.path.join(stl_dir, "*.stl"))):
        tm = trimesh.load_mesh(path, file_type="stl", process=True)
        tri_v = tm.vertices[tm.faces]
        z_cent = tri_v[:, :, 2].mean(axis=1)
        areas = tm.area_faces
        nz = tm.face_normals[:, 2]
        total_area = float(areas.sum())
        bed_area = float(areas[(z_cent < 0.08) & (nz < -0.95)].sum())
        over_area = float(areas[(z_cent > 0.25) & (nz < cos_lim)].sum())
        pct = 100.0 * over_area / max(total_area, 1e-6)
        print(f"  {os.path.basename(path):44s} | bed contact: {bed_area:7.0f} mm² | overhang: {pct:5.2f}%")


def stl_to_world_trimesh(stl_path, target_xy_center, target_z_min):
    tm = trimesh.load_mesh(stl_path, file_type="stl", process=True)
    vmin, vmax = tm.bounds
    shift = np.array([
        target_xy_center[0] - 0.5 * (vmin[0] + vmax[0]),
        target_xy_center[1] - 0.5 * (vmin[1] + vmax[1]),
        target_z_min - vmin[2],
    ])
    tm.apply_translation(shift)
    return tm


def build_world_scene(stl_dir):
    """
    Place all 5 independent freestanding towers with generous ~55–65 mm open air gaps
    so every tower clearly reads and functions as an independent movable unit!
    """
    gap_outer = 55.0        # generous 55 mm gap between neighboring Spark towers
    gap_center = 68.0       # generous 68 mm gap around the central 4-CRS804 SwitchStack tower

    x_c3 = 0.0
    x_c4 = P["SW_BASE_W"] / 2.0 + gap_center + P["SPARK_BASE"] / 2.0        # +294.0
    x_c5 = x_c4 + P["SPARK_BASE"] + gap_outer                               # +554.0
    x_c2 = -x_c4                                                            # -294.0
    x_c1 = -x_c5                                                            # -554.0

    scene_items = []

    COL_RACK = (0.91, 0.92, 0.94, 1.0)
    COL_SPARK = (0.72, 0.61, 0.41, 1.0)
    COL_SPARK_FACE = (0.22, 0.20, 0.17, 1.0)
    COL_SW = (0.19, 0.22, 0.26, 1.0)
    COL_FOOT = (0.25, 0.27, 0.30, 1.0)
    COL_DOCK = (0.30, 0.33, 0.37, 1.0)
    COL_BRICK = (0.14, 0.15, 0.17, 1.0)

    def add_spark_box(cx, cy, z0, idx):
        body = trimesh.creation.box(extents=(150.0, 150.0, 51.2))
        body.apply_translation((cx, cy, z0 + 25.6))
        scene_items.append((f"DGX_Spark_{idx:02d}", "spark_dev", body, COL_SPARK))
        grille = trimesh.creation.box(extents=(138.0, 2.5, 42.0))
        grille.apply_translation((cx, cy - 74.5, z0 + 25.6))
        scene_items.append((f"DGX_Grille_{idx:02d}", "decor", grille, COL_SPARK_FACE))

    def add_crs804_box(cx, z0, idx):
        body = trimesh.creation.box(extents=(218.0, 387.0, 44.0))
        body.apply_translation((cx, Y_SPLIT, z0 + 22.0))
        scene_items.append((f"CRS804_{idx}", "sw_dev", body, COL_SW))
        ports = trimesh.creation.box(extents=(190.0, 3.0, 28.0))
        ports.apply_translation((cx, -74.5, z0 + 22.0))
        scene_items.append((f"CRS804_Ports_{idx}", "decor", ports, (0.35, 0.58, 0.72, 1.0)))

    # 1. Four Freestanding 4-High SparkStack Towers
    spark_idx = 1
    for col_x in (x_c1, x_c2, x_c4, x_c5):
        scene_items.append(("spark_base", "rack",
                            stl_to_world_trimesh(os.path.join(stl_dir, "01_spark_base.stl"), (col_x, 0.0), 0.0),
                            COL_RACK))
        for fx in (-84.0, +84.0):
            for fy in (-84.0, +84.0):
                scene_items.append(("foot", "foot",
                                    stl_to_world_trimesh(os.path.join(stl_dir, "10_standalone_foot_puck.stl"),
                                                         (col_x + fx, fy), -2.5),
                                    COL_FOOT))
        z = P["BASE_T"]
        for _ in range(4):
            scene_items.append(("spark_tier", "rack",
                                stl_to_world_trimesh(os.path.join(stl_dir, "02_spark_tier_pinned.stl"), (col_x, 0.0), z),
                                COL_RACK))
            add_spark_box(col_x, 0.0, z + 13.0, spark_idx)
            spark_idx += 1
            z += P["PITCH"]
        scene_items.append(("spark_cap", "rack",
                            stl_to_world_trimesh(os.path.join(stl_dir, "03_spark_cap.stl"), (col_x, 0.0), z),
                            COL_RACK))

    # 2. One Freestanding 4-High CRS804 SwitchStack Tower
    d_dove = P["DOVE_DEPTH"]
    cy_base_f = 0.5 * (P["Y_BASE_FRONT"] + (Y_SPLIT + d_dove))
    cy_base_r = 0.5 * (Y_SPLIT + Y_BASE_REAR)
    cy_tier_f = 0.5 * (P["Y_TIER_FRONT"] + (Y_SPLIT + d_dove))
    cy_tier_r = 0.5 * (Y_SPLIT + Y_TIER_REAR)

    scene_items.append(("sw_base_f", "rack",
                        stl_to_world_trimesh(os.path.join(stl_dir, "04_crs804_base_front.stl"), (x_c3, cy_base_f), 0.0),
                        COL_RACK))
    scene_items.append(("sw_base_r", "rack",
                        stl_to_world_trimesh(os.path.join(stl_dir, "05_crs804_base_rear.stl"), (x_c3, cy_base_r), 0.0),
                        COL_RACK))
    for fx in (-105.0, +105.0):
        for fy in (-84.0, +84.0, Y_SPLIT + 22.0, Y_BASE_REAR - 18.5):
            scene_items.append(("foot", "foot",
                                stl_to_world_trimesh(os.path.join(stl_dir, "10_standalone_foot_puck.stl"),
                                                     (x_c3 + fx, fy), -2.5),
                                COL_FOOT))

    z_sw = P["BASE_T"]
    for s_i in range(1, 5):
        scene_items.append((f"sw_tier_{s_i}_f", "rack",
                            stl_to_world_trimesh(os.path.join(stl_dir, "06_crs804_tier_front.stl"), (x_c3, cy_tier_f), z_sw),
                            COL_RACK))
        scene_items.append((f"sw_tier_{s_i}_r", "rack",
                            stl_to_world_trimesh(os.path.join(stl_dir, "07_crs804_tier_rear.stl"), (x_c3, cy_tier_r), z_sw),
                            COL_RACK))
        add_crs804_box(x_c3, z_sw + 13.0, s_i)
        z_sw += P["PITCH"]

    scene_items.append(("sw_cap_f", "rack",
                        stl_to_world_trimesh(os.path.join(stl_dir, "08_crs804_cap_front_flush.stl"),
                                             (x_c3, cy_tier_f), z_sw),
                        COL_RACK))
    scene_items.append(("sw_cap_r", "rack",
                        stl_to_world_trimesh(os.path.join(stl_dir, "09_crs804_cap_rear.stl"),
                                             (x_c3, cy_tier_r), z_sw),
                        COL_RACK))

    # 3. Four Independent 4-Brick Convection Docks (1 behind each freestanding 4-Spark Tower)
    brick_cnt = 0
    for col_x in (x_c1, x_c2, x_c4, x_c5):
        dock_y = 258.0
        scene_items.append(("brick_dock", "dock",
                            stl_to_world_trimesh(os.path.join(stl_dir, "12_power_brick_dock_4x.stl"), (col_x, dock_y), 0.0),
                            COL_DOCK))
        slot_w, fin_t = P["BRICK_THICK_SLOT"], 7.0
        x_start = col_x - 0.5 * (4 * slot_w + 5 * fin_t)
        for bi in range(4):
            bx = x_start + fin_t + bi * (slot_w + fin_t) + slot_w / 2.0
            b_box = trimesh.creation.box(extents=(31.0, 155.0, 74.0))
            b_box.apply_translation((bx, dock_y, 8.0 + 37.0))
            scene_items.append((f"Brick_{brick_cnt + 1:02d}", "brick", b_box, COL_BRICK))
            brick_cnt += 1

    return scene_items, (x_c1, x_c2, x_c3, x_c4, x_c5)


def check_device_collisions():
    print("\n=== Exact 3D Boolean Interference & Clearance Verification ===")
    tier_f = gcr.build_sw_half_tier(is_front=True)
    tier_r = gcr.build_sw_half_tier(is_front=False)
    base_f = gcr.build_crs804_base_half(is_front=True)
    base_r = gcr.build_crs804_base_half(is_front=False)
    cap_f = gcr.build_crs804_cap_front_flush()
    cap_r = gcr.build_crs804_cap_rear()

    for label, mf, mr in [
        ("SwitchStack Base Front <-> Rear", base_f, base_r),
        ("SwitchStack Tier Front <-> Rear", tier_f, tier_r),
        ("SwitchStack Flush Cap Front <-> Rear", cap_f, cap_r),
    ]:
        inter = (mf ^ mr).volume()
        print(f"  {label:40s} | overlap volume: {inter:8.4f} mm³ -> {'PASS' if inter < 0.01 else 'COLLISION!'}")
        assert inter < 0.01

    sw_box = Manifold.cube((218.0, 387.0, 44.0)).translate((-109.0, P["Y_DEV_FRONT"], 13.02))
    full_tier_1 = tier_f + tier_r
    full_tier_2 = full_tier_1.translate((0.0, 0.0, P["PITCH"]))
    full_cap = (cap_f + cap_r).translate((0.0, 0.0, P["PITCH"]))

    for label, rack_part in [
        ("CRS804 vs Switch Tier", full_tier_1),
        ("CRS804 vs Upper Switch Tier", full_tier_2),
        ("CRS804 #4 vs Flush Top Cap", full_cap),
    ]:
        inter = (sw_box ^ rack_part).volume()
        print(f"  {label:40s} | overlap volume: {inter:8.4f} mm³ -> {'PASS' if inter < 0.01 else 'COLLISION!'}")
        assert inter < 0.01

    sw_extract = Manifold.cube((218.0, 600.0, 44.0)).translate((-109.0, -400.0, 19.25))
    inter_ext = (sw_extract ^ full_tier_1).volume() + (sw_extract ^ full_tier_2).volume() + (sw_extract ^ full_cap).volume()
    print(f"  {'CRS804 Front-Slide Removal Path':40s} | overlap: {inter_ext:8.4f} mm³ -> "
          f"{'PASS (Hot-removable without unstacking!)' if inter_ext < 0.01 else 'BLOCKED!'}")
    assert inter_ext < 0.01


def shade_mesh_collection(tm, base_rgba, light_dir=(0.42, -0.68, 0.60)):
    tris = tm.vertices[tm.faces]
    normals = tm.face_normals
    ld = np.asarray(light_dir, dtype=np.float64)
    ld /= np.linalg.norm(ld)
    ld2 = np.array([-0.55, -0.35, 0.75])
    ld2 /= np.linalg.norm(ld2)

    diff1 = np.clip(normals @ ld, 0.0, 1.0)
    diff2 = np.clip(normals @ ld2, 0.0, 1.0)
    intensity = 0.36 + 0.50 * diff1 + 0.18 * diff2
    rgb = np.clip(np.outer(intensity, base_rgba[:3]), 0.0, 1.0)
    rgba = np.column_stack([rgb, np.full(len(tm.faces), base_rgba[3])])
    coll = Poly3DCollection(tris, facecolors=rgba, edgecolors="none", linewidths=0.0, antialiased=True)
    coll.set_zsort("average")
    return coll


def set_equal_3d(ax, bounds_min, bounds_max, zoom=1.0):
    ctr = 0.5 * (bounds_min + bounds_max)
    span = 0.5 * float(np.max(bounds_max - bounds_min)) / zoom
    ax.set_xlim(ctr[0] - span, ctr[0] + span)
    ax.set_ylim(ctr[1] - span, ctr[1] + span)
    ax.set_zlim(ctr[2] - span * 0.48, ctr[2] + span * 0.48)
    ax.set_box_aspect((1.0, 1.0, 0.48))


def render_views(scene_items, col_xs, stl_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    plt.rcParams["font.sans-serif"] = ["Arial", "Helvetica", "DejaVu Sans"]
    x_c1, x_c2, x_c3, x_c4, x_c5 = col_xs

    # --- 1. Hero 3/4 Studio Render of 5 Freestanding Towers ---
    fig = plt.figure(figsize=(16, 8.2), dpi=180, facecolor="#14171c")
    ax = fig.add_subplot(111, projection="3d", facecolor="#14171c")
    ax.set_position([0.0, 0.0, 1.0, 0.90])
    ax.set_axis_off()
    for _, _, tm, rgba in scene_items:
        ax.add_collection3d(shade_mesh_collection(tm, rgba))
    set_equal_3d(ax, np.array([-660, -110, -5]), np.array([660, 340, 345]), zoom=1.42)
    ax.view_init(elev=21, azim=-62)
    fig.suptitle("Spark16 Freestanding Multi-Tower System — 4× Spark Towers + 1× CRS804 Tower",
                 color="#f2f4f8", fontsize=17, fontweight="bold", y=0.96)
    fig.text(0.5, 0.915,
             "5 Independent Movable Towers (16× DGX Spark + 4× CRS804)  •  Place Anywhere on Desk, Two-Row, or Separate Shelves",
             color="#9aa4b2", fontsize=11, ha="center")
    hero_path = os.path.join(out_dir, "render_01_hero_cluster_perspective.png")
    fig.savefig(hero_path, bbox_inches="tight", pad_inches=0.12, facecolor=fig.get_facecolor())
    plt.close(fig)

    # --- 2. Rear Perspective View ---
    fig = plt.figure(figsize=(16, 8.2), dpi=170, facecolor="#14171c")
    ax = fig.add_subplot(111, projection="3d", facecolor="#14171c")
    ax.set_position([0.0, 0.0, 1.0, 0.90])
    ax.set_axis_off()
    for _, _, tm, rgba in scene_items:
        ax.add_collection3d(shade_mesh_collection(tm, rgba, light_dir=(-0.45, 0.72, 0.52)))
    set_equal_3d(ax, np.array([-660, -110, -5]), np.array([660, 340, 345]), zoom=1.42)
    ax.view_init(elev=25, azim=128)
    fig.suptitle("Rear View — Standalone 4× CRS804 Tower & 4× Independent 4-Brick Convection Docks",
                 color="#f2f4f8", fontsize=16, fontweight="bold", y=0.96)
    fig.text(0.5, 0.915,
             "1 Dedicated 4-Brick Dock Per 4-Spark Tower (16 Bricks Total)  •  360° Open Airflow Around Every Freestanding Tower",
             color="#9aa4b2", fontsize=10.5, ha="center")
    rear_path = os.path.join(out_dir, "render_02_rear_courtyard_perspective.png")
    fig.savefig(rear_path, bbox_inches="tight", pad_inches=0.12, facecolor=fig.get_facecolor())
    plt.close(fig)

    # --- 3. Pair Detail: 1 Standalone 4-Spark Tower Beside 1 Standalone 4-CRS804 SwitchStack Tower ---
    fig = plt.figure(figsize=(14, 7.8), dpi=170, facecolor="#181b20")
    ax1 = fig.add_subplot(121, projection="3d", facecolor="#181b20")
    ax2 = fig.add_subplot(122, projection="3d", facecolor="#181b20")
    for ax in (ax1, ax2):
        ax.set_axis_off()

    for lbl, cat, tm, rgba in scene_items:
        cx = 0.5 * (tm.bounds[0][0] + tm.bounds[1][0])
        if abs(cx - x_c2) < 120.0 and cat in ("rack", "spark_dev", "decor", "foot"):
            # Translate x_c2 -> 0 for clean solo view of 1 Spark Tower
            t_copy = tm.copy()
            t_copy.apply_translation((-x_c2, 0.0, 0.0))
            ax1.add_collection3d(shade_mesh_collection(t_copy, rgba, light_dir=(0.35, -0.80, 0.48)))
        if abs(cx) < 135.0:
            ax2.add_collection3d(shade_mesh_collection(tm, rgba, light_dir=(0.35, -0.80, 0.48)))

    set_equal_3d(ax1, np.array([-135, -135, 0]), np.array([135, 135, 345]), zoom=0.92)
    ax1.view_init(elev=18, azim=-62)
    ax1.set_title("Standalone SparkStack-4H Tower (×4 Units)\n205 × 205 × 334.4 mm  •  4× DGX Spark Each",
                  color="#e6eaf0", fontsize=11.5, pad=2)

    set_equal_3d(ax2, np.array([-140, -105, 0]), np.array([140, 345, 345]), zoom=1.28)
    ax2.view_init(elev=17, azim=-72)
    ax2.set_title("Standalone SwitchStack-4H Tower (×1 Unit)\n247 × 442 × 334.4 mm  •  4× MikroTik CRS804",
                  color="#e6eaf0", fontsize=11.5, pad=2)

    fig.tight_layout()
    detail_path = os.path.join(out_dir, "render_03_standalone_towers_detail.png")
    fig.savefig(detail_path, bbox_inches="tight", pad_inches=0.12, facecolor=fig.get_facecolor())
    plt.close(fig)

    # --- 4. Engineering Blueprint ---
    fig, (ax_f, ax_t) = plt.subplots(2, 1, figsize=(15, 10), dpi=170, facecolor="#ffffff",
                                     gridspec_kw={"height_ratios": [1.0, 1.15]})
    for ax in (ax_f, ax_t):
        ax.set_facecolor("#f8fafc")
        ax.grid(True, linestyle="--", linewidth=0.5, color="#cbd5e1", alpha=0.8)
        ax.set_aspect("equal")

    sorted_for_front = sorted(scene_items, key=lambda it: -0.5 * (it[2].bounds[0][1] + it[2].bounds[1][1]))
    for draw_idx, (lbl, cat, tm, rgba) in enumerate(sorted_for_front):
        b0, b1 = tm.bounds
        w, h = b1[0] - b0[0], b1[2] - b0[2]
        if cat == "rack":
            fc, ec, lw, alpha = "#e2e8f0", "#475569", 0.9, 0.85
        elif cat == "spark_dev":
            fc, ec, lw, alpha = "#d4af6a", "#785c22", 1.1, 0.96
        elif cat == "sw_dev":
            fc, ec, lw, alpha = "#334155", "#0f172a", 1.2, 0.96
        elif cat == "dock":
            fc, ec, lw, alpha = "#cbd5e1", "#64748b", 0.8, 0.45
        elif cat == "brick":
            fc, ec, lw, alpha = "#64748b", "#334155", 0.7, 0.35
        elif cat == "foot":
            fc, ec, lw, alpha = "#475569", "#1e293b", 0.7, 0.90
        else:
            continue
        ax_f.add_patch(plt.Rectangle((b0[0], b0[2]), w, h, facecolor=fc, edgecolor=ec, lw=lw,
                                     alpha=alpha, zorder=2 + draw_idx * 0.01))

    for lbl, cat, tm, rgba in scene_items:
        b0, b1 = tm.bounds
        w, d = b1[0] - b0[0], b1[1] - b0[1]
        if cat == "rack":
            fc, ec, lw, zord = "#e2e8f0", "#475569", 0.9, 2
        elif cat == "spark_dev":
            fc, ec, lw, zord = "#d4af6a", "#785c22", 1.1, 3
        elif cat == "sw_dev":
            fc, ec, lw, zord = "#334155", "#0f172a", 1.2, 3
        elif cat == "dock":
            fc, ec, lw, zord = "#cbd5e1", "#64748b", 0.9, 2
        elif cat == "brick":
            fc, ec, lw, zord = "#475569", "#1e293b", 0.8, 3
        elif cat == "foot":
            fc, ec, lw, zord = "#64748b", "#1e293b", 0.6, 1
        else:
            continue
        ax_t.add_patch(plt.Rectangle((b0[0], b0[1]), w, d, facecolor=fc, edgecolor=ec, lw=lw, alpha=0.84, zorder=zord))

    ax_f.axhline(334.4, color="#2563eb", linestyle="--", lw=1.1, zorder=10)
    ax_f.set_xlim(-710, 710)
    ax_f.set_ylim(-25, 395)
    ax_f.set_ylabel("Height Z (mm)", fontsize=10, fontweight="bold")
    ax_f.set_title("Front Elevation — 5 Independent Freestanding Towers (All 334.4 mm Tall, Free Spacing)",
                   fontsize=12.5, fontweight="bold", color="#0f172a")
    for col_x, title in [
        (x_c1, "Tower 1 (Standalone)\n4× Spark (205×205 mm)"),
        (x_c2, "Tower 2 (Standalone)\n4× Spark (205×205 mm)"),
        (x_c3, "Switch Tower (Standalone)\n4× CRS804 (247×442 mm)"),
        (x_c4, "Tower 3 (Standalone)\n4× Spark (205×205 mm)"),
        (x_c5, "Tower 4 (Standalone)\n4× Spark (205×205 mm)"),
    ]:
        ax_f.text(col_x, 343, title, ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#1e293b")

    ax_t.set_xlim(-710, 710)
    ax_t.set_ylim(-145, 395)
    ax_t.set_xlabel("Example Linear Arrangement (mm) — Every Tower & Brick Dock Moves Independently",
                    fontsize=10, fontweight="bold")
    ax_t.set_ylabel("Depth Y (mm)", fontsize=10, fontweight="bold")
    ax_t.set_title("Top Plan View — Decoupled Freestanding Pods (4× Spark Towers + 1× Switch Tower + 4× Brick Docks)",
                   fontsize=12.5, fontweight="bold", color="#0f172a")

    fig.tight_layout()
    bp_path = os.path.join(out_dir, "render_04_engineering_blueprint_mm.png")
    fig.savefig(bp_path, bbox_inches="tight", dpi=170)
    plt.close(fig)

    # --- 5. Printable STL Catalog Sheet ---
    part_files = [
        ("00a_calibration_coupon_spark_joint.stl", "00a Spark Joint Test (×2)\n22×22×39 mm"),
        ("00b_calibration_coupon_crs804_dovetail.stl", "00b Switch Joint Test (×2)\n16.6×28.5×39 mm"),
        ("01_spark_base.stl", "01 Spark Base (×4)\n205×205×21 mm"),
        ("02_spark_tier_pinned.stl", "02 Spark Tier Pinned (×16)\n200×200×87 mm"),
        ("03_spark_cap.stl", "03 Spark Cap (×4)\n196×196×20.4 mm"),
        ("04_crs804_base_front.stl", "04 CRS804 Base Front (×1)\n247×225.5×21 mm"),
        ("05_crs804_base_rear.stl", "05 CRS804 Base Rear (×1)\n247×221×21 mm"),
        ("06_crs804_tier_front.stl", "06 CRS804 Tier Front (×4)\n245.6×223×87 mm"),
        ("07_crs804_tier_rear.stl", "07 CRS804 Tier Rear (×4)\n245.6×218.5×87 mm"),
        ("08_crs804_cap_front_flush.stl", "08 SwitchStack Front Cap (×1)\n245.6×218.5×20.4 mm"),
        ("09_crs804_cap_rear.stl", "09 SwitchStack Rear Cap (×1)\n245.6×218.5×20.4 mm"),
        ("12_power_brick_dock_4x.stl", "12 4-Brick Dock (×4)\n196×134×54 mm"),
    ]
    fig = plt.figure(figsize=(16, 11), dpi=160, facecolor="#14171c")
    for idx, (fname, label) in enumerate(part_files):
        ax = fig.add_subplot(3, 4, idx + 1, projection="3d", facecolor="#1c2026")
        ax.set_axis_off()
        tm = trimesh.load_mesh(os.path.join(stl_dir, fname), file_type="stl", process=True)
        ax.add_collection3d(shade_mesh_collection(tm, (0.88, 0.90, 0.93, 1.0), light_dir=(0.45, -0.75, 0.50)))
        b0, b1 = tm.bounds
        span = 0.55 * float(np.max(b1 - b0))
        ctr = 0.5 * (b0 + b1)
        ax.set_xlim(ctr[0] - span, ctr[0] + span)
        ax.set_ylim(ctr[1] - span, ctr[1] + span)
        ax.set_zlim(ctr[2] - span * 0.65, ctr[2] + span * 0.65)
        ax.set_box_aspect((1.0, 1.0, 0.65))
        ax.view_init(elev=26, azim=-58)
        ax.set_title(label, color="#e2e8f0", fontsize=9.5, pad=2)

    fig.suptitle("Spark16 Freestanding STL Catalog — All Parts ≤ 247 × 226 mm (Zero Supports Required)",
                 color="#f8fafc", fontsize=15, fontweight="bold", y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    cat_path = os.path.join(out_dir, "render_05_printable_parts_catalog.png")
    fig.savefig(cat_path, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    print("\n=== Renders Written ===")
    for p in (hero_path, rear_path, detail_path, bp_path, cat_path):
        print(f"  {p}")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    pkg_dir = os.path.join(here, "SparkStack_16x_4CRS804_Print_Package")
    stl_dir = os.path.join(pkg_dir, "stl")
    renders_dir = os.path.join(pkg_dir, "renders_and_drawings")

    check_overhangs(stl_dir)
    check_device_collisions()
    items, col_xs = build_world_scene(stl_dir)
    render_views(items, col_xs, stl_dir, renders_dir)
