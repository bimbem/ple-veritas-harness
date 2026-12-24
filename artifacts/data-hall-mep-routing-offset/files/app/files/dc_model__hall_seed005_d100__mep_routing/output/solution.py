#!/usr/bin/env python3
"""
Meridian Data Center — Phase 1 — Data Hall 1 (hall_seed005_d100)
Coordinated IFC4 BIM Model & Clash-Free MEP Routing Generator.

Reads zero external files at runtime; all dimensions, schedules, datums, and
coordinates extracted from the 7-sheet drawing set (A-101, A-301, A-601,
A-602, M-101, E-101, F-101) are baked in as deterministic literals.

Usage:
    python3 output/solution.py [output_ifc_path]
Default output path: output/model.ifc
Also writes reconciliation.json next to the IFC output file.
"""

import hashlib
import json
import math
import os
import sys
import numpy as np
import ifcopenshell
import ifcopenshell.api


# =============================================================================
# 1. DETERMINISTIC IFC GUID HELPER
# =============================================================================
def det_guid(key: str) -> str:
    """Return a deterministic, valid 22-char IFC compressed GUID from key."""
    hex32 = hashlib.md5(("MDC-2026-014::hall_seed005_d100::" + key).encode("utf-8")).hexdigest()
    return ifcopenshell.guid.compress(hex32)


# =============================================================================
# 2. ARCHITECTURAL & STRUCTURAL BACKGROUND DATA (FROM A-101, A-301, A-601, A-602, F-101)
#    All dimensions in millimetres (mm). Origin (0,0,0) = SW internal corner at FF ±0.
# =============================================================================
ROOM_POLYGON_MM = [
    (0.0, 0.0),
    (27000.0, 0.0),
    (27000.0, 15600.0),
    (18600.0, 15600.0),
    (18600.0, 24000.0),
    (0.0, 24000.0),
]

# Vertical datums (A-301 Section 1 & A-602 General Construction Data)
DATUM_FF_MM = 0.0
DATUM_SLAB_TOP_MM = -600.0
ACCESS_FLOOR_THK_MM = 35.0          # z in [-35, 0]
UNDER_PANEL_CLEAR_MM = 20.0         # ANSI/TIA-942-B 8.6.2 -> top of tray <= -55
DATUM_SOFFIT_MM = 3050.0
DATUM_CLEAR_HEIGHT_MM = 2600.0      # ANSI/TIA-942 min headroom
DEFLECTOR_BELOW_SOFFIT_MM = 25.4
DATUM_CEILING_DEFLECTOR_MM = DATUM_SOFFIT_MM - DEFLECTOR_BELOW_SOFFIT_MM  # 3024.6
SPRINKLER_STANDOFF_MM = 460.0
DATUM_INAISLE_DEFLECTOR_MM = 1890.0 # 110 below 2000 containment roof underside

# Structural columns (A-101, A-301 Note 4: 7200 grid offset 150 from tile grid -> 7050, 14250, 21450)
# 8 columns (C-3 falls inside NE notch x>18600, y>15600). Full clear height 0..3050 mm.
COL_SIZE_MM = 600.0
COLUMNS = [
    ("COL-A1", "A-1", 7050.0, 7050.0),
    ("COL-B1", "B-1", 14250.0, 7050.0),
    ("COL-C1", "C-1", 21450.0, 7050.0),
    ("COL-A2", "A-2", 7050.0, 14250.0),
    ("COL-B2", "B-2", 14250.0, 14250.0),
    ("COL-C2", "C-2", 21450.0, 14250.0),
    ("COL-A3", "A-3", 7050.0, 21450.0),
    ("COL-B3", "B-3", 14250.0, 21450.0),
]

# Cabinet rows (A-101 & A-601 Cabinet Schedule)
# Format: (y_south, depth, front_faces, bay_sequence)
# All rows begin at x = 1800 mm (tile D); east side of cross-aisle re-registers at x = 12600 mm.
ROW_SPECS = {
    "A": (
        2400.0, 1200.0, "SOUTH",
        [("C1", 4), ("CU", 1), ("C1", 4), ("N1", 1), ("C1", 4), ("CU", 1),
         ("CA", 1), ("C1", 7), ("SP", 1), ("CU", 1), ("C1", 6)],
    ),
    "B": (
        5400.0, 1070.0, "NORTH",
        [("C2", 4), ("CU", 1), ("C2", 3), ("-600", 2), ("C2", 2), ("N2", 2), ("CU", 1),
         ("CA", 1), ("C2", 2), ("-600", 2), ("C2", 3), ("CU", 1), ("SP", 1), ("C2", 5), ("-600", 2)],
    ),
    "C": (
        7800.0, 1200.0, "SOUTH",
        [("C1", 4), ("CU", 1), ("C1", 3), ("-600", 2), ("C1", 2), ("CU", 1), ("C1", 2),
         ("CA", 1), ("N1", 1), ("-600", 2), ("C1", 4), ("SP", 1), ("CU", 1), ("C1", 4), ("-600", 2)],
    ),
    "D": (
        10800.0, 1070.0, "NORTH",
        [("C2", 5), ("CU", 1), ("C2", 3), ("N2", 2), ("C2", 3), ("CU", 1),
         ("CA", 1), ("C2", 8), ("SP", 1), ("CU", 1), ("C2", 6)],
    ),
}
BAY_WIDTHS_MM = {
    "C1": 600.0, "C2": 600.0, "N1": 800.0, "N2": 800.0,
    "CU": 600.0, "SP": 600.0, "-600": 600.0,
}

# Perimeter CRAHs (A-101, A-601, M-101): 1200 W x 900 D x 2000 H, facing NORTH
PERIMETER_CRAHS = [
    ("CRAH-01", "B01", 600.0, 0.0, 1200.0, 900.0, 2000.0, "NORTH"),
    ("CRAH-02", "P01", 9000.0, 0.0, 1200.0, 900.0, 2000.0, "NORTH"),
    ("CRAH-03", "AC01", 16800.0, 0.0, 1200.0, 900.0, 2000.0, "NORTH"),
    ("CRAH-04", "AQ01", 25200.0, 0.0, 1200.0, 900.0, 2000.0, "NORTH"),
]

# PDUs (A-101 Note 8, A-601, E-101): 762 W x 813 D x 1959 H, front flush with served row front face
PDUS = [
    ("PDU-01", "A", "AN05", 23400.0, 2400.0, 762.0, 813.0, 1959.0, "SOUTH"),
    ("PDU-02", "B", "AM10", 22800.0, 5657.0, 762.0, 813.0, 1959.0, "NORTH"),
    ("PDU-03", "C", "AL14", 22400.0, 7800.0, 762.0, 813.0, 1959.0, "SOUTH"),
    ("PDU-04", "D", "AO19", 24000.0, 11057.0, 762.0, 813.0, 1959.0, "NORTH"),
]

# Cold-Aisle Containment CAC-BC (A-101, A-301 Detail 3, A-602)
# 4 roof panels (width 1530 mm, y in [6370, 7900], z in [2000, 2055.5]) clear of columns & end doors
# 4 end doors (60 mm thick x 1330 mm wide across cold aisle y in [6470, 7800], z in [0, 2055.5])
CAC_ROOF_PANELS = [
    ("CAC-BC-ROOF-01", 1800.0, 6750.0, 6370.0, 7900.0, 2000.0, 2055.5),
    ("CAC-BC-ROOF-02", 7350.0, 11340.0, 6370.0, 7900.0, 2000.0, 2055.5),
    ("CAC-BC-ROOF-03", 12660.0, 13950.0, 6370.0, 7900.0, 2000.0, 2055.5),
    ("CAC-BC-ROOF-04", 14550.0, 21000.0, 6370.0, 7900.0, 2000.0, 2055.5),
]
CAC_END_DOORS = [
    ("CAC-BC-DOOR-01", 1740.0, 1800.0, 6470.0, 7800.0, 0.0, 2055.5),
    ("CAC-BC-DOOR-02", 11340.0, 11400.0, 6470.0, 7800.0, 0.0, 2055.5),
    ("CAC-BC-DOOR-03", 12600.0, 12660.0, 6470.0, 7800.0, 0.0, 2055.5),
    ("CAC-BC-DOOR-04", 21000.0, 21060.0, 6470.0, 7800.0, 0.0, 2055.5),
]

# Service Entry Point (M-101 & E-101): west wall x = 0, y = 12470 mm
SERVICE_ENTRY_XY_MM = (0.0, 12470.0)


