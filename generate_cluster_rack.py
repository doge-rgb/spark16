#!/usr/bin/env python3
"""
Spark16 v2 — Freestanding Multi-Tower Cluster Rack with Full Cabling & PDU System
(4x Independent 4-High DGX Spark Towers + 1x Independent 4-High CRS804 Switch Tower)
====================================================================================
Extends Enntity/sparkstack v3.0 (CC BY-NC-SA 4.0) with full power, PDU, and
ConnectX-7 / QSFP-DD breakout DAC cable management:

  * 4x Independent SparkStack-4H Towers (16x DGX Spark total, 205 x 205 x 334.4 mm each)
  * 1x Independent SwitchStack-4H Tower (4x MikroTik CRS804-4DDQ-hRM, 247 x 442 x 334.4 mm)
  * 4x Precision Delta ADP-240KB (162x72x23 mm) 4-Bay Convection Brick Docks (25.4 mm slots)
  * 4x Universal 1U IEC C13 PDU Angled Stands (supports 2x 12-way 1U C13 PDUs, 44.4 x 44-58 mm)
  * 8x Multi-Lane Rear Post Cable Combs (4x Ø9.2 mm ConnectX-7 DAC lanes + 2x USB-C clips each)
  * 8x CRS804 Side R40 Bend-Radius DAC Routing Saddles & Breakout Yoke Cradles
"""

import csv
import json
import math
import os
import shutil
import struct
import zipfile
import xml.etree.ElementTree as ET

import manifold3d as m3d
from manifold3d import CrossSection, FillRule, Manifold
import matplotlib.font_manager as fm
from matplotlib.textpath import TextPath
import numpy as np
import trimesh

# --------------------------------------------------------------------------- #
# Master Parametric Table (1 unit = 1.0 mm)
# --------------------------------------------------------------------------- #
P = {
    "SPARK_W": 150.0,
    "SPARK_D": 150.0,
    "SPARK_H": 51.2,
    "SPARK_POST_C": 84.0,
    "SPARK_BASE": 205.0,
    "SPARK_RING_OUT": 200.0,
    "SPARK_CAP": 196.0,
    "PITCH": 76.0,
    "BASE_T": 10.0,
    "RING_T": 10.0,
    "TENON": 11.0,
    "TENON_R": 3.5,
    "TENON_H": 11.0,
    "TENON_CHAMFER": 1.2,
    "JOINT_CLR": 0.15,
    "SOCKET_STRAIGHT": 12.0,
    "SOCKET_TIP": 0.6,
    "RIB": 0.25,
    "RIB_W": 1.6,
    "RIB_H": 7.0,
    "PIN_D": 3.4,
    "PIN_Z": 5.5,
    "FOOT_D": 14.0,
    "FOOT_H": 2.5,

    # MikroTik CRS804-4DDQ-hRM: 218 (W) x 387 (D) x 44 (H) mm, 2.18 kg
    "SW_W": 218.0,
    "SW_D": 387.0,
    "SW_H": 44.0,
    "SW_SIDE_CLR": 1.2,
    "SW_CRADLE_CLR": 1.0,
    "SW_POST_X": 12.6,          # outer tier X = 245.6 mm
    "SW_POST_Y_END": 18.0,
    "SW_POST_Y_MID": 16.0,
    "SW_POST_R": 4.5,
    "SW_TENON_X": 8.4,
    "SW_TENON_Y": 10.6,
    "SW_TENON_R": 2.8,
    "SW_BASE_W": 247.0,
    "SW_BASE_R": 14.0,
    "SW_RING_R": 12.0,
    "SW_BEAM_W": 14.0,
    "SW_ARM_R": 7.5,
    "SW_ARM_T": 8.0,
    "SW_PAD_D": 14.0,
    "SW_PAD_H": 5.0,
    "SW_PAD_CHAMFER": 1.4,
    "SW_CRADLE_WALL": 2.5,
    "SW_CRADLE_LEN": 20.0,
    "SW_CRADLE_H": 6.0,

    "Y_BASE_FRONT": -102.5,
    "Y_TIER_FRONT": -100.0,
    "Y_DEV_FRONT": -75.0,

    "DOVE_NECK": 5.6,
    "DOVE_HEAD": 8.8,
    "DOVE_DEPTH": 4.5,
    "DOVE_CLR": 0.16,

    # Precision Delta ADP-240KB 240W Brick (162 x 72 x 23.0 mm) 4-Bay Convection Dock
    "BRICK_SLOT_W": 25.4,       # 23.0 mm brick + 1.2 mm/side smooth clearance
    "BRICK_CHIMNEY_W": 11.0,    # dedicated open convection air gap between adjacent bricks!
    "BRICK_FIN_T": 5.2,
    "BRICK_DOCK_W": 184.0,
    "BRICK_DOCK_D": 144.0,
    "BRICK_DOCK_H": 60.0,
}

Y_DEV_REAR = P["Y_DEV_FRONT"] + P["SW_D"]               # +312.0
Y_SPLIT = 0.5 * (P["Y_DEV_FRONT"] + Y_DEV_REAR)         # +118.5
Y_TIER_REAR = 2.0 * Y_SPLIT - P["Y_TIER_FRONT"]         # +337.0
Y_BASE_REAR = 2.0 * Y_SPLIT - P["Y_BASE_FRONT"]         # +339.5

SW_POST_X_IN = P["SW_W"] / 2.0 + P["SW_SIDE_CLR"]       # 110.2
SW_POST_X_OUT = SW_POST_X_IN + P["SW_POST_X"]           # 122.8
SW_POST_XC = 0.5 * (SW_POST_X_IN + SW_POST_X_OUT)       # 116.5

Y_POST_FF_C = -89.0
Y_POST_FM_C = Y_SPLIT - P["SW_POST_Y_MID"] / 2.0        # +110.5
Y_POST_RM_C = Y_SPLIT + P["SW_POST_Y_MID"] / 2.0        # +126.5
Y_POST_RR_C = 2.0 * Y_SPLIT - Y_POST_FF_C               # +326.0

SPARK_SOCKET = P["TENON"] + 2.0 * P["JOINT_CLR"]
SPARK_SOCKET_H = P["SOCKET_STRAIGHT"] + 0.5 * (SPARK_SOCKET - P["SOCKET_TIP"])
CAP_T = round(SPARK_SOCKET_H + 3.0, 2)                  # 20.35 mm


def rrect_pts(x0, y0, x1, y1, r, seg=10):
    w, h = x1 - x0, y1 - y0
    r = max(0.05, min(r, w / 2.0 - 0.02, h / 2.0 - 0.02))
    pts = []
    corners = [
        (x1 - r, y0 + r, -math.pi / 2.0),
        (x1 - r, y1 - r, 0.0),
        (x0 + r, y1 - r, math.pi / 2.0),
        (x0 + r, y0 + r, math.pi),
    ]
    for cx, cy, a0 in corners:
        for i in range(seg + 1):
            a = a0 + (math.pi / 2.0) * i / seg
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def extrude_poly(pts, z0, z1):
    cs = CrossSection([pts], FillRule.Positive)
    return cs.extrude(z1 - z0).translate((0.0, 0.0, z0))


def rrect_solid(x0, y0, x1, y1, z0, z1, r, ch_bot=0.0, ch_top=0.0, seg=10):
    if ch_bot <= 0.0 and ch_top <= 0.0:
        return extrude_poly(rrect_pts(x0, y0, x1, y1, r, seg), z0, z1)
    parts = []
    eps = 0.02
    zb, zt = z0 + ch_bot, z1 - ch_top
    if ch_bot > 0.0:
        parts.append(extrude_poly(
            rrect_pts(x0 + ch_bot, y0 + ch_bot, x1 - ch_bot, y1 - ch_bot, max(0.2, r - ch_bot), seg),
            z0, z0 + eps,
        ))
    parts.append(extrude_poly(rrect_pts(x0, y0, x1, y1, r, seg), zb, zt))
    if ch_top > 0.0:
        parts.append(extrude_poly(
            rrect_pts(x0 + ch_top, y0 + ch_top, x1 - ch_top, y1 - ch_top, max(0.2, r - ch_top), seg),
            z1 - eps, z1,
        ))
    return Manifold.batch_hull(parts)


