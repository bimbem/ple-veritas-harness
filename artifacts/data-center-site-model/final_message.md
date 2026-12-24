### Deliverable

- **`submission/model.ifc`** (10,828 bytes, 175 lines, 166 STEP entities, schema `IFC4`, SI units `METRE`, 43 unique IFC GUIDs).
  - Contains 1 `IfcProject` (`dcbim_p6_002`), 1 `IfcSite` (`SITE_p6_002`), and all 7 program `IfcBuilding` entities (`DH_P1`, `DH_P2`, `SUB`, `GEN`, `CTP`, `BRM`, `RET`), each with an extruded-solid `Body` / `SweptSolid` representation (`IfcExtrudedAreaSolid` over a closed CCW `IfcArbitraryClosedProfileDef` / `IfcIndexedPolyCurve`), `IfcBuildingStorey` entities aggregated under each building, complete `DCD_Layout` property sets (`LayoutId`, `LayoutType`, `Phase`, `HeightM`, `GrossFloorAreaM2`), and the `DCD_Networks` JSON payload on `IfcSite`.

---

### Governing Design Basis & Program Schedule

- **Parcel**: $320\text{ m} \times 280\text{ m}$ ($89{,}600\text{ m}^2$), south street frontage at $y = 0$, utility power entry at $(320, 195)$, residential receptors at `R1` $(-25, 140)$ and `R2` $(160, -30)$, wetland exclusions `WET1` and `WET2` with $8\text{ m}$ buffers and central upland corridor ($x \approx 168\text{–}192\text{ m}$).
- **Non-binding clauses excluded**: Retail loading berths (2.1), heritage tree TPZ (2.4), mapped watercourse riparian setback (4.3), FEMA Zone A floodplain (4.5), public sanitary sewer within 60 m (6.1), model home complexes (7.2), Class H-2/H-3 hazard schedules.

| Building ID | Phase | Type | Footprint $[x_0,x_1]\times[y_0,y_1]$ (m) | Area ($\text{m}^2$) | Aspect | Storeys | Height / z-range (m) | GFA ($\text{m}^2$) |
|---|---:|---|---|---:|---:|---:|---|---:|
| `DH_P1` | 1 | `data_hall` | $[180.0, 250.0] \times [176.0, 241.0]$ | 4,550.0 | 1.077 | 2 (`0.0`, `5.0`) | `10.0` ($[0.0, 10.0]$) | 9,100.0 |
| `DH_P2` | 2 | `data_hall` | $[95.0, 166.0] \times [195.0, 259.0]$ | 4,544.0 | 1.109 | 2 (`0.0`, `5.0`) | `10.0` ($[0.0, 10.0]$) | 9,088.0 |
| `SUB` | 1 | `substation` | $[270.5, 301.5] \times [173.0, 207.0]$ | 1,054.0 | 1.097 | 1 (`0.0`) | `5.0` ($[0.0, 5.0]$) | 1,054.0 |
| `GEN` | 1 | `generator_yard` | $[279.5, 301.5] \times [237.5, 261.5]$ | 528.0 | 1.091 | 1 (`0.0`) | `3.4` ($[0.0, 3.4]$) | 528.0 |
| `CTP` | 1 | `cooling_plant` | $[202.0, 250.0] \times [244.0, 261.5]$ | 840.0 | 2.743 | 1 (`0.0`) | `3.8` ($[0.0, 3.8]$) | 840.0 |
| `BRM` | 1 | `berm` | $[263.0, 301.5] \times [223.0, 234.0]$ | 423.5 | 3.500 | 1 (`0.0`) | `5.2` ($[0.0, 5.2]$) | 423.5 |
| `RET` | 1 | `stormwater_retention` | $[70.0, 130.0] \times [22.0, 62.0]$ | 2,400.0 | 1.500 | 1 (`0.0`) | `0.0` ($[-0.3, 0.0]$) | 2,400.0 |

---

### Networks, Connectivity Graph & Weighted Objective

- **Road network** (`width_m = 6.0`, single south frontage entrance at $(173.0, 0.0)$, exact $0.0\text{ m}$ endpoint T-junction at $(173.0, 171.5)$):
  - `ROAD_P1_TRUNK` (Phase 1): $(173.0, 0.0) \to (173.0, 171.5)$ ($171.5\text{ m}$)
  - `ROAD_P1_EAST` (Phase 1): $(173.0, 171.5) \to (258.0, 171.5) \to (258.0, 243.5) \to (265.0, 243.5)$ ($164.0\text{ m}$)
  - `ROAD_P2` (Phase 2): $(173.0, 171.5) \to (173.0, 200.0)$ ($28.5\text{ m}$)
- **Medium-voltage network** (`width_m = 0.0`, common $0.0\text{ m}$ endpoint junction at $(269.5, 172.0)$, $1.41\text{ m}$ outside `SUB` SW corner so zero building-footprint intersections occur across phases):
  - `MV_UTIL` (Phase 1, `utility_feed` `POI`–`SUB`): $63.14\text{ m}$ ($\ge 34.37\text{ m}$ centroid straight-line)
  - `MV_P1` (Phase 1, `power_feed` `SUB`–`DH_P1`): $77.50\text{ m}$ ($\ge 73.37\text{ m}$ centroid straight-line)
  - `MV_P2` (Phase 2, `power_feed` `SUB`–`DH_P2`): $166.30\text{ m}$ ($\ge 159.84\text{ m}$ centroid straight-line)