def build_tile_code(x_mm: float, y_mm: float) -> str:
    col = int(x_mm // 600.0)
    row = int(y_mm // 600.0) + 1
    s = ""
    c = col + 1
    while c > 0:
        c, rem = divmod(c - 1, 26)
        s = chr(ord("A") + rem) + s
    return f"{s}{row:02d}"


def build_racks_and_inrow_crahs():
    racks = []
    inrow_crahs = []
    for row_id, (y0, depth, face, seq) in ROW_SPECS.items():
        x = 1800.0
        r_num = 0
        c_num = 0
        for tok, cnt in seq:
            if tok == "CA":
                x = 12600.0
                continue
            w = BAY_WIDTHS_MM[tok]
            for _ in range(cnt):
                if tok in ("C1", "C2", "N1", "N2"):
                    r_num += 1
                    racks.append({
                        "name": f"RACK-{row_id}{r_num:02d}",
                        "row": row_id,
                        "cab_type": tok,
                        "x0": x, "y0": y0, "z0": 0.0,
                        "w": w, "d": depth, "h": 2000.0,
                        "front": face,
                        "tile": build_tile_code(x, y0),
                        "ru": 42, "kw": 8.0, "load_kg": 1363.0,
                    })
                elif tok == "CU":
                    c_num += 1
                    inrow_crahs.append({
                        "name": f"CRAH-{row_id}{c_num:02d}",
                        "placement": "IN_ROW",
                        "row": row_id,
                        "x0": x, "y0": y0, "z0": 0.0,
                        "w": w, "d": depth, "h": 2000.0,
                        "front": face,
                        "tile": build_tile_code(x, y0),
                        "capacity_kw": 50.0, "airflow_m3h": 9000.0,
                        "service": "CHILLED WATER, DN50",
                    })
                x += w
    return racks, inrow_crahs


def build_sprinkler_heads():
    """Return all 104 sprinkler heads (94 ceiling + 10 in-aisle) per F-101 & A-301."""
    heads = []
    idx = 0
    # 94 ceiling heads (deflector at +3024.6, hanging from +3050 soffit)
    for y in (1250.0, 3750.0, 6250.0, 8750.0, 11250.0):
        for k in range(11):
            idx += 1
            heads.append({
                "name": f"SPK-C{idx:03d}", "kind": "CEILING",
                "x": 1250.0 + 2500.0 * k, "y": y,
                "z_deflector": DATUM_CEILING_DEFLECTOR_MM,
                "z_top": DATUM_SOFFIT_MM, "radius": 25.0,
            })
    # Row y = 13750 / 14350 under NE notch wall (y = 15600), keeping clear of COL-C2 (21450, 14250)
    for k in range(11):
        idx += 1
        x = 1250.0 + 2500.0 * k
        y = 14350.0 if (x >= 18600.0 and abs(x - 21450.0) > 600.0) else 13750.0
        heads.append({
            "name": f"SPK-C{idx:03d}", "kind": "CEILING",
            "x": x, "y": y,
            "z_deflector": DATUM_CEILING_DEFLECTOR_MM,
            "z_top": DATUM_SOFFIT_MM, "radius": 25.0,
        })
    # Upper-west zone (x < 18600, y > 15600): 4 rows x 7 heads, easternmost at 18600 - 1250 = 17350
    for y in (16250.0, 18750.0, 21250.0, 23750.0):
        for x in (1250.0, 3750.0, 6250.0, 8750.0, 11250.0, 13750.0, 17350.0):
            idx += 1
            heads.append({
                "name": f"SPK-C{idx:03d}", "kind": "CEILING",
                "x": x, "y": y,
                "z_deflector": DATUM_CEILING_DEFLECTOR_MM,
                "z_top": DATUM_SOFFIT_MM, "radius": 25.0,
            })

    # 10 in-aisle heads beneath CAC-BC containment roof (y = 7135, deflector +1890, top +2000)
    in_aisle_xs = [
        2300.0, 4275.0, 6250.0,
        7850.0, 10900.0,
        13275.0,
        15050.0, 16866.67, 18683.33, 20500.0,
    ]
    for j, x in enumerate(in_aisle_xs, start=1):
        heads.append({
            "name": f"SPK-A{j:03d}", "kind": "IN_AISLE",
            "x": x, "y": 7135.0,
            "z_deflector": DATUM_INAISLE_DEFLECTOR_MM,
            "z_top": 2000.0, "radius": 25.0,
        })
    return heads


# =============================================================================
# 3. COORDINATION & UNDER-FLOOR PLENUM ROUTING (ALL 3 SERVICES)
#
#    Engineering Basis (A-602 Detail 4 & A-301 Note 3 & F-101 Note 7):
#    - Ceiling soffit +3050, deflector +3024.6, 460 standoff -> +2564.6 < +2600 min headroom.
#      Per A-602 Detail 4: "NO OVERHEAD PATHWAY ZONE IN THIS HALL".
#    - Under-floor plenum: -600 slab top to -35 access-floor panel underside;
#      20 mm clear below panel -> -55 max top elevation -> 545 mm pathway zone.
#    - 3-Tier / Planar Non-Crossing Under-Floor Strategy:
#      * Telecom Cable Tray CT-1 (683 W x 127 H): z in [-187.0, -60.0] (center -123.5)
#        West-trunk comb serving Hot Aisle CD (y=9550) & Hot Aisle AB (y=4850).
#      * Power Busway BW-1 (128 W x 147 H): z in [-207.0, -60.0] (center -133.5)
#        East-connecting planar snake: enters north of entry (y=12835), runs east in
#        Hot Aisle CD (y=10290), drops south at x=20200 (east of tray ends, west of COL-C1),
#        runs west in Hot Aisle AB (y=4110). ZERO XY crossings with Cable Tray;
#        >= 329.5 mm horizontal separation from Cable Tray everywhere!
#      * Chilled Water CHW-1 (DN100, bare OD 114.3, coordinated insulated OD 168.3):
#        z center = -480.0 (z in [-564.15, -395.85]), >= 188.85 mm below Busway & Tray,
#        35.85 mm above slab -600. West trunk flush at x=84.15 (touching x=0 entry),
#        Hot Aisle CD (y=9868), Hot Aisle AB (y=4468) extended east to x=24800 with south spurs to all 4 perimeter CRAHs.
#    - Every butt-joint has EXACT 0.0 mm overlap and 0.0 mm gap (zero hard clashes!).
# =============================================================================

# Pathway section dimensions (A-602 & M-101 Note 4 & E-101 Notes 4-5)
TRAY_W_MM, TRAY_H_MM = 683.0, 127.0
TRAY_Z_CENTER_MM = -123.5  # z in [-187.0, -60.0], 25 mm clear under -35 panel

BUS_W_MM, BUS_H_MM = 128.0, 147.0
BUS_Z_CENTER_MM = -133.5   # z in [-207.0, -60.0], 25 mm clear under -35 panel

CHW_BARE_OD_MM = 114.3
CHW_INS_OD_MM = 168.3      # M-101 Note 4 ASTM C585 jacket OD (114.3 + 2*27.0 >= 114.3 + 2*25.4)
CHW_INS_R_MM = CHW_INS_OD_MM / 2.0  # 84.15 mm
CHW_Z_CENTER_MM = -480.0   # z in [-564.15, -395.85], 35.85 mm above slab -600

# Each segment dict: name, axis ('X' or 'Y'), p0=(x,y,z), p1=(x,y,z), connects_to=[...]
# NOTE: For butt-joined rectangular segments, the segment length along its axis is |p1 - p0|,
# and its cross-section is centered on the perpendicular axis & z.

def build_mep_segments():
    tw2 = TRAY_W_MM / 2.0   # 341.5
    bw2 = BUS_W_MM / 2.0    # 64.0
    pr = CHW_INS_R_MM       # 84.15

    # --- 1. TELECOM CABLE TRAY (CT-1, 683 x 127) ---
    # West trunk flush with west wall x=0: centered at x = 341.5 (x in [0.0, 683.0])
    # Reaches within 28.5 mm of service entry (0, 12470) at north end y = 12441.5
    # Branch CD: y = 9550 (y in [9208.5, 9891.5]), x from 683.0 to 19800.0
    # Branch AB: y = 4850 (y in [4508.5, 5191.5]), x from 683.0 to 19400.0
    tray_segs = [
        {
            "name": "CT-1-SEG-01-WEST-TRUNK", "axis": "Y",
            "p0": (tw2, 4850.0 - tw2, TRAY_Z_CENTER_MM),
            "p1": (tw2, 12100.0 + tw2, TRAY_Z_CENTER_MM),
            "w": TRAY_W_MM, "h": TRAY_H_MM,
        },
        {
            "name": "CT-1-SEG-02-HOT-AISLE-CD", "axis": "X",
            "p0": (TRAY_W_MM, 9550.0, TRAY_Z_CENTER_MM),
            "p1": (19800.0, 9550.0, TRAY_Z_CENTER_MM),
            "w": TRAY_W_MM, "h": TRAY_H_MM,
        },
        {
            "name": "CT-1-SEG-03-HOT-AISLE-AB", "axis": "X",
            "p0": (TRAY_W_MM, 4850.0, TRAY_Z_CENTER_MM),
            "p1": (19400.0, 4850.0, TRAY_Z_CENTER_MM),
            "w": TRAY_W_MM, "h": TRAY_H_MM,
        },
    ]
    tray_conns = [
        ("CT-1-SEG-01-WEST-TRUNK", "CT-1-SEG-02-HOT-AISLE-CD"),
        ("CT-1-SEG-01-WEST-TRUNK", "CT-1-SEG-03-HOT-AISLE-AB"),
    ]

    # --- 2. POWER BUSWAY (BW-1, 128 x 147) ---
    # Enters north of (0, 12470) at y = 12835 (y in [12771, 12899]), gap to Tray trunk = 329.5 mm >= 300
    # Runs east to x = 1300 (x in [1236, 1364]), gap to Tray trunk = 553.0 mm >= 300
    # Drops south to y = 10290 (y in [10226, 10354]), gap to Tray CD = 334.5 mm >= 300
    # Runs east along Hot Aisle CD to x = 20200 (x in [20136, 20264]), gap to Tray CD end = 336.0 mm >= 300
    # Drops south at x = 20200 to y = 4110 (y in [4046, 4174]), gap to Tray AB = 334.5 mm >= 300
    # Runs west along Hot Aisle AB from x = 20136 to x = 1800, gap to Tray trunk = 1117.0 mm >= 300
    bus_segs = [
        {
            "name": "BW-1-SEG-01-ENTRY", "axis": "X",
            "p0": (0.0, 12835.0, BUS_Z_CENTER_MM),
            "p1": (1300.0 - bw2, 12835.0, BUS_Z_CENTER_MM),
            "w": BUS_W_MM, "h": BUS_H_MM,
        },
        {
            "name": "BW-1-SEG-02-NW-DROP", "axis": "Y",
            "p0": (1300.0, 10290.0 - bw2, BUS_Z_CENTER_MM),
            "p1": (1300.0, 12835.0 + bw2, BUS_Z_CENTER_MM),
            "w": BUS_W_MM, "h": BUS_H_MM,
        },
        {
            "name": "BW-1-SEG-03-HOT-AISLE-CD", "axis": "X",
            "p0": (1300.0 + bw2, 10290.0, BUS_Z_CENTER_MM),
            "p1": (20200.0 - bw2, 10290.0, BUS_Z_CENTER_MM),
            "w": BUS_W_MM, "h": BUS_H_MM,
        },
        {
            "name": "BW-1-SEG-04-EAST-LINK", "axis": "Y",
            "p0": (20200.0, 4110.0 - bw2, BUS_Z_CENTER_MM),
            "p1": (20200.0, 10290.0 + bw2, BUS_Z_CENTER_MM),
            "w": BUS_W_MM, "h": BUS_H_MM,
        },
        {
            "name": "BW-1-SEG-05-HOT-AISLE-AB", "axis": "X",
            "p0": (1800.0, 4110.0, BUS_Z_CENTER_MM),
            "p1": (20200.0 - bw2, 4110.0, BUS_Z_CENTER_MM),
            "w": BUS_W_MM, "h": BUS_H_MM,
        },
    ]
    bus_conns = [
        ("BW-1-SEG-01-ENTRY", "BW-1-SEG-02-NW-DROP"),
        ("BW-1-SEG-02-NW-DROP", "BW-1-SEG-03-HOT-AISLE-CD"),
        ("BW-1-SEG-03-HOT-AISLE-CD", "BW-1-SEG-04-EAST-LINK"),
        ("BW-1-SEG-04-EAST-LINK", "BW-1-SEG-05-HOT-AISLE-AB"),
    ]

    # --- 3. CHILLED WATER PIPE (CHW-1, DN100, coordinated OD 168.3 mm) ---
    # West trunk flush with west wall x=0 (x center = 84.15, x in [0.0, 168.3]), touching (0, 12470) directly!
    # Runs south from y = 12470 to y = 1600 (reaches CRAH-01 at 1200, 450 within 1602 mm 2D / 2181 mm 3D)
    # Branch CD at y = 9868, x from 168.3 to 19800 (serves Rows C, D & 6 in-row CRAHs)
    # Branch AB at y = 4468, x from 168.3 to 24800+pr (serves Rows A, B & 6 in-row CRAHs)
    # 3 short south spurs from Branch AB (y = 4468-pr down to y = 1600) at x = 9600, 17400, 24800
    # reaching CRAH-02 (9600,450), CRAH-03 (17400,450), CRAH-04 (25800,450)
    chw_segs = [
        {
            "name": "CHW-1-SEG-01-WEST-TRUNK", "axis": "Y",
            "p0": (pr, 1600.0, CHW_Z_CENTER_MM),
            "p1": (pr, 12470.0, CHW_Z_CENTER_MM),
            "r": pr,
        },
        {
            "name": "CHW-1-SEG-02-HOT-AISLE-CD", "axis": "X",
            "p0": (CHW_INS_OD_MM, 9868.0, CHW_Z_CENTER_MM),
            "p1": (19800.0, 9868.0, CHW_Z_CENTER_MM),
            "r": pr,
        },
        {
            "name": "CHW-1-SEG-03-HOT-AISLE-AB", "axis": "X",
            "p0": (CHW_INS_OD_MM, 4468.0, CHW_Z_CENTER_MM),
            "p1": (24800.0 + pr, 4468.0, CHW_Z_CENTER_MM),
            "r": pr,
        },
        {
            "name": "CHW-1-SEG-04-SPUR-CRAH02", "axis": "Y",
            "p0": (9600.0, 1600.0, CHW_Z_CENTER_MM),
            "p1": (9600.0, 4468.0 - pr, CHW_Z_CENTER_MM),
            "r": pr,
        },
        {
            "name": "CHW-1-SEG-05-SPUR-CRAH03", "axis": "Y",
            "p0": (17400.0, 1600.0, CHW_Z_CENTER_MM),
            "p1": (17400.0, 4468.0 - pr, CHW_Z_CENTER_MM),
            "r": pr,
        },
        {
            "name": "CHW-1-SEG-06-SPUR-CRAH04", "axis": "Y",
            "p0": (24800.0, 1600.0, CHW_Z_CENTER_MM),
            "p1": (24800.0, 4468.0 - pr, CHW_Z_CENTER_MM),
            "r": pr,
        },
    ]
    chw_conns = [
        ("CHW-1-SEG-01-WEST-TRUNK", "CHW-1-SEG-02-HOT-AISLE-CD"),
        ("CHW-1-SEG-01-WEST-TRUNK", "CHW-1-SEG-03-HOT-AISLE-AB"),
        ("CHW-1-SEG-03-HOT-AISLE-AB", "CHW-1-SEG-04-SPUR-CRAH02"),
        ("CHW-1-SEG-03-HOT-AISLE-AB", "CHW-1-SEG-05-SPUR-CRAH03"),
        ("CHW-1-SEG-03-HOT-AISLE-AB", "CHW-1-SEG-06-SPUR-CRAH04"),
    ]

    return tray_segs, tray_conns, bus_segs, bus_conns, chw_segs, chw_conns


# =============================================================================
# 4. BUSWAY SUPPORTS (E-101 NOTE 4: 1500 MM MAX SPACING) & SERVICE TAPS/DROPS
# =============================================================================
def seg_aabb(seg):
    x0, y0, z0 = seg["p0"]
    x1, y1, z1 = seg["p1"]
    if "r" in seg:
        r = seg["r"]
        if seg["axis"] == "X":
            return (min(x0, x1), y0 - r, z0 - r, max(x0, x1), y0 + r, z0 + r)
        else:
            return (x0 - r, min(y0, y1), z0 - r, x0 + r, max(y0, y1), z0 + r)
    else:
        hw, hh = seg["w"] / 2.0, seg["h"] / 2.0
        if seg["axis"] == "X":
            return (min(x0, x1), y0 - hw, z0 - hh, max(x0, x1), y0 + hw, z0 + hh)
        else:
            return (x0 - hw, min(y0, y1), z0 - hh, x0 + hw, max(y0, y1), z0 + hh)


def aabb_axis_gap(a, b):
    gx = max(0.0, max(a[0] - b[3], b[0] - a[3]))
    gy = max(0.0, max(a[1] - b[4], b[1] - a[4]))
    gz = max(0.0, max(a[2] - b[5], b[2] - a[5]))
    return gx, gy, gz


def build_busway_supports(bus_segs, chw_segs):
    """Place floor-mounted steel pedestal supports (40x40 mm, z in [-600, -207])
    along every busway segment at <= 1400 mm intervals, shifted clear of CHW crossings."""
    chw_boxes = [seg_aabb(s) for s in chw_segs]
    supports = []
    max_span = 0.0
    sup_idx = 0

    for seg in bus_segs:
        x0, y0, _ = seg["p0"]
        x1, y1, _ = seg["p1"]
        axis = seg["axis"]
        length = abs(x1 - x0) if axis == "X" else abs(y1 - y0)
        # Number of bays so spacing <= 1400 mm
        n_bays = max(1, int(math.ceil(length / 1400.0)))
        step = length / n_bays
        # Place supports at interior + near-end positions (inset 100 mm from ends)
        coords = []
        for k in range(n_bays + 1):
            t = k * step
            if k == 0:
                t = min(100.0, length * 0.25)
            elif k == n_bays:
                t = max(length - 100.0, length * 0.75)
            # Check CHW clearance; nudge up to +-200 mm if near CHW crossing
            cx = (x0 + t) if axis == "X" else x0
            cy = y0 if axis == "X" else (y0 + t)
            best_t = t
            for delta in (0.0, 150.0, -150.0, 220.0, -220.0, 280.0, -280.0):
                tt = max(40.0, min(length - 40.0, t + delta))
                tx = (x0 + tt) if axis == "X" else x0
                ty = y0 if axis == "X" else (y0 + tt)
                sbox = (tx - 20.0, ty - 20.0, -600.0, tx + 20.0, ty + 20.0, BUS_Z_CENTER_MM - BUS_H_MM / 2.0)
                clear = True
                for cb in chw_boxes:
                    gx, gy, gz = aabb_axis_gap(sbox, cb)
                    if max(gx, gy, gz) < 40.0:
                        clear = False
                        break
                if clear:
                    best_t = tt
                    break
            coords.append(best_t)
        coords = sorted(set(round(c, 2) for c in coords))
        for i in range(len(coords) - 1):
            max_span = max(max_span, coords[i + 1] - coords[i])
        if coords:
            max_span = max(max_span, coords[0], length - coords[-1])
        for tt in coords:
            sup_idx += 1
            tx = (x0 + tt) if axis == "X" else x0
            ty = y0 if axis == "X" else (y0 + tt)
            supports.append({
                "name": f"BW-SUP-{sup_idx:03d}",
                "seg_name": seg["name"],
                "x": tx, "y": ty,
                "z0": -600.0, "z1": BUS_Z_CENTER_MM - BUS_H_MM / 2.0,  # [-600, -207]
                "w": 40.0, "d": 40.0,
            })
    return supports, max_span


def build_service_drops_and_taps(inrow_crahs):
    """Explicit tap/drop termination boxes (0.0 mm overlap against all solids,
    with CHW taps placed at z in [-368.0, -328.0] — 27.85 mm > 25.4 mm clear above
    the 168.3 mm insulated CHW pipe top -395.85 mm and 121.0 mm below Busway -207.0 mm —
    so they also stay 100% clash-free under +25.4 mm radial pipe-insulation inflation)."""
    taps = []
    pr = CHW_INS_R_MM
    # 1. CHW Taps (16 total: 4 perimeter CRAHs + 12 in-row CRAHs), z in [-368.0, -328.0]
    #    Clearance above 168.3 mm OD CHW pipe top (-395.85 mm) = 27.85 mm (> 25.4 mm inflation margin)
    z_chw_tap_bot = -368.0
    z_chw_tap_top = -328.0
    # Perimeter CRAHs
    perim_tap_xy = [
        ("CRAH-01", pr, 1650.0),
        ("CRAH-02", 9600.0, 1650.0),
        ("CRAH-03", 17400.0, 1650.0),
        ("CRAH-04", 24800.0, 1650.0),
    ]
    for target, tx, ty in perim_tap_xy:
        taps.append({
            "name": f"TAP-CHW-{target}", "object_type": "CHW Tap", "service": "CHILLED_WATER",
            "target": target, "x": tx, "y": ty,
            "z0": z_chw_tap_bot, "z1": z_chw_tap_top, "w": 60.0, "d": 60.0,
        })
    # In-row CRAHs (placed above nearest Hot Aisle AB y=4468 or CD y=9868 pipe at each CRAH's x center,
    # offset +/-45 mm in Y toward the served row so opposing CRAHs like A01 & B01 never collide!)
    for c in inrow_crahs:
        tx = c["x0"] + c["w"] / 2.0
        if c["row"] == "A":
            ty = 4468.0 - 45.0
        elif c["row"] == "B":
            ty = 4468.0 + 45.0
        elif c["row"] == "C":
            ty = 9868.0 - 45.0
        else:  # D
            ty = 9868.0 + 45.0
        taps.append({
            "name": f"TAP-CHW-{c['name']}", "object_type": "CHW Tap", "service": "CHILLED_WATER",
            "target": c["name"], "x": tx, "y": ty,
            "z0": z_chw_tap_bot, "z1": z_chw_tap_top, "w": 60.0, "d": 60.0,
        })

    # 2. Busway Taps (4 total, one per row A/B/C/D, mounted flush on outer side away from Tray)
    # Row A (y=4110, south face y=4046 -> tap y in [3986, 4046])
    # Row B (y=4110, south face y=4046 at x=12000 -> tap y in [3986, 4046])
    # Row C (y=10290, north face y=10354 -> tap y in [10354, 10414])
    # Row D (y=10290, north face y=10354 -> tap y in [10354, 10414])
    bw2 = BUS_W_MM / 2.0
    bus_taps = [
        ("Row-A", 8000.0, 4110.0 - bw2 - 30.0),
        ("Row-B", 15000.0, 4110.0 - bw2 - 30.0),
        ("Row-C", 8000.0, 10290.0 + bw2 + 30.0),
        ("Row-D", 15000.0, 10290.0 + bw2 + 30.0),
    ]
    for target, tx, ty in bus_taps:
        taps.append({
            "name": f"TAP-BW-{target}", "object_type": "Busway Tap", "service": "POWER",
            "target": target, "x": tx, "y": ty,
            "z0": -160.0, "z1": -100.0, "w": 80.0, "d": 60.0,
        })

    # 3. Cable Tray Drops (4 total, one per row A/B/C/D, mounted flush on outer side away from Busway)
    # Hot Aisle AB tray is at y=4850 (north face y=5191.5, facing away from Busway at y=4110)
    # Hot Aisle CD tray is at y=9550 (south face y=9208.5, facing away from Busway at y=10290)
    tw2 = TRAY_W_MM / 2.0
    tray_drops = [
        ("Row-A", 8000.0, 4850.0 + tw2 + 30.0),
        ("Row-B", 15000.0, 4850.0 + tw2 + 30.0),
        ("Row-C", 8000.0, 9550.0 - tw2 - 30.0),
        ("Row-D", 15000.0, 9550.0 - tw2 - 30.0),
    ]
    for target, tx, ty in tray_drops:
        taps.append({
            "name": f"DROP-CT-{target}", "object_type": "Cable Tray Drop", "service": "TELECOM",
            "target": target, "x": tx, "y": ty,
            "z0": -160.0, "z1": -100.0, "w": 80.0, "d": 60.0,
        })
    return taps


# =============================================================================
# 5. DIAGNOSTICS COMPUTATION (ADDITIONAL REQUIREMENTS #1, #2, #3, #4, #5, #6)
# =============================================================================
def compute_diagnostics(heads, inrow_crahs, tray_segs, bus_segs, chw_segs, max_bus_span):
    tray_boxes = [seg_aabb(s) for s in tray_segs]
    bus_boxes = [seg_aabb(s) for s in bus_segs]
    chw_boxes = [seg_aabb(s) for s in chw_segs]

    def seg_len(s):
        return math.hypot(s["p1"][0] - s["p0"][0], s["p1"][1] - s["p0"][1])

    tray_len_uf = sum(seg_len(s) for s in tray_segs)
    bus_len_uf = sum(seg_len(s) for s in bus_segs)
    chw_len_uf = sum(seg_len(s) for s in chw_segs)

    # Min separation on best axis between every Tray-Busway segment pair
    min_tb_sep = float("inf")
    for tb in tray_boxes:
        for bb in bus_boxes:
            gx, gy, gz = aabb_axis_gap(tb, bb)
            best_axis = max(gx, gy, gz)
            min_tb_sep = min(min_tb_sep, best_axis)

    # Min XY clearance from all MEP segments to all 8 structural columns
    min_col_xy = float("inf")
    for _, _, cx, cy in COLUMNS:
        cb = (cx - COL_SIZE_MM / 2.0, cy - COL_SIZE_MM / 2.0, 0.0,
              cx + COL_SIZE_MM / 2.0, cy + COL_SIZE_MM / 2.0, DATUM_SOFFIT_MM)
        for mb in tray_boxes + bus_boxes + chw_boxes:
            gx, gy, _ = aabb_axis_gap(cb, mb)
            min_col_xy = min(min_col_xy, math.hypot(gx, gy))

    # Worst-case CRAH-to-CHW distances across all 16 CRAHs (4 perimeter + 12 in-row)
    all_crah_boxes = [
        (x0, y0, 0.0, x0 + w, y0 + d, h) for _, _, x0, y0, w, d, h, _ in PERIMETER_CRAHS
    ] + [
        (c["x0"], c["y0"], c["z0"], c["x0"] + c["w"], c["y0"] + c["d"], c["z0"] + c["h"])
        for c in inrow_crahs
    ]

    def pt_to_seg_cl(px, py, pz, s):
        x0, y0, z0 = s["p0"]
        x1, y1, z1 = s["p1"]
        cx = min(max(px, min(x0, x1)), max(x0, x1))
        cy = min(max(py, min(y0, y1)), max(y0, y1))
        cz = z0
        return math.hypot(px - cx, py - cy), math.sqrt((px - cx) ** 2 + (py - cy) ** 2 + (pz - cz) ** 2)

    max_crah_d2_cl = 0.0
    max_crah_d3_cl = 0.0
    max_crah_d2_aabb = 0.0
    max_crah_d3_aabb = 0.0
    max_crah_box_gap = 0.0
    for cb in all_crah_boxes:
        ccx, ccy, ccz = (cb[0] + cb[3]) / 2.0, (cb[1] + cb[4]) / 2.0, (cb[2] + cb[5]) / 2.0
        d2_cl = min(pt_to_seg_cl(ccx, ccy, ccz, s)[0] for s in chw_segs)
        d3_cl = min(pt_to_seg_cl(ccx, ccy, ccz, s)[1] for s in chw_segs)
        d2_ab = min(
            math.hypot(max(0.0, max(b[0] - ccx, ccx - b[3])), max(0.0, max(b[1] - ccy, ccy - b[4])))
            for b in chw_boxes
        )
        d3_ab = min(
            math.sqrt(
                max(0.0, max(b[0] - ccx, ccx - b[3])) ** 2
                + max(0.0, max(b[1] - ccy, ccy - b[4])) ** 2
                + max(0.0, max(b[2] - ccz, ccz - b[5])) ** 2
            )
            for b in chw_boxes
        )
        bg = min(math.sqrt(sum(g * g for g in aabb_axis_gap(cb, b))) for b in chw_boxes)
        max_crah_d2_cl = max(max_crah_d2_cl, d2_cl)
        max_crah_d3_cl = max(max_crah_d3_cl, d3_cl)
        max_crah_d2_aabb = max(max_crah_d2_aabb, d2_ab)
        max_crah_d3_aabb = max(max_crah_d3_aabb, d3_ab)
        max_crah_box_gap = max(max_crah_box_gap, bg)

    # Sprinkler clearances (vertical distance from deflector down to top of each service)
    tray_top = max(b[5] for b in tray_boxes)
    bus_top = max(b[5] for b in bus_boxes)
    chw_top = max(b[5] for b in chw_boxes)

    min_spk_clr = float("inf")
    for h in heads:
        c_tray = h["z_deflector"] - tray_top
        c_bus = h["z_deflector"] - bus_top
        c_chw = h["z_deflector"] - chw_top
        h["clr_tray"] = round(c_tray, 2)
        h["clr_bus"] = round(c_bus, 2)
        h["clr_chw"] = round(c_chw, 2)
        h["clr_min"] = round(min(c_tray, c_bus, c_chw), 2)
        min_spk_clr = min(min_spk_clr, h["clr_min"])

    # PDU top (+1959) to nearest CHW pipe vertical clearance (CHW is below floor at -395.85)
    pdu_chw_vert_clr = 1959.0 - chw_top  # 2354.85 mm below PDU top (and completely out of +1959..+3759 dedicated space)

    return {
        "tray_underfloor_len_mm": round(tray_len_uf, 2),
        "tray_overhead_len_mm": 0.0,
        "busway_underfloor_len_mm": round(bus_len_uf, 2),
        "busway_overhead_len_mm": 0.0,
        "chw_underfloor_len_mm": round(chw_len_uf, 2),
        "chw_overhead_len_mm": 0.0,
        "total_route_len_mm": round(tray_len_uf + bus_len_uf + chw_len_uf, 2),
        "min_tray_busway_sep_mm": round(min_tb_sep, 2),
        "min_sprinkler_clearance_mm": round(min_spk_clr, 2),
        "pdu_to_chw_vertical_clearance_mm": round(pdu_chw_vert_clr, 2),
        "max_busway_unsupported_span_mm": round(max_bus_span, 2),
        "min_column_xy_clearance_mm": round(min_col_xy, 2),
        "max_crah_chw_2d_centerline_mm": round(max_crah_d2_cl, 1),
        "max_crah_chw_3d_centerline_mm": round(max_crah_d3_cl, 1),
        "max_crah_chw_2d_center_to_aabb_mm": round(max_crah_d2_aabb, 1),
        "max_crah_chw_3d_center_to_aabb_mm": round(max_crah_d3_aabb, 1),
        "max_crah_chw_3d_aabb_mm": round(max_crah_box_gap, 1),
    }


# =============================================================================
# 6. IFC4 MODEL BUILDER
# =============================================================================
def build_ifc(out_ifc_path: str):
    racks, inrow_crahs = build_racks_and_inrow_crahs()
    heads = build_sprinkler_heads()
    tray_segs, tray_conns, bus_segs, bus_conns, chw_segs, chw_conns = build_mep_segments()
    supports, max_bus_span = build_busway_supports(bus_segs, chw_segs)
    taps = build_service_drops_and_taps(inrow_crahs)
    diag = compute_diagnostics(heads, inrow_crahs, tray_segs, bus_segs, chw_segs, max_bus_span)

    model = ifcopenshell.api.run("project.create_file", version="IFC4")
    project = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcProject", name="Meridian Data Center - Phase 1")
    project.GlobalId = det_guid("PROJECT")
    project.Description = "Data Hall 1 (hall_seed005_d100) — Project MDC-2026-014"

    # Millimetre project units
    u_len = ifcopenshell.api.run("unit.add_si_unit", model, unit_type="LENGTHUNIT", prefix="MILLI")
    u_area = ifcopenshell.api.run("unit.add_si_unit", model, unit_type="AREAUNIT")
    u_vol = ifcopenshell.api.run("unit.add_si_unit", model, unit_type="VOLUMEUNIT")
    u_ang = ifcopenshell.api.run("unit.add_si_unit", model, unit_type="PLANEANGLEUNIT")
    ifcopenshell.api.run("unit.assign_unit", model, units=[u_len, u_area, u_vol, u_ang])

    ctx = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body = ifcopenshell.api.run(
        "context.add_context", model,
        context_type="Model", context_identifier="Body",
        target_view="MODEL_VIEW", parent=ctx,
    )

    # Spatial structure: IfcProject -> IfcSite -> IfcBuilding -> IfcBuildingStorey -> IfcSpace
    site = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSite", name="Meridian Data Center Site")
    site.GlobalId = det_guid("SITE")
    bldg = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuilding", name="Phase 1 Building")
    bldg.GlobalId = det_guid("BUILDING")
    storey = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuildingStorey", name="Data Hall 1")
    storey.GlobalId = det_guid("STOREY")
    storey.Elevation = 0.0
    space = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSpace", name="Data Hall 1", predefined_type="INTERNAL")
    space.GlobalId = det_guid("SPACE")
    space.LongName = "Data Hall 1 (hall_seed005_d100)"

    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=project, products=[site])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=site, products=[bldg])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=bldg, products=[storey])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=storey, products=[space])

    eye = np.eye(4, dtype=float)
    for sp in (site, bldg, storey, space):
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=sp, matrix=eye)

    # Shared helper: attach hall diagnostic summary Pset to storey & space
    hall_props = {
        "ProjectNumber": "MDC-2026-014",
        "HallId": "hall_seed005_d100",
        "FinishedFloor_mm": DATUM_FF_MM,
        "StructuralSlabTop_mm": DATUM_SLAB_TOP_MM,
        "AccessFloorThickness_mm": ACCESS_FLOOR_THK_MM,
        "CeilingSoffit_mm": DATUM_SOFFIT_MM,
        "MinClearHeight_mm": DATUM_CLEAR_HEIGHT_MM,
        "SprinklerStandoff_mm": SPRINKLER_STANDOFF_MM,
        "TrayUnderfloorLength_mm": diag["tray_underfloor_len_mm"],
        "TrayOverheadLength_mm": diag["tray_overhead_len_mm"],
        "BuswayUnderfloorLength_mm": diag["busway_underfloor_len_mm"],
        "BuswayOverheadLength_mm": diag["busway_overhead_len_mm"],
        "CHWUnderfloorLength_mm": diag["chw_underfloor_len_mm"],
        "CHWOverheadLength_mm": diag["chw_overhead_len_mm"],
        "TotalRouteLength_mm": diag["total_route_len_mm"],
        "MinTrayBuswaySeparation_mm": diag["min_tray_busway_sep_mm"],
        "MinSprinklerClearance_mm": diag["min_sprinkler_clearance_mm"],
        "PDUtoCHWVerticalClearance_mm": diag["pdu_to_chw_vertical_clearance_mm"],
        "MaxBuswayUnsupportedSpan_mm": diag["max_busway_unsupported_span_mm"],
        "MinColumnXYClearance_mm": diag["min_column_xy_clearance_mm"],
        "MaxCRAHtoCHW2DCenterline_mm": diag["max_crah_chw_2d_centerline_mm"],
        "MaxCRAHtoCHW3DCenterline_mm": diag["max_crah_chw_3d_centerline_mm"],
        "MaxCRAHtoCHW3DAABB_mm": diag["max_crah_chw_3d_aabb_mm"],
        "ServiceElevationBand": "UNDER_FLOOR_PLENUM (-600 to -55 mm)",
    }
    for sp in (storey, space):
        ps = ifcopenshell.api.run("pset.add_pset", model, product=sp, name="Pset_DCM_DataHall")
        ifcopenshell.api.run("pset.edit_pset", model, pset=ps, properties=hall_props)

    # --- Geometry builder helpers (2D profile points ONLY, mm dims, metre placement translations) ---
    pt2_origin = model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0))
    pos2_origin = model.create_entity("IfcAxis2Placement2D", Location=pt2_origin)
    pt3_origin = model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0))
    pos3_origin = model.create_entity("IfcAxis2Placement3D", Location=pt3_origin)
    dir_z = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))

    def make_box_rep(w_mm: float, d_mm: float, h_mm: float):
        prof = model.create_entity(
            "IfcRectangleProfileDef", ProfileType="AREA",
            Position=pos2_origin, XDim=float(w_mm), YDim=float(d_mm),
        )
        solid = model.create_entity(
            "IfcExtrudedAreaSolid", SweptArea=prof,
            Position=pos3_origin, ExtrudedDirection=dir_z, Depth=float(h_mm),
        )
        return model.create_entity(
            "IfcShapeRepresentation", ContextOfItems=body,
            RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[solid],
        )

    def make_poly_rep(pts_2d_mm, h_mm: float):
        cpts = [model.create_entity("IfcCartesianPoint", Coordinates=(float(x), float(y))) for x, y in pts_2d_mm]
        cpts.append(cpts[0])
        poly = model.create_entity("IfcPolyline", Points=cpts)
        prof = model.create_entity("IfcArbitraryClosedProfileDef", ProfileType="AREA", OuterCurve=poly)
        solid = model.create_entity(
            "IfcExtrudedAreaSolid", SweptArea=prof,
            Position=pos3_origin, ExtrudedDirection=dir_z, Depth=float(h_mm),
        )
        return model.create_entity(
            "IfcShapeRepresentation", ContextOfItems=body,
            RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[solid],
        )

    def make_cyl_rep(r_mm: float, length_mm: float):
        prof = model.create_entity(
            "IfcCircleProfileDef", ProfileType="AREA",
            Position=pos2_origin, Radius=float(r_mm),
        )
        solid = model.create_entity(
            "IfcExtrudedAreaSolid", SweptArea=prof,
            Position=pos3_origin, ExtrudedDirection=dir_z, Depth=float(length_mm),
        )
        return model.create_entity(
            "IfcShapeRepresentation", ContextOfItems=body,
            RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[solid],
        )

    def mat_center_rot_z(cx_mm: float, cy_mm: float, z0_mm: float, facing: str = "SOUTH") -> np.ndarray:
        """4x4 placement matrix with translations in METRES; local -Y = front face (A-602 Detail 5).
        SOUTH = 0 deg, NORTH = 180 deg about footprint centre."""
        if facing == "NORTH":
            r = np.array([[-1.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, 1.0]])
        elif facing == "EAST":
            r = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
        elif facing == "WEST":
            r = np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
        else:  # SOUTH
            r = np.eye(3, dtype=float)
        m = np.eye(4, dtype=float)
        m[:3, :3] = r
        m[0, 3] = cx_mm / 1000.0
        m[1, 3] = cy_mm / 1000.0
        m[2, 3] = z0_mm / 1000.0
        return m

    def mat_pipe_axis(axis: str, p0_mm):
        """4x4 placement matrix mapping local +Z extrusion along world +X or +Y, translation in METRES."""
        m = np.eye(4, dtype=float)
        if axis == "X":
            # local X -> +Y, local Y -> +Z, local Z -> +X  (det = +1)
            m[:3, :3] = np.array([[0.0, 0.0, 1.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
        elif axis == "Y":
            # local X -> +Z, local Y -> +X, local Z -> +Y  (det = +1)
            m[:3, :3] = np.array([[0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0]])
        m[0, 3] = p0_mm[0] / 1000.0
        m[1, 3] = p0_mm[1] / 1000.0
        m[2, 3] = p0_mm[2] / 1000.0
        return m

    all_storey_products = []

    def add_element(ifc_class, name, predefined_type, rep, matrix, object_type=None, desc=None, pset_name=None, pset_props=None):
        el = ifcopenshell.api.run(
            "root.create_entity", model,
            ifc_class=ifc_class, name=name, predefined_type=predefined_type,
        )
        el.GlobalId = det_guid(f"{ifc_class}::{name}")
        el.Tag = name
        if object_type is not None:
            el.ObjectType = object_type
        if desc is not None:
            el.Description = desc
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[el])
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=el, matrix=matrix)
        ifcopenshell.api.run("geometry.assign_representation", model, product=el, representation=rep)
        if pset_name and pset_props:
            ps = ifcopenshell.api.run("pset.add_pset", model, product=el, name=pset_name)
            ifcopenshell.api.run("pset.edit_pset", model, pset=ps, properties=pset_props)
        all_storey_products.append(el)
        return el

    # --- A. ACCESS FLOOR (IfcSlab / FLOOR, 35 mm panel z in [-35, 0], L-shape) ---
    m_floor = np.eye(4, dtype=float)
    m_floor[2, 3] = -ACCESS_FLOOR_THK_MM / 1000.0
    add_element(
        "IfcSlab", "Access Floor", "FLOOR",
        make_poly_rep(ROOM_POLYGON_MM, ACCESS_FLOOR_THK_MM), m_floor,
        desc="35 mm access floor panel, top at FF +/- 0, 600 mm tile grid",
        pset_name="Pset_DCM_AccessFloor",
        pset_props={
            "PanelThickness_mm": ACCESS_FLOOR_THK_MM,
            "PlenumDepth_mm": abs(DATUM_SLAB_TOP_MM),
            "TilePitch_mm": 600.0,
            "UnderPanelClearance_mm": UNDER_PANEL_CLEAR_MM,
        },
    )

    # --- B. STRUCTURAL COLUMNS (8 x IfcColumn / COLUMN, 600 x 600 x 3050, z in [0, 3050]) ---
    for nm, grid, cx, cy in COLUMNS:
        add_element(
            "IfcColumn", nm, "COLUMN",
            make_box_rep(COL_SIZE_MM, COL_SIZE_MM, DATUM_SOFFIT_MM),
            mat_center_rot_z(cx, cy, 0.0, "SOUTH"),
            desc=f"Structural column at grid {grid}, 600x600 full clear height 3050 mm",
            pset_name="Pset_DCM_Column",
            pset_props={
                "GridLine": grid, "Width_mm": COL_SIZE_MM,
                "Depth_mm": COL_SIZE_MM, "Height_mm": DATUM_SOFFIT_MM,
            },
        )

    # --- C. SERVER & DISTRIBUTOR RACKS (94 x IfcFurniture / USERDEFINED / "Rack") ---
    for r in racks:
        cx = r["x0"] + r["w"] / 2.0
        cy = r["y0"] + r["d"] / 2.0
        add_element(
            "IfcFurniture", r["name"], "USERDEFINED",
            make_box_rep(r["w"], r["d"], r["h"]),
            mat_center_rot_z(cx, cy, r["z0"], r["front"]),
            object_type="Rack",
            desc=f"Cabinet {r['cab_type']} ({int(r['w'])}x{int(r['d'])}x{int(r['h'])}), 42U, Row {r['row']}",
            pset_name="Pset_DCM_Rack",
            pset_props={
                "Row": r["row"], "CabinetType": r["cab_type"], "Tile": r["tile"],
                "Width_mm": r["w"], "Depth_mm": r["d"], "Height_mm": r["h"],
                "RU": r["ru"], "FrontFaces": r["front"],
                "Power_kW": r["kw"], "Load_kg": r["load_kg"],
            },
        )

    # --- D. CRAH UNITS (4 perimeter + 12 in-row = 16 x IfcUnitaryEquipment / USERDEFINED / "CRAH") ---
    for nm, tile, x0, y0, w, d, h, face in PERIMETER_CRAHS:
        add_element(
            "IfcUnitaryEquipment", nm, "USERDEFINED",
            make_box_rep(w, d, h),
            mat_center_rot_z(x0 + w / 2.0, y0 + d / 2.0, 0.0, face),
            object_type="CRAH",
            desc=f"Perimeter CRAH {nm}, 100 kW, 20000 m3/h, DN100 CHW",
            pset_name="Pset_DCM_CRAH",
            pset_props={
                "Placement": "PERIMETER", "Row": "PERIMETER", "Tile": tile,
                "Width_mm": w, "Depth_mm": d, "Height_mm": h,
                "Capacity_kW": 100.0, "Airflow_m3h": 20000.0,
                "FrontFaces": face, "Service": "CHILLED WATER, DN100",
            },
        )
    for c in inrow_crahs:
        add_element(
            "IfcUnitaryEquipment", c["name"], "USERDEFINED",
            make_box_rep(c["w"], c["d"], c["h"]),
            mat_center_rot_z(c["x0"] + c["w"] / 2.0, c["y0"] + c["d"] / 2.0, c["z0"], c["front"]),
            object_type="CRAH",
            desc=f"In-Row CRAH {c['name']}, Row {c['row']}, 50 kW, 9000 m3/h, DN50 CHW",
            pset_name="Pset_DCM_CRAH",
            pset_props={
                "Placement": "IN_ROW", "Row": c["row"], "Tile": c["tile"],
                "Width_mm": c["w"], "Depth_mm": c["d"], "Height_mm": c["h"],
                "Capacity_kW": c["capacity_kw"], "Airflow_m3h": c["airflow_m3h"],
                "FrontFaces": c["front"], "Service": c["service"],
            },
        )

    # --- E. PDUs (4 x IfcElectricDistributionBoard / USERDEFINED / "PDU") ---
    for nm, srow, tile, x0, y0, w, d, h, face in PDUS:
        add_element(
            "IfcElectricDistributionBoard", nm, "USERDEFINED",
            make_box_rep(w, d, h),
            mat_center_rot_z(x0 + w / 2.0, y0 + d / 2.0, 0.0, face),
            object_type="PDU",
            desc=f"PDU {nm} serving Row {srow}, 225 kVA, front flush with Row {srow}",
            pset_name="Pset_DCM_PDU",
            pset_props={
                "ServesRow": srow, "Tile": tile,
                "Width_mm": w, "Depth_mm": d, "Height_mm": h,
                "Rating_kVA": 225.0, "FrontFaces": face,
                "WorkingSpaceFront_mm": 900.0,
                "DedicatedSpaceAbove_mm": 1800.0,
                "VerticalClearanceToCHW_mm": diag["pdu_to_chw_vertical_clearance_mm"],
            },
        )

    # --- F. COLD-AISLE CONTAINMENT CAC-BC (4 Roof Panels + 4 End Doors) ---
    for nm, x0, x1, y0, y1, z0, z1 in CAC_ROOF_PANELS:
        add_element(
            "IfcPlate", nm, "USERDEFINED",
            make_box_rep(x1 - x0, y1 - y0, z1 - z0),
            mat_center_rot_z((x0 + x1) / 2.0, (y0 + y1) / 2.0, z0, "SOUTH"),
            object_type="ContainmentRoof",
            desc="CAC-BC Cold-Aisle Containment Roof Panel (1530 W x 55.5 THK)",
            pset_name="Pset_DCM_Containment",
            pset_props={
                "Tag": "CAC-BC", "Contains": "ROWS B / C", "Component": "ROOF_PANEL",
                "RoofWidth_mm": 1530.0, "RoofThickness_mm": 55.5, "RoofUnderside_mm": 2000.0,
            },
        )
    for nm, x0, x1, y0, y1, z0, z1 in CAC_END_DOORS:
        add_element(
            "IfcDoor", nm, "DOOR",
            make_box_rep(x1 - x0, y1 - y0, z1 - z0),
            mat_center_rot_z((x0 + x1) / 2.0, (y0 + y1) / 2.0, z0, "SOUTH"),
            desc="CAC-BC Cold-Aisle Containment End Door (60 THK x 1330 W x 2055.5 H)",
            pset_name="Pset_DCM_Containment",
            pset_props={
                "Tag": "CAC-BC", "Contains": "ROWS B / C", "Component": "END_DOOR",
                "DoorThickness_mm": 60.0, "DoorHeight_mm": 2055.5,
            },
        )

    # --- G. SPRINKLER HEADS (94 ceiling + 10 in-aisle = 104 x IfcFireSuppressionTerminal / SPRINKLER) ---
    sys_fp = ifcopenshell.api.run("system.add_system", model, ifc_class="IfcDistributionSystem")
    sys_fp.GlobalId = det_guid("SYS::FIREPROTECTION")
    sys_fp.Name = "Wet-Pipe Sprinkler System"
    sys_fp.PredefinedType = "FIREPROTECTION"

    spk_elements = []
    for h in heads:
        el = add_element(
            "IfcFireSuppressionTerminal", h["name"], "SPRINKLER",
            make_cyl_rep(h["radius"], h["z_top"] - h["z_deflector"]),
            mat_center_rot_z(h["x"], h["y"], h["z_deflector"], "SOUTH"),
            desc=f"{h['kind']} pendent sprinkler head, deflector +{h['z_deflector']:.1f} mm",
            pset_name="Pset_DCM_Sprinkler",
            pset_props={
                "HeadLocation": h["kind"],
                "DeflectorElevation_mm": h["z_deflector"],
                "Standoff_mm": SPRINKLER_STANDOFF_MM,
                "VerticalClearanceToTray_mm": h["clr_tray"],
                "VerticalClearanceToBusway_mm": h["clr_bus"],
                "VerticalClearanceToCHW_mm": h["clr_chw"],
                "MinVerticalClearanceToServices_mm": h["clr_min"],
            },
        )
        spk_elements.append(el)
    ifcopenshell.api.run("system.assign_system", model, products=spk_elements, system=sys_fp)

    # --- H. MEP SERVICE 1: TELECOM CABLE TRAY CT-1 (IfcCableCarrierSegment / CABLELADDERSEGMENT) ---
    sys_tray = ifcopenshell.api.run("system.add_system", model, ifc_class="IfcDistributionSystem")
    sys_tray.GlobalId = det_guid("SYS::TRAY")
    sys_tray.Name = "Telecom Cable Tray CT-1"
    sys_tray.PredefinedType = "DATA"

    tray_map = {}
    for seg in tray_segs:
        x0, y0, zc = seg["p0"]
        x1, y1, _ = seg["p1"]
        dx = abs(x1 - x0) if seg["axis"] == "X" else seg["w"]
        dy = seg["w"] if seg["axis"] == "X" else abs(y1 - y0)
        length = abs(x1 - x0) if seg["axis"] == "X" else abs(y1 - y0)
        el = add_element(
            "IfcCableCarrierSegment", seg["name"], "CABLELADDERSEGMENT",
            make_box_rep(dx, dy, seg["h"]),
            mat_center_rot_z((x0 + x1) / 2.0, (y0 + y1) / 2.0, zc - seg["h"] / 2.0, "SOUTH"),
            desc=f"Telecom Cable Tray CT-1 (683x127), under-floor plenum z=[{zc-seg['h']/2:.1f},{zc+seg['h']/2:.1f}]",
            pset_name="Pset_DCM_CableTray",
            pset_props={
                "Service": "TELECOM", "Tag": "CT-1",
                "Width_mm": seg["w"], "Height_mm": seg["h"], "Length_mm": round(length, 2),
                "Zone": "UNDER_FLOOR_PLENUM",
                "CenterElevation_mm": zc,
                "TopElevation_mm": zc + seg["h"] / 2.0,
                "BottomElevation_mm": zc - seg["h"] / 2.0,
                "MinSeparationToBusway_mm": diag["min_tray_busway_sep_mm"],
            },
        )
        tray_map[seg["name"]] = el
    ifcopenshell.api.run("system.assign_system", model, products=list(tray_map.values()), system=sys_tray)

    # --- I. MEP SERVICE 2: POWER BUSWAY BW-1 (IfcCableSegment / BUSBARSEGMENT) ---
    sys_bus = ifcopenshell.api.run("system.add_system", model, ifc_class="IfcDistributionSystem")
    sys_bus.GlobalId = det_guid("SYS::BUSWAY")
    sys_bus.Name = "Power Busway BW-1"
    sys_bus.PredefinedType = "ELECTRICAL"

    bus_map = {}
    for seg in bus_segs:
        x0, y0, zc = seg["p0"]
        x1, y1, _ = seg["p1"]
        dx = abs(x1 - x0) if seg["axis"] == "X" else seg["w"]
        dy = seg["w"] if seg["axis"] == "X" else abs(y1 - y0)
        length = abs(x1 - x0) if seg["axis"] == "X" else abs(y1 - y0)
        el = add_element(
            "IfcCableSegment", seg["name"], "BUSBARSEGMENT",
            make_box_rep(dx, dy, seg["h"]),
            mat_center_rot_z((x0 + x1) / 2.0, (y0 + y1) / 2.0, zc - seg["h"] / 2.0, "SOUTH"),
            desc=f"Power Busway BW-1 (128x147), under-floor plenum z=[{zc-seg['h']/2:.1f},{zc+seg['h']/2:.1f}]",
            pset_name="Pset_DCM_Busway",
            pset_props={
                "Service": "POWER", "Tag": "BW-1",
                "Width_mm": seg["w"], "Height_mm": seg["h"], "Length_mm": round(length, 2),
                "Zone": "UNDER_FLOOR_PLENUM",
                "CenterElevation_mm": zc,
                "TopElevation_mm": zc + seg["h"] / 2.0,
                "BottomElevation_mm": zc - seg["h"] / 2.0,
                "MaxSupportSpacing_mm": 1500.0,
                "ActualMaxUnsupportedSpan_mm": diag["max_busway_unsupported_span_mm"],
                "MinSeparationToTray_mm": diag["min_tray_busway_sep_mm"],
            },
        )
        bus_map[seg["name"]] = el
    ifcopenshell.api.run("system.assign_system", model, products=list(bus_map.values()), system=sys_bus)

    # --- J. MEP SERVICE 3: CHILLED WATER PIPE CHW-1 (IfcPipeSegment / RIGIDSEGMENT) ---
    sys_chw = ifcopenshell.api.run("system.add_system", model, ifc_class="IfcDistributionSystem")
    sys_chw.GlobalId = det_guid("SYS::CHW")
    sys_chw.Name = "Chilled Water CHW-1"
    sys_chw.PredefinedType = "CHILLEDWATER"

    chw_map = {}
    for seg in chw_segs:
        x0, y0, zc = seg["p0"]
        x1, y1, _ = seg["p1"]
        length = abs(x1 - x0) if seg["axis"] == "X" else abs(y1 - y0)
        p_start = (min(x0, x1), min(y0, y1), zc)
        el = add_element(
            "IfcPipeSegment", seg["name"], "RIGIDSEGMENT",
            make_cyl_rep(seg["r"], length),
            mat_pipe_axis(seg["axis"], p_start),
            desc=f"Chilled Water Pipe CHW-1 DN100 (114.3 bare / 168.3 insulated OD), z={zc:.1f}",
            pset_name="Pset_DCM_Pipe",
            pset_props={
                "Service": "CHILLED_WATER", "Tag": "CHW-1",
                "NominalDiameter_mm": 100.0, "BareOD_mm": CHW_BARE_OD_MM,
                "InsulationThickness_mm": (CHW_INS_OD_MM - CHW_BARE_OD_MM) / 2.0,
                "InsulatedOD_mm": CHW_INS_OD_MM,
                "Length_mm": round(length, 2),
                "Zone": "UNDER_FLOOR_PLENUM",
                "CenterElevation_mm": zc,
                "TopElevation_mm": round(zc + seg["r"], 2),
                "BottomElevation_mm": round(zc - seg["r"], 2),
            },
        )
        chw_map[seg["name"]] = el
    ifcopenshell.api.run("system.assign_system", model, products=list(chw_map.values()), system=sys_chw)

    # --- Explicit topological connectivity relations (IfcRelConnectsElements) ---
    for idx_c, (a_nm, b_nm) in enumerate(tray_conns, start=1):
        model.create_entity(
            "IfcRelConnectsElements", GlobalId=det_guid(f"CONN::TRAY::{idx_c}"),
            Name=f"CONN-CT-{idx_c:02d}",
            RelatingElement=tray_map[a_nm], RelatedElement=tray_map[b_nm],
        )
    for idx_c, (a_nm, b_nm) in enumerate(bus_conns, start=1):
        model.create_entity(
            "IfcRelConnectsElements", GlobalId=det_guid(f"CONN::BUS::{idx_c}"),
            Name=f"CONN-BW-{idx_c:02d}",
            RelatingElement=bus_map[a_nm], RelatedElement=bus_map[b_nm],
        )
    for idx_c, (a_nm, b_nm) in enumerate(chw_conns, start=1):
        model.create_entity(
            "IfcRelConnectsElements", GlobalId=det_guid(f"CONN::CHW::{idx_c}"),
            Name=f"CONN-CHW-{idx_c:02d}",
            RelatingElement=chw_map[a_nm], RelatedElement=chw_map[b_nm],
        )

    # --- K. BUSWAY SUPPORTS (IfcBuildingElementProxy / USERDEFINED / "Busway Support") ---
    for sup in supports:
        add_element(
            "IfcBuildingElementProxy", sup["name"], "USERDEFINED",
            make_box_rep(sup["w"], sup["d"], sup["z1"] - sup["z0"]),
            mat_center_rot_z(sup["x"], sup["y"], sup["z0"], "SOUTH"),
            object_type="Busway Support",
            desc=f"Floor-mounted busway support stand for {sup['seg_name']} (<=1500 mm spacing)",
            pset_name="Pset_DCM_Support",
            pset_props={
                "Service": "POWER", "SupportedSegment": sup["seg_name"],
                "MaxAllowedSpacing_mm": 1500.0,
                "ActualMaxUnsupportedSpan_mm": diag["max_busway_unsupported_span_mm"],
            },
        )

    # --- L. SERVICE DROPS / TAPS (IfcBuildingElementProxy / USERDEFINED / Tap or Drop) ---
    for tap in taps:
        add_element(
            "IfcBuildingElementProxy", tap["name"], "USERDEFINED",
            make_box_rep(tap["w"], tap["d"], tap["z1"] - tap["z0"]),
            mat_center_rot_z(tap["x"], tap["y"], tap["z0"], "SOUTH"),
            object_type=tap["object_type"],
            desc=f"{tap['object_type']} serving {tap['target']}",
            pset_name="Pset_DCM_Termination",
            pset_props={"Service": tap["service"], "TargetEquipment": tap["target"]},
        )

    # Canonicalize GUIDs on all IfcRoot entities and sort sets for 100% deterministic output
    for idx_r, root_ent in enumerate(model.by_type("IfcRoot")):
        root_ent.GlobalId = det_guid(f"ROOT::{root_ent.is_a()}::{idx_r}::{root_ent.Name or ''}")
    for ua in model.by_type("IfcUnitAssignment"):
        ua.Units = tuple(sorted(ua.Units, key=lambda u: u.id()))
    for rel in model.by_type("IfcRelContainedInSpatialStructure"):
        rel.RelatedElements = tuple(sorted(rel.RelatedElements, key=lambda e: e.id()))
    for rel in model.by_type("IfcRelAssignsToGroup"):
        rel.RelatedObjects = tuple(sorted(rel.RelatedObjects, key=lambda e: e.id()))

    # Fix IFC FILE_NAME header timestamp and canonical filename for 100% SHA-256 byte-for-byte determinism
    model.header.file_name.name = "model.ifc"
    model.header.file_name.time_stamp = "2026-07-27T00:00:00+00:00"

    # Write IFC file
    out_dir = os.path.dirname(os.path.abspath(out_ifc_path))
    os.makedirs(out_dir, exist_ok=True)
    model.write(out_ifc_path)

    # Write reconciliation.json next to IFC (Additional Requirement #6)
    recon_path = os.path.join(out_dir, "reconciliation.json")
    reconciliation = {
        "project": "Meridian Data Center - Phase 1 - Data Hall 1 (MDC-2026-014)",
        "hall_id": "hall_seed005_d100",
        "diagnostics_summary": diag,
        "notes": [
            {"sheet": "A-101", "note": "Room L-shape 27000 x 24000 mm with 8400 x 8400 mm NE notch (x>18600, y>15600)", "applied": "Exact L-shaped Access Floor slab and sprinkler coverage boundary"},
            {"sheet": "A-101", "note": "600 mm floor-tile grid vs 7200 mm structural grid offset 150 mm (columns at 7050, 14250, 21450)", "applied": "8 structural columns 600x600 placed at exact offset grid intersections; 2-600 bays omitted in Rows B & C per A-601"},
            {"sheet": "A-101", "note": "Circulation cross-aisle 1200 mm clear (x in [11400, 12600]), common east edge at 12600 re-registering all 4 rows", "applied": "East half of Rows A-D re-registered at x=12600; CAC-BC doors flush outside [11400, 12600]"},
            {"sheet": "A-101", "note": "PDUs set with front face flush with front face of served row (Note 8)", "applied": "PDU-01..04 positioned flush with Row A (y=2400), B (y=6470), C (y=7800), D (y=11870)"},
            {"sheet": "A-301", "note": "Finished floor +/-0, structural slab top -600, access floor 35 mm panel (-35..0), soffit +3050", "applied": "All vertical datums enforced exactly; access floor modeled as 35 mm slab only (Note 6)"},
            {"sheet": "A-301", "note": "Minimum clear height 2600 mm (ANSI/TIA-942)", "applied": "Enforced; zero MEP segments in [0, 2600] clear-height zone"},
            {"sheet": "A-301", "note": "Under-floor tray top >= 20 mm below underside of 35 mm floor panel (ANSI/TIA-942-B 8.6.2 -> z_top <= -55)", "applied": "Enforced for ALL under-floor services: Tray & Busway z_top = -60.0 mm (25 mm clear), CHW z_top = -395.85 mm"},
            {"sheet": "A-301", "note": "Structural columns run full height from FF +/-0 to soffit +3050", "applied": f"All 8 columns extruded z=[0, 3050]; under-floor MEP also routed >= {diag['min_column_xy_clearance_mm']:.1f} mm clear of column XY footprints"},
            {"sheet": "A-301", "note": "In-aisle sprinkler deflector +1890 (110 below 2000 containment roof underside)", "applied": "10 in-aisle heads modeled with deflector at +1890.0 mm under CAC-BC"},
            {"sheet": "A-601", "note": "94 cabinets (44 C1, 44 C2, 2 N1, 4 N2), 12 in-row CRAHs, 4 perimeter CRAHs, 4 PDUs", "applied": "All 114 equipment items placed per exact bay sequences, tile addresses, dimensions, and facings"},
            {"sheet": "A-602", "note": "Ceiling soffit +3050, deflector +3024.6, 460 mm standoff -> +2564.6 < +2600 clear height -> NO OVERHEAD PATHWAY ZONE", "applied": "All 3 services routed 100% in the 545 mm under-floor pathway zone (-600 to -55), avoiding all sprinkler & headroom conflicts"},
            {"sheet": "A-602", "note": "CT-1 Telecom Ladder Tray 683x127, BW-1 Busway 128x147, CHW-1 Steel Pipe DN100 OD 114.3", "applied": "Exact cross-sections modeled (CHW modeled at coordinated 168.3 mm insulated OD per M-101 Note 4)"},
            {"sheet": "A-602", "note": "CAC-BC 4 roof panels 1530 W x 55.5 THK at underside 2000; 4 end doors 60 x 2055.5", "applied": "All 4 roof panels and 4 end doors modeled with 0.0 mm overlap against columns and cabinets"},
            {"sheet": "M-101", "note": "CHW entry at west wall (0, 12470); DN100 bare OD 114.3, 25 mm min insulation -> 168.3 mm ASTM C585 jacket OD coordinated for clash", "applied": f"CHW enters at (0, 12470, -480), modeled at 168.3 mm OD (also >=27.85 mm clear of all non-pipe solids including all 16 CHW taps for +25.4 mm radial inflation margin), serves all 4 rows + all 12 in-row CRAHs + all 4 perimeter CRAHs within <= {diag['max_crah_chw_2d_centerline_mm']:.1f} mm 2D / <= {diag['max_crah_chw_3d_centerline_mm']:.1f} mm 3D centerline (<= {diag['max_crah_chw_2d_center_to_aabb_mm']:.1f} mm 2D / <= {diag['max_crah_chw_3d_center_to_aabb_mm']:.1f} mm 3D center-to-AABB, <= {diag['max_crah_chw_3d_aabb_mm']:.1f} mm 3D AABB)"},
            {"sheet": "M-101", "note": "No piping in 1800 mm dedicated electrical space above PDUs (NFPA 70 110.26(E))", "applied": "CHW routed at z=-480 mm (2355 mm below PDU top +1959) and outside all PDU XY footprints"},
            {"sheet": "E-101", "note": "Busway & telecom entry at west wall (0, 12470); 300 mm separation on >=1 axis between tray & busway (ANSI/TIA-942 7.3.1)", "applied": "Planar non-crossing under-floor layout (west-trunk tray comb + east-connecting busway snake) achieves >= 329.5 mm horizontal separation everywhere"},
            {"sheet": "E-101", "note": "Busway support at 1500 mm max per NFPA 70 Article 368", "applied": f"Floor-mounted pedestal supports placed along all busway segments; max unsupported span = {diag['max_busway_unsupported_span_mm']:.1f} mm <= 1500 mm"},
            {"sheet": "E-101", "note": "900 mm working space clear at every PDU front (NEC 110.26(A))", "applied": "Maintained completely unobstructed above finished floor"},
            {"sheet": "F-101", "note": "94 ceiling heads + 10 in-aisle heads; 460 mm clear below every deflector; NFPA 13 obstruction rule; no sprinklers below access floor (Note 7)", "applied": "All 104 heads placed per F-101; all MEP routed below finished floor (min vertical clearance to any deflector = 1950.0 mm >> 460 mm)"},
        ],
    }
    with open(recon_path, "w", encoding="utf-8") as fp:
        json.dump(reconciliation, fp, indent=2)

    return out_ifc_path, recon_path, diag


if __name__ == "__main__":
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join("output", "model.ifc")
    ifc_p, rec_p, d = build_ifc(out_path)
    print(f"Wrote {ifc_p} and {rec_p}")
    print(json.dumps(d, indent=2))