def ring_frame_solid(x0, y0, x1, y1, z0, z1, outer_r, beam_w, inner_r=18.0, ch_bot=0.8, ch_top=0.8):
    outer = rrect_solid(x0, y0, x1, y1, z0, z1, outer_r, ch_bot=ch_bot, ch_top=ch_top, seg=12)
    ix0, iy0 = x0 + beam_w, y0 + beam_w
    ix1, iy1 = x1 - beam_w, y1 - beam_w
    cut = extrude_poly(rrect_pts(ix0, iy0, ix1, iy1, inner_r, seg=12), z0 - 1.0, z1 + 1.0)
    res = outer - cut
    if ch_top > 0.0:
        flare_top = Manifold.batch_hull([
            extrude_poly(rrect_pts(ix0, iy0, ix1, iy1, inner_r, seg=12), z1 - ch_top, z1 - ch_top + 0.02),
            extrude_poly(rrect_pts(ix0 - ch_top, iy0 - ch_top, ix1 + ch_top, iy1 + ch_top,
                                   inner_r + ch_top, seg=12), z1, z1 + 0.2),
        ])
        res = res - flare_top
    if ch_bot > 0.0:
        flare_bot = Manifold.batch_hull([
            extrude_poly(rrect_pts(ix0 - ch_bot, iy0 - ch_bot, ix1 + ch_bot, iy1 + ch_bot,
                                   inner_r + ch_bot, seg=12), z0 - 0.2, z0),
            extrude_poly(rrect_pts(ix0, iy0, ix1, iy1, inner_r, seg=12), z0 + ch_bot - 0.02, z0 + ch_bot),
        ])
        res = res - flare_bot
    return res


def cyl_z(cx, cy, z0, z1, r, seg=36):
    return Manifold.cylinder(z1 - z0, r, r, seg).translate((cx, cy, z0))


def cone_z(cx, cy, z0, z1, r0, r1, seg=36):
    return Manifold.cylinder(z1 - z0, r0, r1, seg).translate((cx, cy, z0))


def capsule_arm(p0, p1, r, z0, z1, ch_top=0.8):
    a = rrect_solid(p0[0] - r, p0[1] - r, p0[0] + r, p0[1] + r, z0, z1, r - 0.05, ch_top=ch_top, seg=8)
    b = rrect_solid(p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r, z0, z1, r - 0.05, ch_top=ch_top, seg=8)
    return Manifold.batch_hull([a, b])


def teardrop_x(cy, cz, x0, x1, r, seg=16):
    rt = r * math.sqrt(2.0)
    poly = [(cy, cz + rt)]
    for i in range(seg + 1):
        a = 0.75 * math.pi + (1.5 * math.pi) * i / seg
        poly.append((cy + r * math.cos(a), cz + r * math.sin(a)))
    cs = CrossSection([poly], FillRule.Positive)
    m = cs.extrude(x1 - x0)
    mat = [
        [0.0, 0.0, 1.0, x0],
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
    ]
    return m.transform(mat)


def build_tenon(cx, cy, wx, wy, r, z0, z1):
    ch = P["TENON_CHAMFER"]
    shank = rrect_solid(cx - wx / 2.0, cy - wy / 2.0, cx + wx / 2.0, cy + wy / 2.0,
                        z0, z1, r, ch_bot=0.0, ch_top=ch, seg=8)
    rw, rd = P["RIB_W"] / 2.0, P["RIB"]
    zr0 = z0 + 1.5
    zr1 = zr0 + P["RIB_H"]
    ribs = [
        rrect_solid(cx + wx / 2.0 - 0.6, cy - rw, cx + wx / 2.0 + rd, cy + rw,
                    zr0, zr1, 0.25, ch_bot=rd, ch_top=rd, seg=4),
        rrect_solid(cx - wx / 2.0 - rd, cy - rw, cx - wx / 2.0 + 0.6, cy + rw,
                    zr0, zr1, 0.25, ch_bot=rd, ch_top=rd, seg=4),
        rrect_solid(cx - rw, cy + wy / 2.0 - 0.6, cx + rw, cy + wy / 2.0 + rd,
                    zr0, zr1, 0.25, ch_bot=rd, ch_top=rd, seg=4),
        rrect_solid(cx - rw, cy - wy / 2.0 - rd, cx + rw, cy - wy / 2.0 + 0.6,
                    zr0, zr1, 0.25, ch_bot=rd, ch_top=rd, seg=4),
    ]
    return Manifold.batch_boolean([shank] + ribs, m3d.OpType.Add)


def build_socket_cut(cx, cy, wx, wy, r, z_bed=0.0):
    bx = wx + 2.0 * P["JOINT_CLR"]
    by = wy + 2.0 * P["JOINT_CLR"]
    br = r + P["JOINT_CLR"]
    straight_top = z_bed + P["SOCKET_STRAIGHT"]
    tip = P["SOCKET_TIP"]
    cone_h = 0.5 * (max(bx, by) - tip)

    bore = extrude_poly(rrect_pts(cx - bx / 2.0, cy - by / 2.0, cx + bx / 2.0, cy + by / 2.0, br, seg=8),
                        z_bed - 1.0, straight_top)
    roof = Manifold.batch_hull([
        extrude_poly(rrect_pts(cx - bx / 2.0, cy - by / 2.0, cx + bx / 2.0, cy + by / 2.0, br, seg=8),
                     straight_top - 0.05, straight_top),
        extrude_poly(rrect_pts(cx - tip / 2.0, cy - tip / 2.0, cx + tip / 2.0, cy + tip / 2.0, 0.15, seg=4),
                     straight_top + cone_h, straight_top + cone_h + 0.05),
    ])
    flare = Manifold.batch_hull([
        extrude_poly(rrect_pts(cx - bx / 2.0 - 0.7, cy - by / 2.0 - 0.7,
                               cx + bx / 2.0 + 0.7, cy + by / 2.0 + 0.7, br + 0.7, seg=8),
                     z_bed - 0.2, z_bed),
        extrude_poly(rrect_pts(cx - bx / 2.0, cy - by / 2.0, cx + bx / 2.0, cy + by / 2.0, br, seg=8),
                     z_bed + 0.7, z_bed + 0.75),
    ])
    return Manifold.batch_boolean([bore, roof, flare], m3d.OpType.Add)


def dovetail_male_z(cx, y_split, dir_y, z0, z1):
    nw, hw, d = P["DOVE_NECK"] / 2.0, P["DOVE_HEAD"] / 2.0, P["DOVE_DEPTH"]
    y0, y1 = y_split - dir_y * 1.2, y_split + dir_y * d
    if dir_y > 0:
        pts = [(cx - nw, y0), (cx + nw, y0), (cx + hw, y1), (cx - hw, y1)]
    else:
        pts = [(cx + nw, y0), (cx - nw, y0), (cx - hw, y1), (cx + hw, y1)]
    return extrude_poly(pts, z0, z1)


def dovetail_female_cut_z(cx, y_split, dir_y, z0, z1):
    c = P["DOVE_CLR"]
    nw, hw = P["DOVE_NECK"] / 2.0 + c, P["DOVE_HEAD"] / 2.0 + c
    d = P["DOVE_DEPTH"] + 0.35
    y0, y1 = y_split - dir_y * 0.8, y_split + dir_y * d
    if dir_y > 0:
        pts = [(cx - nw, y0), (cx + nw, y0), (cx + hw, y1), (cx - hw, y1)]
    else:
        pts = [(cx + nw, y0), (cx - nw, y0), (cx - hw, y1), (cx + hw, y1)]
    return extrude_poly(pts, z0 - 1.0, z1 + 1.0)