- **Design-to-cost (weighted objective $1.0\times\text{MV} + 0.3\times\text{Road}$)**:
  - **Phase 1**: $140.64 + 0.3 \times 335.50 = \mathbf{241.29} \le 314.0$ (margin $72.71\text{ m}$)
  - **Full Build-out**: $306.94 + 0.3 \times 364.00 = \mathbf{416.14} \le 473.0$ (margin $56.86\text{ m}$; below reference cost $454.7$)

---

### Verification Summary (Re-Parsed Directly from `submission/model.ifc`)

All checks were executed by independently parsing `submission/model.ifc` from disk, extracting solids/storeys/psets/`DCD_Networks` JSON, and validating both **Phase 1 standalone** and **Full build-out**:

- **IFC4 Parse, Extraction & Semantic Gate**: PASS (166 valid STEP entities, `FILE_SCHEMA(('IFC4'))`, SI `METRE` units, exact `HeightM` and `GrossFloorAreaM2` agreement with extruded solids and `IfcBuildingStorey` counts, zero `BoundingBox` representations, all storey elevations within solid z-ranges).
- **Setbacks (2.3)**: Minimum setback $= 18.50\text{ m} \ge 18.0\text{ m}$ (even `BRM` and `RET` meet $\ge 18.5\text{ m}$).
- **Lot Coverage (2.5)**: $11{,}516.0\text{ m}^2 = 12.853\% \le 15.1\%$ ($13{,}529.6\text{ m}^2$).
- **Wetland Exclusions & Buffers (4.1, 4.4)**: All 7 buildings $\ge 20.13\text{ m}$ from `WET1` and $\ge 16.00\text{ m}$ from `WET2`; road centerlines $\ge 11.5\text{ m}$ from both wetlands (paved edges $\ge 8.5\text{ m} > 8.0\text{ m}$); all MV lines $\ge 8.5\text{ m}$ clear of both wetlands.
- **Hazard Separation (3.2 / Schedule B)**: Minimum `GEN` distance to occupied structures (`DH_P1`, `DH_P2`, `SUB`, `CTP`) $= 29.50\text{ m} \ge 28.0\text{ m}$.
- **Apparatus Access & Single Entrance (3.1, 3.3, 8.4 / Schedule C)**: Single continuous network from $(173.0, 0.0)$ on south frontage; maximum distance to any occupied/hazardous building $= 14.50\text{ m} \le 18.0\text{ m}$ in both Phase 1 and Full build-out.
- **Stormwater Retention (4.2)**: `RET` $= 2{,}400.0\text{ m}^2 \ge 1{,}616.6\text{ m}^2$ ($11.8\%$ of $13{,}700.0\text{ m}^2$ full impervious area; Phase 1 requirement $1{,}060.2\text{ m}^2$).
- **3D Acoustic Compliance (5.1, A.6)**:
  - Phase 1: `R1` $= \mathbf{36.20\text{ dB(A)}}$, `R2` $= \mathbf{36.59\text{ dB(A)}}$ ($\le 42.35\text{ dB(A)}$).
  - Full Build-out: `R1` $= \mathbf{36.75\text{ dB(A)}}$, `R2` $= \mathbf{36.84\text{ dB(A)}}$ ($\le 42.35\text{ dB(A)}$).
  - `DH_P1` ($10.0\text{ m}$) blocks `GEN`$\to$`R1` ($+6.84\text{ m}$ vertical margin), `CTP`$\to$`R1` ($+6.44\text{ m}$), and `CTP`$\to$`R2` ($+6.30\text{ m}$); `BRM` ($5.2\text{ m}$) blocks `GEN`$\to$`R2` ($+1.91\text{ m}$).
- **3D Visual Screening of `GEN` (5.2, A.2)**: Entire `GEN` footprint (centroid, all 4 corners, edge midpoints, $z \in [0, 3.4\text{ m}]$) fully blocked from eye height $1.7\text{ m}$ at `R1` (min vertical margin $+6.77\text{ m}$ via `DH_P1`) and `R2` (min vertical margin $+1.82\text{ m}$ via `BRM`) in both Phase 1 and Full build-out.
- **Phasing & Cross-Phase Utility Protection (7.1, 7.3, 7.4, 7.5)**: Phase 1 has exactly 1 `data_hall` (`DH_P1`), stands alone on all checks, and every road and MV segment stays $\ge 1.0\text{ m}$ outside all building footprints (zero cross-phase under-building crossings).
- **3D Massing (A.1–A.5)**: `DH_P1` GFA $= 9{,}100\text{ m}^2 \ge 7{,}200\text{ m}^2$, `DH_P2` GFA $= 9{,}088\text{ m}^2 \ge 7{,}200\text{ m}^2$, max building height $= 10.0\text{ m} \le 13.8\text{ m}$, multi-storey floor-to-floor height $= 5.0\text{ m} \in [3.2, 5.5]\text{ m}$.
- **Visual Audit**: Rendered full-site and zoomed North-East detail plans verified clean buffers, junctions, non-overlapping footprints, and full 4-corner visual/acoustic shadow cones.