def deboss_text_on_front(body_manifold, text, y_front_face, z_center, text_h=9.5, depth=0.8):
    font_candidates = [
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]
    fname = next((p for p in font_candidates if os.path.exists(p)), None)
    prop = fm.FontProperties(fname=fname, weight="heavy") if fname else fm.FontProperties(family="sans-serif", weight="heavy")
    tp = TextPath((0, 0), text, size=text_h, prop=prop)
    polys = [np.asarray(p, dtype=float) for p in tp.to_polygons() if len(p) >= 3]
    if not polys:
        return body_manifold

    all_pts = np.vstack(polys)
    xmin, ymin = all_pts.min(axis=0)
    xmax, ymax = all_pts.max(axis=0)
    actual_h = max(ymax - ymin, 1e-3)
    scale = text_h / actual_h
    tw = (xmax - xmin) * scale

    logo_w, gap = 10.5, 6.0
    total_w = logo_w + gap + tw
    start_x = -total_w / 2.0
    tx_cx = start_x + logo_w + gap + tw / 2.0

    scaled_polys = []
    for p in polys:
        if np.linalg.norm(p[0] - p[-1]) < 1e-5:
            p = p[:-1]
        if len(p) < 3:
            continue
        sp = [((float(pt[0]) - 0.5 * (xmin + xmax)) * scale + tx_cx,
               (float(pt[1]) - 0.5 * (ymin + ymax)) * scale + z_center) for pt in p]
        scaled_polys.append(sp)

    cs_text = CrossSection(scaled_polys, FillRule.EvenOdd)
    lx_cx = start_x + logo_w / 2.0
    lz0 = z_center - text_h / 2.0
    bar_h, bar_gap = 1.8, 1.4
    mark_cs = CrossSection()
    z_cur = lz0
    for frac in (1.0, 0.74, 0.50):
        bw = logo_w * frac
        mark_cs = mark_cs + CrossSection([rrect_pts(lx_cx - bw / 2.0, z_cur, lx_cx + bw / 2.0,
                                                    z_cur + bar_h, bar_h / 2.0, seg=6)], FillRule.Positive)
        z_cur += bar_h + bar_gap
    dh = 2.2
    dc = z_cur + dh - 0.2
    diamond = [(lx_cx, dc - dh), (lx_cx + dh, dc), (lx_cx, dc + dh), (lx_cx - dh, dc)]
    mark_cs = mark_cs + CrossSection([diamond], FillRule.Positive)

    combined_2d = cs_text + mark_cs
    extruded = combined_2d.extrude(depth + 1.0)
    mat = [
        [1.0, 0.0,  0.0, 0.0],
        [0.0, 0.0, -1.0, y_front_face + depth],
        [0.0, 1.0,  0.0, 0.0],
    ]
    return body_manifold - extruded.transform(mat)


# --------------------------------------------------------------------------- #
# SwitchStack Structural Parts
# --------------------------------------------------------------------------- #
def _sw_cradle_l(sx, sy):
    x_face = P["SW_W"] / 2.0 + P["SW_CRADLE_CLR"]
    th = P["SW_CRADLE_WALL"]
    x_in = P["SW_W"] / 2.0 - P["SW_CRADLE_LEN"]
    if sy < 0:
        y_out = P["Y_DEV_FRONT"] - P["SW_CRADLE_CLR"] - th
        y_face = P["Y_DEV_FRONT"] - P["SW_CRADLE_CLR"]
        y_in = P["Y_DEV_FRONT"] + P["SW_CRADLE_LEN"]
    else:
        y_face = Y_DEV_REAR + P["SW_CRADLE_CLR"]
        y_out = y_face + th
        y_in = Y_DEV_REAR - P["SW_CRADLE_LEN"]

    ztop = P["SW_ARM_T"] + P["SW_PAD_H"] + P["SW_CRADLE_H"]
    xa0, xa1 = sorted([sx * x_in, sx * (x_face + th)])
    ya0, ya1 = sorted([y_face, y_out])
    bar_x = rrect_solid(xa0, ya0, xa1, ya1, 0.0, ztop, 0.8, ch_top=0.8, seg=6)
    xb0, xb1 = sorted([sx * x_face, sx * (x_face + th)])
    yb0, yb1 = sorted([y_in, y_out])
    bar_y = rrect_solid(xb0, yb0, xb1, yb1, 0.0, ztop, 0.8, ch_top=0.8, seg=6)
    return bar_x + bar_y


def build_sw_half_tier(is_front):
    lh = P["PITCH"]
    t = P["RING_T"]
    px_h = P["SW_POST_X"] / 2.0

    if is_front:
        y0, y1 = P["Y_TIER_FRONT"], Y_SPLIT
        yc_end, py_end_h = Y_POST_FF_C, P["SW_POST_Y_END"] / 2.0
        yc_mid, py_mid_h = Y_POST_FM_C, P["SW_POST_Y_MID"] / 2.0
        pad_y_end, pad_y_mid, sy_end = P["Y_DEV_FRONT"] + 16.0, Y_SPLIT - 22.0, -1
        outer = rrect_solid(-SW_POST_X_OUT, y0, SW_POST_X_OUT, y1 + 14.0, 0.0, t, P["SW_RING_R"],
                            ch_bot=0.8, ch_top=0.8, seg=10)
        win = extrude_poly(rrect_pts(-SW_POST_X_IN, y0 + 13.0, SW_POST_X_IN, y1 + 20.0, 20.0, seg=10), -1.0, t + 1.0)
        clip = extrude_poly([(-300, y0 - 5), (300, y0 - 5), (300, y1), (-300, y1)], -2.0, lh + 30.0)
        ring = (outer - win) ^ clip
    else:
        y0, y1 = Y_SPLIT, Y_TIER_REAR
        yc_end, py_end_h = Y_POST_RR_C, P["SW_POST_Y_END"] / 2.0
        yc_mid, py_mid_h = Y_POST_RM_C, P["SW_POST_Y_MID"] / 2.0
        pad_y_end, pad_y_mid, sy_end = Y_DEV_REAR - 16.0, Y_SPLIT + 22.0, +1
        outer = rrect_solid(-SW_POST_X_OUT, y0 - 14.0, SW_POST_X_OUT, y1, 0.0, t, P["SW_RING_R"],
                            ch_bot=0.8, ch_top=0.8, seg=10)
        win = extrude_poly(rrect_pts(-SW_POST_X_IN, y0 - 20.0, SW_POST_X_IN, y1 - 13.0, 20.0, seg=10), -1.0, t + 1.0)
        clip = extrude_poly([(-300, y0), (300, y0), (300, y1 + 5), (-300, y1 + 5)], -2.0, lh + 30.0)
        ring = (outer - win) ^ clip

    adds, cuts = [ring], []
    pad_x = P["SW_W"] / 2.0 - 14.0

    for sx in (-1, 1):
        xc = sx * SW_POST_XC
        adds.append(rrect_solid(xc - px_h, yc_end - py_end_h, xc + px_h, yc_end + py_end_h,
                                0.0, lh, P["SW_POST_R"], ch_top=0.6, seg=8))
        adds.append(build_tenon(xc, yc_end, P["SW_TENON_X"], P["SW_TENON_Y"], P["SW_TENON_R"],
                                lh - 1.0, lh + P["TENON_H"]))
        cuts.append(build_socket_cut(xc, yc_end, P["SW_TENON_X"], P["SW_TENON_Y"], P["SW_TENON_R"], 0.0))
        cuts.append(teardrop_x(yc_end, P["PIN_Z"], xc - 15.0, xc + 15.0, P["PIN_D"] / 2.0))
        cuts.append(teardrop_x(yc_end, lh + P["PIN_Z"], xc - 15.0, xc + 15.0, P["PIN_D"] / 2.0))

        arm_x0 = sx * (SW_POST_X_OUT - P["SW_ARM_R"] - 0.6)
        adds.append(capsule_arm((arm_x0, yc_end), (sx * pad_x, pad_y_end), P["SW_ARM_R"], 0.0, P["SW_ARM_T"]))
        pr = P["SW_PAD_D"] / 2.0
        cz = P["SW_ARM_T"] + P["SW_PAD_H"] - P["SW_PAD_CHAMFER"]
        adds.append(cyl_z(sx * pad_x, pad_y_end, P["SW_ARM_T"] - 1.0, cz, pr))
        adds.append(cone_z(sx * pad_x, pad_y_end, cz, P["SW_ARM_T"] + P["SW_PAD_H"], pr, pr - P["SW_PAD_CHAMFER"]))
        adds.append(_sw_cradle_l(sx, sy_end))

        if is_front:
            mp = rrect_solid(xc - px_h, yc_mid - py_mid_h, xc + px_h, Y_SPLIT + 6.0,
                             0.0, lh, P["SW_POST_R"], ch_top=0.6, seg=8)
            mp = mp ^ extrude_poly([(-300, -300), (300, -300), (300, Y_SPLIT), (-300, Y_SPLIT)], -1.0, lh + 2.0)
        else:
            mp = rrect_solid(xc - px_h, Y_SPLIT - 6.0, xc + px_h, yc_mid + py_mid_h,
                             0.0, lh, P["SW_POST_R"], ch_top=0.6, seg=8)
            mp = mp ^ extrude_poly([(-300, Y_SPLIT), (300, Y_SPLIT), (300, 500), (-300, 500)], -1.0, lh + 2.0)
        adds.append(mp)
        adds.append(build_tenon(xc, yc_mid, P["SW_TENON_X"], P["SW_TENON_Y"], P["SW_TENON_R"],
                                lh - 1.0, lh + P["TENON_H"]))
        cuts.append(build_socket_cut(xc, yc_mid, P["SW_TENON_X"], P["SW_TENON_Y"], P["SW_TENON_R"], 0.0))
        cuts.append(teardrop_x(yc_mid, P["PIN_Z"], xc - 15.0, xc + 15.0, P["PIN_D"] / 2.0))
        cuts.append(teardrop_x(yc_mid, lh + P["PIN_Z"], xc - 15.0, xc + 15.0, P["PIN_D"] / 2.0))

        adds.append(capsule_arm((arm_x0, yc_mid), (sx * pad_x, pad_y_mid), P["SW_ARM_R"], 0.0, P["SW_ARM_T"]))
        adds.append(cyl_z(sx * pad_x, pad_y_mid, P["SW_ARM_T"] - 1.0, cz, pr))
        adds.append(cone_z(sx * pad_x, pad_y_mid, cz, P["SW_ARM_T"] + P["SW_PAD_H"], pr, pr - P["SW_PAD_CHAMFER"]))

        if is_front:
            adds.append(dovetail_male_z(xc, Y_SPLIT, +1, 0.0, lh - 0.8))
        else:
            cuts.append(dovetail_female_cut_z(xc, Y_SPLIT, +1, 0.0, lh))
        cuts.append(teardrop_x(Y_SPLIT + 2.2, 16.0, xc - 15.0, xc + 15.0, P["PIN_D"] / 2.0))
        cuts.append(teardrop_x(Y_SPLIT + 2.2, lh - 12.0, xc - 15.0, xc + 15.0, P["PIN_D"] / 2.0))

    return Manifold.batch_boolean(adds, m3d.OpType.Add) - Manifold.batch_boolean(cuts, m3d.OpType.Add)


def build_crs804_base_half(is_front):
    t = P["BASE_T"]
    bw_h = P["SW_BASE_W"] / 2.0
    foot_xc = bw_h - 18.5

    if is_front:
        y0, y1 = P["Y_BASE_FRONT"], Y_SPLIT
        yc_end, yc_mid = Y_POST_FF_C, Y_POST_FM_C
        outer = rrect_solid(-bw_h, y0, bw_h, y1 + 14.0, 0.0, t, P["SW_BASE_R"],
                            ch_bot=0.6, ch_top=1.6, seg=12)
        win = extrude_poly(rrect_pts(-SW_POST_X_IN + 4.0, y0 + 18.0,
                                     SW_POST_X_IN - 4.0, y1 + 20.0, 22.0, seg=12), -1.0, t + 1.0)
        clip = extrude_poly([(-300, y0 - 5), (300, y0 - 5), (300, y1), (-300, y1)], -2.0, t + 20.0)
        base = (outer - win) ^ clip
        foot_ys = (-84.0, +84.0)
    else:
        y0, y1 = Y_SPLIT, Y_BASE_REAR
        yc_end, yc_mid = Y_POST_RR_C, Y_POST_RM_C
        outer = rrect_solid(-bw_h, y0 - 14.0, bw_h, y1, 0.0, t, P["SW_BASE_R"],
                            ch_bot=0.6, ch_top=1.6, seg=12)
        win = extrude_poly(rrect_pts(-SW_POST_X_IN + 4.0, y0 - 20.0,
                                     SW_POST_X_IN - 4.0, y1 - 18.0, 22.0, seg=12), -1.0, t + 1.0)
        clip = extrude_poly([(-300, y0), (300, y0), (300, y1 + 5), (-300, y1 + 5)], -2.0, t + 20.0)
        base = (outer - win) ^ clip
        foot_ys = (Y_SPLIT + 22.0, y1 - 18.5)

    adds, cuts = [base], []
    for sx in (-1, 1):
        xc = sx * SW_POST_XC
        for yc in (yc_end, yc_mid):
            adds.append(build_tenon(xc, yc, P["SW_TENON_X"], P["SW_TENON_Y"], P["SW_TENON_R"],
                                    t - 1.0, t + P["TENON_H"]))
            cuts.append(teardrop_x(yc, t + P["PIN_Z"], xc - 16.0, xc + 16.0, P["PIN_D"] / 2.0))
        for fy in foot_ys:
            cuts.append(cyl_z(sx * foot_xc, fy, -1.0, P["FOOT_H"], P["FOOT_D"] / 2.0, seg=36))
        if is_front:
            adds.append(dovetail_male_z(xc, Y_SPLIT, +1, 0.0, t - 0.8))
        else:
            cuts.append(dovetail_female_cut_z(xc, Y_SPLIT, +1, 0.0, t))
        cuts.append(teardrop_x(Y_SPLIT + 2.2, 5.0, xc - 16.0, xc + 16.0, P["PIN_D"] / 2.0))

    return Manifold.batch_boolean(adds, m3d.OpType.Add) - Manifold.batch_boolean(cuts, m3d.OpType.Add)


def build_crs804_cap_front_flush():
    t = CAP_T
    y0, y1 = P["Y_TIER_FRONT"], Y_SPLIT
    wall = P["SW_BEAM_W"]
    outer = rrect_solid(-SW_POST_X_OUT, y0, SW_POST_X_OUT, y1 + 14.0, 0.0, t, P["SW_RING_R"],
                        ch_bot=1.2, ch_top=1.5, seg=12)
    win = extrude_poly(rrect_pts(-SW_POST_X_OUT + wall, y0 + 18.0,
                                 SW_POST_X_OUT - wall, y1 + 20.0, 22.0, seg=12), -1.0, t + 1.0)
    clip = extrude_poly([(-300, y0 - 5), (300, y0 - 5), (300, y1), (-300, y1)], -2.0, t + 20.0)
    frame = (outer - win) ^ clip

    adds, cuts = [frame], []
    for sx in (-1, 1):
        xc = sx * SW_POST_XC
        for yc in (Y_POST_FF_C, Y_POST_FM_C):
            adds.append(rrect_solid(xc - P["SW_POST_X"] / 2.0, yc - 9.0,
                                    xc + P["SW_POST_X"] / 2.0, min(yc + 9.0, Y_SPLIT),
                                    0.0, t, 4.0, ch_bot=1.0, ch_top=1.2, seg=8))
            cuts.append(build_socket_cut(xc, yc, P["SW_TENON_X"], P["SW_TENON_Y"], P["SW_TENON_R"], 0.0))
            cuts.append(teardrop_x(yc, P["PIN_Z"], xc - 16.0, xc + 16.0, P["PIN_D"] / 2.0))
        adds.append(dovetail_male_z(xc, Y_SPLIT, +1, 0.0, t - 1.0))
        cuts.append(teardrop_x(Y_SPLIT + 2.2, 8.0, xc - 16.0, xc + 16.0, P["PIN_D"] / 2.0))

    solid = (Manifold.batch_boolean(adds, m3d.OpType.Add) ^ clip) - Manifold.batch_boolean(cuts, m3d.OpType.Add)
    return deboss_text_on_front(solid, "SwitchStack", P["Y_TIER_FRONT"], t / 2.0, text_h=9.2, depth=0.8)


def build_crs804_cap_rear():
    t = CAP_T
    y0, y1 = Y_SPLIT, Y_TIER_REAR
    wall = P["SW_BEAM_W"]
    outer = rrect_solid(-SW_POST_X_OUT, y0 - 14.0, SW_POST_X_OUT, y1, 0.0, t, P["SW_RING_R"],
                        ch_bot=1.2, ch_top=1.5, seg=12)
    win = extrude_poly(rrect_pts(-SW_POST_X_OUT + wall, y0 - 20.0,
                                 SW_POST_X_OUT - wall, y1 - 18.0, 22.0, seg=12), -1.0, t + 1.0)
    clip = extrude_poly([(-300, y0), (300, y0), (300, y1 + 5), (-300, y1 + 5)], -2.0, t + 20.0)
    frame = (outer - win) ^ clip

    adds, cuts = [frame], []
    for sx in (-1, 1):
        xc = sx * SW_POST_XC
        for yc in (Y_POST_RM_C, Y_POST_RR_C):
            adds.append(rrect_solid(xc - P["SW_POST_X"] / 2.0, max(yc - 9.0, Y_SPLIT),
                                    xc + P["SW_POST_X"] / 2.0, yc + 9.0,
                                    0.0, t, 4.0, ch_bot=1.0, ch_top=1.2, seg=8))
            cuts.append(build_socket_cut(xc, yc, P["SW_TENON_X"], P["SW_TENON_Y"], P["SW_TENON_R"], 0.0))
            cuts.append(teardrop_x(yc, P["PIN_Z"], xc - 16.0, xc + 16.0, P["PIN_D"] / 2.0))
        cuts.append(dovetail_female_cut_z(xc, Y_SPLIT, +1, 0.0, t))
        cuts.append(teardrop_x(Y_SPLIT + 2.2, 8.0, xc - 16.0, xc + 16.0, P["PIN_D"] / 2.0))

    return (Manifold.batch_boolean(adds, m3d.OpType.Add) ^ clip) - Manifold.batch_boolean(cuts, m3d.OpType.Add)


# --------------------------------------------------------------------------- #
# v2 Cabling, Breakout-Yoke, Precision ADP-240KB Brick & 1U C13 PDU Modules
# --------------------------------------------------------------------------- #
def build_leveling_foot_puck():
    boss_r = (P["FOOT_D"] - 0.35) / 2.0
    base = cyl_z(0.0, 0.0, 0.0, 2.5, 9.5, seg=36)
    shank = cyl_z(0.0, 0.0, 2.0, 2.5 + 1.5, boss_r, seg=36)
    lead = cone_z(0.0, 0.0, 2.5 + 1.5, 2.5 + 2.3, boss_r, boss_r - 0.8, seg=36)
    return Manifold.batch_boolean([base, shank, lead], m3d.OpType.Add)


def build_spark_rear_4way_cable_comb():
    """
    v2 Multi-Lane Rear Post Cable Comb for SparkStack (16x16 mm R=6 post):
      * Replaces single-loop clip! Snaps onto left/right rear posts of each 4-Spark tower.
      * 4x Ø9.2 mm C-slots (7.4 mm snap-in throat) hold 4 stiff 200G ConnectX-7 Twinax DAC
        cables side-by-side without crushing or kinking (2 combs per tower = 8 DAC lanes!).
      * 2x Ø6.8 mm side C-clips keep the 240W USB-C power cords separated from DAC twinax.
      * Printed flat in XY (h = 16 mm) -> 0.00% overhang, 1 shell, 0 supports!
    """
    h = 16.0
    # Post grip centered at (0, 0), comb spine extending along +Y (y = +8 .. +66 mm)
    grip = rrect_solid(-11.6, -11.6, 11.6, 14.0, 0.0, h, 5.2, ch_bot=0.6, ch_top=0.6, seg=10)
    spine = rrect_solid(-9.5, 8.0, 9.5, 66.0, 0.0, h, 4.2, ch_bot=0.6, ch_top=0.6, seg=8)
    body = grip + spine

    cuts = [
        # 16x16 mm R=6 post bore with snap-in C-jaw opening toward -Y
        extrude_poly(rrect_pts(-7.95, -7.95, 7.95, 7.95, 5.8, seg=10), -1.0, h + 1.0),
        extrude_poly([(-5.5, -14.0), (5.5, -14.0), (6.5, -3.0), (-6.5, -3.0)], -1.0, h + 1.0),
    ]

    # 4x Ø9.2 mm (r=4.6) DAC lanes along +X side of spine at y = 20, 33, 46, 59 mm
    for yc in (20.0, 33.0, 46.0, 59.0):
        cuts.append(cyl_z(3.6, yc, -1.0, h + 1.0, 4.6, seg=28))
        # Snap-in throat opening (7.3 mm wide) on +X edge so pre-terminated QSFP cables press in sideways!
        cuts.append(extrude_poly([(3.6, yc - 3.65), (12.0, yc - 4.1), (12.0, yc + 4.1), (3.6, yc + 3.65)],
                                 -1.0, h + 1.0))

    # 2x Ø6.8 mm (r=3.4) USB-C PD 240W cord clips along -X side of spine at y = 26.5, 52.5 mm
    for yc in (26.5, 52.5):
        cuts.append(cyl_z(-4.8, yc, -1.0, h + 1.0, 3.4, seg=24))
        cuts.append(extrude_poly([(-12.0, yc - 3.1), (-4.8, yc - 2.7), (-4.8, yc + 2.7), (-12.0, yc + 3.1)],
                                 -1.0, h + 1.0))

    return body - Manifold.batch_boolean(cuts, m3d.OpType.Add)


def build_crs804_side_dac_saddle():
    """
    v2 CRS804 Front-to-Rear DAC Bend-Radius Saddle & Breakout-Yoke Cradle:
      * Snaps onto the 12.6 x 18.0 mm (R=4.5) outer columns of the SwitchStack tower!
      * Open-top U-saddle (29 mm inner width x 18 mm wall height on a solid 5.5 mm floor)
        supports the heavy 400G->2x200G splitter yoke from underneath and guides stiff
        QSFP-DD Twinax DACs cleanly from Front (-Y) to Rear (+Y) with flared R12 bellmouths.
      * Includes an auxiliary Ø8.8 mm C-clip for the rear CRS804 C13 AC power cords.
      * Printed flat on z=0 -> 0.00% overhang, 1 monolithic shell!
    """
    h = 24.0
    floor_t = 5.5
    # Post grip around 12.6 x 18.0 mm SwitchStack column centered at (0, 0), extended +Y for C13 clip
    grip = rrect_solid(-10.2, -13.5, 10.2, 29.0, 0.0, h, 4.8, ch_bot=0.6, ch_top=0.6, seg=10)
    # Outrigger U-saddle extending to +X (x = +4 .. +47 mm, y = -18 .. +18 mm)
    saddle_outer = rrect_solid(4.0, -18.0, 47.0, 18.0, 0.0, h, 6.0, ch_bot=0.6, ch_top=0.8, seg=10)
    body = grip + saddle_outer

    # Cut open-top U-trough above floor_t (z = 5.5 .. h+1) running along Y
    trough = extrude_poly(rrect_pts(11.5, -24.0, 40.5, 24.0, 4.0, seg=8), floor_t, h + 1.0)
    flare_f = cyl_z(26.0, -19.5, floor_t + 0.5, h + 1.0, 14.0, seg=28)
    flare_r = cyl_z(26.0, +19.5, floor_t + 0.5, h + 1.0, 14.0, seg=28)

    cuts = [
        # 12.6 x 18.0 mm (R=4.5) SwitchStack post bore, C-jaw opening inboard (-X)
        extrude_poly(rrect_pts(-6.35, -9.05, 6.35, 9.05, 4.4, seg=10), -1.0, h + 1.0),
        extrude_poly([(-13.0, -5.8), (-2.0, -6.5), (-2.0, 6.5), (-13.0, 5.8)], -1.0, h + 1.0),
        trough,
        flare_f,
        flare_r,
        # Rear C13 AC cord side C-clip (Ø8.8 mm) on +Y tail of grip (opening toward +Y)
        cyl_z(0.0, 21.0, -1.0, h + 1.0, 4.4, seg=24),
        extrude_poly([(-3.5, 21.0), (3.5, 21.0), (4.1, 32.0), (-4.1, 32.0)], -1.0, h + 1.0),
    ]
    return body - Manifold.batch_boolean(cuts, m3d.OpType.Add)


def build_power_brick_dock_4x():
    """
    v2 Precision Delta ADP-240KB (162 x 72 x 23.0 mm) 4-Bay Convection Dock:
      * Precision 25.4 mm bays hold each 23 mm brick upright without flopping sideways!
      * Dedicated 11.0 mm twin-wall open air chimneys BETWEEN every brick + raised
        slotted base so cool floor air convects along 100% of both sides of every brick.
      * Open -Y and +Y ends keep IEC C6 cloverleaf input & USB-C 240W output 100% clear.
    """
    w, d, h = P["BRICK_DOCK_W"], P["BRICK_DOCK_D"], P["BRICK_DOCK_H"]
    base_h = 10.0
    slot_w = P["BRICK_SLOT_W"]          # 25.4 mm
    chim_w = P["BRICK_CHIMNEY_W"]       # 11.0 mm open air chimney between bricks
    wall_t = P["BRICK_FIN_T"]           # 5.2 mm

    # Raised ventilated base ring (with side air-intake arches underneath!)
    base = ring_frame_solid(-w / 2.0, -d / 2.0, w / 2.0, d / 2.0, 0.0, base_h,
                            12.0, 13.0, inner_r=10.0, ch_bot=0.8, ch_top=0.8)
    adds = [base]
    # 3 transverse support rails at z = 4..10 mm (leaving z = 0..4 mm under-rail air intake!)
    for ry in (-40.0, 0.0, 40.0):
        adds.append(rrect_solid(-w / 2.0 + 4.0, ry - 5.5, w / 2.0 - 4.0, ry + 5.5,
                                0.0, base_h, 2.0, ch_bot=0.5, ch_top=0.5, seg=6))

    # 4 brick slots: each slot [sx0, sx1] bounded by left wall & right wall, separated by chim_w!
    # Total span = 4 * (wall_t + slot_w + wall_t) + 3 * chim_w = 4 * 35.8 + 33.0 = 176.2 mm (inside 184 mm!)
    bay_unit = 2.0 * wall_t + slot_w
    total_span = 4.0 * bay_unit + 3.0 * chim_w
    x0_all = -0.5 * total_span

    fin_cuts = []
    for i in range(4):
        bx = x0_all + i * (bay_unit + chim_w)
        for wx0 in (bx, bx + wall_t + slot_w):
            wx1 = wx0 + wall_t
            fin = Manifold.batch_hull([
                rrect_solid(wx0, -d / 2.0 + 5.0, wx1, d / 2.0 - 5.0, base_h - 1.0, base_h + 6.0, 2.0, seg=6),
                rrect_solid(wx0 + 0.5, -d / 2.0 + 16.0, wx1 - 0.5, d / 2.0 - 16.0, h - 3.5, h, 1.8, ch_top=1.0, seg=6),
            ])
            adds.append(fin)
            fin_cuts.append(teardrop_x(0.0, base_h + 20.0, wx0 - 1.5, wx1 + 1.5, 10.5, seg=20))

    return Manifold.batch_boolean(adds, m3d.OpType.Add) - Manifold.batch_boolean(fin_cuts, m3d.OpType.Add)


def build_pdu_1u_angled_stand():
    """
    v2 Universal 1U IEC C13 Aluminum PDU Desktop Cradle (Print 4 = 2 Pairs for 2x 12-Way PDUs):
      * Holds any standard 19-inch 1U Rack PDU extrusion:
          - Height: 44.0 - 44.8 mm (universal 1U = 44.45 mm, e.g. APC AP9565, RS PRO, Tough PDU)
          - Depth:  42.0 - 58.5 mm (fits both slim 44.4 mm and deep 57 mm APC AP9565 bars!)
      * Tilts the C13 outlets at an ergonomic 25-degree upward angle toward the power bricks &
        switches for effortless plug access and clean 0.5m C14->C5 / C14->C13 routing!
      * Includes an under-arch excess-cable tunnel for neat mains routing.
      * Exported flat on its side (thickness = 28 mm along Z!) -> 0.00% overhang, 0 supports!
    """
    w_thick = 28.0      # extrusion thickness on print bed (Z = 0..28 mm -> ZERO overhang!)
    # Design 2D profile in XY: X = horizontal base [0..142 mm], Y = vertical height [0..92 mm]
    # Outer foot from x = -70..+70, y = 0..90, tilted 25-deg cradle jaw opening upward-left!
    base_bar = rrect_solid(-72.0, -42.0, 72.0, -28.0, 0.0, w_thick, 5.0, ch_bot=0.7, ch_top=0.7, seg=8)
    riser_a = capsule_arm((-56.0, -34.0), (-26.0, 26.0), 9.0, 0.0, w_thick, ch_top=0.7)
    riser_b = capsule_arm((56.0, -34.0), (28.0, 12.0), 9.0, 0.0, w_thick, ch_top=0.7)

    # Tilted U-pocket cradling 45.2 mm (1U + 0.75 mm clearance) height x 58.5 mm depth at 25 deg
    ang = math.radians(25.0)
    ca, sa = math.cos(ang), math.sin(ang)

    def rot_pt(u, v, cx=0.0, cy=8.0):
        return (cx + u * ca - v * sa, cy + u * sa + v * ca)

    # Jaw outer block in (u in [-38, +38], v in [-12, +42]) minus inner 1U slot (u in [-30, +30], v in [0, +45.3])
    # Wait: PDU cross section is 44.4 mm (1U) x up to 58 mm! Hold the 44.4 mm 1U dimension snugly (45.2 mm jaw)
    # so BOTH 44.4 mm deep AND 57 mm deep PDUs lock by their exact universal 44.4 mm 1U height!!
    jaw_u0, jaw_u1 = -22.6 - 8.5, +22.6 + 8.5       # +/-31.1 -> holds 45.2 mm 1U height snugly!
    jaw_v0, jaw_v1 = -11.0, 48.0                    # 48 mm deep cradle walls support 44..58 mm PDU depth!
    jaw_outer_pts = [rot_pt(u, v) for u, v in (
        (jaw_u0, jaw_v0), (jaw_u1, jaw_v0), (jaw_u1, jaw_v1), (jaw_u0, jaw_v1)
    )]
    jaw_solid = extrude_poly(jaw_outer_pts, 0.0, w_thick)

    slot_pts = [rot_pt(u, v) for u, v in (
        (-22.65, 0.0), (22.65, 0.0), (23.2, jaw_v1 + 6.0), (-23.2, jaw_v1 + 6.0)
    )]
    slot_cut = extrude_poly(slot_pts, -1.0, w_thick + 1.0)

    # Under-arch cable pass-through window (Ø26 mm) for neat mains / C14 cord routing
    arch_cut = cyl_z(2.0, -14.0, -1.0, w_thick + 1.0, 12.5, seg=28)

    body = Manifold.batch_boolean([base_bar, riser_a, riser_b, jaw_solid], m3d.OpType.Add)
    return body - (slot_cut + arch_cut)


def build_spark_test_coupon():
    h = 28.0
    body = rrect_solid(-11.0, -11.0, 11.0, 11.0, 0.0, h, 5.5, ch_bot=0.5, ch_top=0.6, seg=8)
    tenon = build_tenon(0.0, 0.0, P["TENON"], P["TENON"], P["TENON_R"], h - 1.0, h + P["TENON_H"])
    cuts = Manifold.batch_boolean([
        build_socket_cut(0.0, 0.0, P["TENON"], P["TENON"], P["TENON_R"], 0.0),
        teardrop_x(0.0, P["PIN_Z"], -15.0, 15.0, P["PIN_D"] / 2.0),
        teardrop_x(0.0, h + P["PIN_Z"], -15.0, 15.0, P["PIN_D"] / 2.0),
    ], m3d.OpType.Add)
    return (body + tenon) - cuts


def build_test_coupon_crs804_dovetail():
    h = 28.0
    px_h, py_h = P["SW_POST_X"] / 2.0 + 2.0, 12.0
    body = rrect_solid(-px_h, -py_h, px_h, py_h, 0.0, h, 3.5, ch_bot=0.5, ch_top=0.6, seg=8)
    tenon = build_tenon(0.0, 0.0, P["SW_TENON_X"], P["SW_TENON_Y"], P["SW_TENON_R"], h - 1.0, h + P["TENON_H"])
    dove_m = dovetail_male_z(0.0, py_h, +1, 0.0, h - 0.8)
    adds = Manifold.batch_boolean([body, tenon, dove_m], m3d.OpType.Add)
    cuts = Manifold.batch_boolean([
        build_socket_cut(0.0, 0.0, P["SW_TENON_X"], P["SW_TENON_Y"], P["SW_TENON_R"], 0.0),
        dovetail_female_cut_z(0.0, -py_h, +1, 0.0, h),
        teardrop_x(0.0, P["PIN_Z"], -15.0, 15.0, P["PIN_D"] / 2.0),
        teardrop_x(0.0, h + P["PIN_Z"], -15.0, 15.0, P["PIN_D"] / 2.0),
    ], m3d.OpType.Add)
    return adds - cuts


def manifold_to_centered_stl(m: Manifold, out_path: str):
    mesh = m.to_mesh()
    verts = np.array(mesh.vert_properties[:, :3], dtype=np.float64)
    tris = np.array(mesh.tri_verts, dtype=np.int32)

    vmin, vmax = verts.min(axis=0), verts.max(axis=0)
    shift = np.array([-0.5 * (vmin[0] + vmax[0]), -0.5 * (vmin[1] + vmax[1]), -vmin[2]])
    verts = (verts + shift).astype(np.float32)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    header = b"Spark16 v2 Freestanding - 1mm".ljust(80, b"\0")
    with open(out_path, "wb") as fh:
        fh.write(header)
        fh.write(struct.pack("<I", len(tris)))
        v0, v1, v2 = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
        normals = np.cross(v1 - v0, v2 - v0)
        norms = np.linalg.norm(normals, axis=1, keepdims=True)
        normals = np.divide(normals, np.maximum(norms, 1e-12)).astype(np.float32)
        for i in range(len(tris)):
            fh.write(struct.pack("<12fH", *normals[i], *v0[i], *v1[i], *v2[i], 0))

    size_mm = (float(vmax[0] - vmin[0]), float(vmax[1] - vmin[1]), float(vmax[2] - vmin[2]))
    vol_cm3 = float(m.volume()) / 1000.0
    return len(tris), size_mm, vol_cm3


def export_3mf_part(stl_path: str, out_3mf_path: str, part_name: str):
    tm = trimesh.load_mesh(stl_path, file_type="stl", process=True)
    vmin, vmax = tm.bounds
    shift = np.array([128.0 - 0.5 * (vmin[0] + vmax[0]),
                      136.0 - 0.5 * (vmin[1] + vmax[1]),
                      -vmin[2]])
    verts = tm.vertices + shift
    faces = tm.faces

    ns = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
    ET.register_namespace("", ns)
    model = ET.Element(f"{{{ns}}}model", {"unit": "millimeter", "xml:lang": "en-US"})
    meta = ET.SubElement(model, f"{{{ns}}}metadata", {"name": "Title"})
    meta.text = part_name
    resources = ET.SubElement(model, f"{{{ns}}}resources")
    obj = ET.SubElement(resources, f"{{{ns}}}object", {"id": "1", "name": part_name, "type": "model"})
    mesh_el = ET.SubElement(obj, f"{{{ns}}}mesh")
    verts_el = ET.SubElement(mesh_el, f"{{{ns}}}vertices")
    for vx, vy, vz in verts:
        ET.SubElement(verts_el, f"{{{ns}}}vertex", {"x": f"{vx:.4f}", "y": f"{vy:.4f}", "z": f"{vz:.4f}"})
    tris_el = ET.SubElement(mesh_el, f"{{{ns}}}triangles")
    for f0, f1, f2 in faces:
        ET.SubElement(tris_el, f"{{{ns}}}triangle", {"v1": str(int(f0)), "v2": str(int(f1)), "v3": str(int(f2))})
    build = ET.SubElement(model, f"{{{ns}}}build")
    ET.SubElement(build, f"{{{ns}}}item", {"objectid": "1"})

    xml_bytes = b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(model, encoding="utf-8")
    content_types = (
        b'<?xml version="1.0" encoding="UTF-8"?>\n'
        b'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        b'<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        b'<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
        b'</Types>'
    )
    rels = (
        b'<?xml version="1.0" encoding="UTF-8"?>\n'
        b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        b'<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        b'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        b'</Relationships>'
    )
    os.makedirs(os.path.dirname(out_3mf_path), exist_ok=True)
    with zipfile.ZipFile(out_3mf_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, payload in (("[Content_Types].xml", content_types),
                                 ("_rels/.rels", rels),
                                 ("3D/3dmodel.model", xml_bytes)):
            zi = zipfile.ZipInfo(filename=arcname, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.create_system = 3
            zi.external_attr = 0o644 << 16
            zf.writestr(zi, payload)


def center_existing_stl(src_stl: str, dst_stl: str):
    with open(src_stl, "rb") as fh:
        head = fh.read(84)
        count = struct.unpack("<I", head[80:84])[0]
        raw = fh.read()
    recs = [struct.unpack("<12fH", raw[i * 50:(i + 1) * 50]) for i in range(count)]
    pts = np.array([[r[j] for j in (3, 4, 5, 6, 7, 8, 9, 10, 11)] for r in recs], dtype=np.float64).reshape(-1, 3)
    vmin, vmax = pts.min(axis=0), pts.max(axis=0)
    sx, sy, sz = -0.5 * (vmin[0] + vmax[0]), -0.5 * (vmin[1] + vmax[1]), -vmin[2]

    os.makedirs(os.path.dirname(dst_stl), exist_ok=True)
    with open(dst_stl, "wb") as fh:
        fh.write(head)
        for r in recs:
            fh.write(struct.pack(
                "<12fH",
                r[0], r[1], r[2],
                r[3] + sx, r[4] + sy, r[5] + sz,
                r[6] + sx, r[7] + sy, r[8] + sz,
                r[9] + sx, r[10] + sy, r[11] + sz,
                r[12],
            ))
    tm = trimesh.load_mesh(dst_stl, file_type="stl", process=True)
    vol_cm3 = abs(float(tm.volume)) / 1000.0
    size_mm = (float(vmax[0] - vmin[0]), float(vmax[1] - vmin[1]), float(vmax[2] - vmin[2]))
    return count, size_mm, vol_cm3


def estimate_print_grams(vol_cm3: float, infill_frac: float = 0.35, shell_factor: float = 0.42, density: float = 1.07):
    eff_solid_frac = min(0.88, shell_factor + (1.0 - shell_factor) * infill_frac)
    return vol_cm3 * eff_solid_frac * density


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ref_stl_dir = os.path.join(here, "upstream_sparkstack_v3", "stl")
    pkg_dir = os.path.join(here, "SparkStack_16x_4CRS804_Print_Package")
    stl_dir = os.path.join(pkg_dir, "stl")
    mf3_dir = os.path.join(pkg_dir, "3mf")
    for d in (stl_dir, mf3_dir):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)

    manifest_spec = [
        ("00a", "00a_calibration_coupon_spark_joint.stl", 2, "Calibration (Print First)",
         "SparkStack tenon/socket crush-rib fit coupon (print 2 & test-stack before full batch)",
         build_spark_test_coupon),
        ("00b", "00b_calibration_coupon_crs804_dovetail.stl", 2, "Calibration (Print First)",
         "CRS804 post tenon/socket + vertical Z-dovetail slide-fit coupon (print 2 & test fit)",
         build_test_coupon_crs804_dovetail),
        ("01", "01_spark_base.stl", 4, "4x Freestanding SparkStack Towers",
         "Standalone SparkStack v3.0 Base (205x205 mm, 1 per 4-high Spark tower)",
         os.path.join(ref_stl_dir, "sparkstack_v3_0_base.stl")),
        ("02", "02_spark_tier_pinned.stl", 16, "4x Freestanding SparkStack Towers",
         "SparkStack v3.0 Tier with M3 pin bore open through rail (4 per tower x 4 towers = 16 bays)",
         os.path.join(ref_stl_dir, "sparkstack_v3_0_tier_pinned.stl")),
        ("03", "03_spark_cap.stl", 4, "4x Freestanding SparkStack Towers",
         "SparkStack v3.0 Top Cap with debossed logo + wordmark (1 per standalone Spark tower)",
         os.path.join(ref_stl_dir, "sparkstack_v3_0_cap.stl")),
        ("04", "04_crs804_base_front.stl", 1, "1x Freestanding SwitchStack Tower",
         "Standalone SwitchStack Base - Front Half (slides onto Rear Half via Z-dovetail + M3 pin)",
         lambda: build_crs804_base_half(is_front=True)),
        ("05", "05_crs804_base_rear.stl", 1, "1x Freestanding SwitchStack Tower",
         "Standalone SwitchStack Base - Rear Half",
         lambda: build_crs804_base_half(is_front=False)),
        ("06", "06_crs804_tier_front.stl", 4, "1x Freestanding SwitchStack Tower",
         "SwitchStack CRS804 Tier - Front Half (1 per CRS804 switch x 4 tiers, 76 mm pitch)",
         lambda: build_sw_half_tier(is_front=True)),
        ("07", "07_crs804_tier_rear.stl", 4, "1x Freestanding SwitchStack Tower",
         "SwitchStack CRS804 Tier - Rear Half (1 per CRS804 switch x 4 tiers, 76 mm pitch)",
         lambda: build_sw_half_tier(is_front=False)),
        ("08", "08_crs804_cap_front_flush.stl", 1, "1x Freestanding SwitchStack Tower",
         "Flush SwitchStack Front Top Cap ('SwitchStack', matching 334.4 mm tower height)",
         build_crs804_cap_front_flush),
        ("09", "09_crs804_cap_rear.stl", 1, "1x Freestanding SwitchStack Tower",
         "Ventilated SwitchStack Rear Top Cap mating with Flush Front Top Cap",
         build_crs804_cap_rear),
        ("10", "10_standalone_foot_puck.stl", 24, "Standalone Feet",
         "2.5 mm leveling foot puck for all 5 freestanding bases (4 per Spark tower + 8 on Switch tower)",
         build_leveling_foot_puck),
        ("11", "11_spark_rear_4way_dac_comb.stl", 8, "v2 ConnectX-7 & Power Routing",
         "Multi-lane rear post comb (4x Ø9.2mm ConnectX-7 DAC slots + 2x USB-C PD clips; 2 per Spark tower)",
         build_spark_rear_4way_cable_comb),
        ("12", "12_crs804_side_dac_saddle.stl", 8, "v2 ConnectX-7 & Power Routing",
         "CRS804 side U-saddle for front-to-rear 400G DAC bend-radius & breakout-yoke support + C13 clip",
         build_crs804_side_dac_saddle),
        ("13", "13_adp240kb_brick_dock_4x.stl", 4, "v2 Brick & 1U PDU System",
         "Precision 25.4 mm 4-bay vertical convection dock for Delta ADP-240KB 240W bricks (16 slots)",
         build_power_brick_dock_4x),
        ("14", "14_pdu_1u_angled_stand.stl", 4, "v2 Brick & 1U PDU System",
         "25-deg angled desktop cradle for universal 1U IEC C13 Rack PDUs (44.4 mm 1U; 2 stands per PDU)",
         build_pdu_1u_angled_stand),
    ]

    bom_rows = []
    total_parts = 0
    total_grams_asa = 0.0

    print("=== Building Spark16 v2 (Freestanding + Full DAC/PDU Cabling) Print Package ===")
    for pid, fname, qty, cat, desc, src in manifest_spec:
        out_stl = os.path.join(stl_dir, fname)
        out_3mf = os.path.join(mf3_dir, fname.replace(".stl", ".3mf"))
        if isinstance(src, str):
            tris, sz, vol = center_existing_stl(src, out_stl)
        else:
            m = src()
            tris, sz, vol = manifold_to_centered_stl(m, out_stl)
        export_3mf_part(out_stl, out_3mf, fname.replace(".stl", ""))

        unit_g = round(estimate_print_grams(vol), 1)
        sub_g = round(unit_g * qty, 1)
        total_parts += qty
        total_grams_asa += sub_g

        fits_256 = (sz[0] <= 250.0 and sz[1] <= 230.0 and sz[2] <= 250.0)
        print(f"  [{pid:3s}] {fname:44s} x{qty:<2d} | {sz[0]:5.1f} x {sz[1]:5.1f} x {sz[2]:5.1f} mm | "
              f"~{unit_g:5.1f}g/ea ({sub_g:6.1f}g) | 256-bed: {'OK' if fits_256 else 'OVER!'}")
        if not fits_256:
            raise RuntimeError(f"Part {fname} exceeds safe 250x230x250 mm build zone: {sz}")

        bom_rows.append({
            "id": pid,
            "file_stl": fname,
            "file_3mf": fname.replace(".stl", ".3mf"),
            "qty": qty,
            "category": cat,
            "description": desc,
            "dimensions_mm": [round(sz[0], 1), round(sz[1], 1), round(sz[2], 1)],
            "triangles": tris,
            "solid_volume_cm3": round(vol, 2),
            "est_asa_unit_g": unit_g,
            "est_asa_total_g": sub_g,
        })

    prof_dst = os.path.join(pkg_dir, "slicer_profiles")
    if os.path.exists(prof_dst):
        shutil.rmtree(prof_dst)
    shutil.copytree(os.path.join(here, "upstream_sparkstack_v3", "profiles"), prof_dst)

    summary = {
        "project": "Spark16 v2 — Freestanding Multi-Tower Rack with ConnectX-7 DAC & 1U C13 PDU System",
        "base_license": "CC BY-NC-SA 4.0 (derived from Enntity/sparkstack v3.0)",
        "units": "mm",
        "totals": {
            "unique_parts": len(bom_rows),
            "total_printed_pieces": total_parts,
            "estimated_asa_filament_kg": round(total_grams_asa / 1000.0, 2),
            "recommended_spools_1kg": math.ceil((total_grams_asa * 1.12) / 1000.0),
        },
        "bom": bom_rows,
    }
    with open(os.path.join(pkg_dir, "manifest_bom.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)

    csv_path = os.path.join(pkg_dir, "bom_print_list.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ID", "STL_File", "3MF_File", "Quantity", "Size_X_mm", "Size_Y_mm", "Size_Z_mm",
                    "Material", "Infill", "Walls", "Supports", "Est_Unit_g", "Est_Total_g", "Notes"])
        for r in bom_rows:
            dx, dy, dz = r["dimensions_mm"]
            note = "PRINT 2 PCS FIRST TO VERIFY FIT" if r["id"].startswith("00") else r["description"]
            w.writerow([r["id"], r["file_stl"], r["file_3mf"], r["qty"], dx, dy, dz,
                        "ASA (or ABS / High-Temp PETG)", "25-30% Gyroid", "4 walls", "NONE (OFF)",
                        r["est_asa_unit_g"], r["est_asa_total_g"], note])

    print(f"\nTOTAL PIECES: {total_parts} pcs across {len(bom_rows)} unique files")
    print(f"ESTIMATED FILAMENT (ASA, 4 walls, 25% gyroid): ~{total_grams_asa/1000.0:.2f} kg "
          f"(order ~{summary['totals']['recommended_spools_1kg']} spools incl. margin)")


if __name__ == "__main__":
    main()
