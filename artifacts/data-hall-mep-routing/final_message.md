### Deliverables Produced
- **`output/solution.py`** (42.8 KB) — Self-contained, deterministic Python script using only standard library + `numpy` + `ifcopenshell==0.8.4` (no PNG reads, no network, ~2.8 s runtime), writing an IFC4 model to `sys.argv[1]` (default `output/model.ifc`).
- **`output/model.ifc`** (501.1 KB) — Coordinated IFC4 model in millimetre project units (`IfcProject` → `IfcSite` → `IfcBuilding` → `IfcBuildingStorey`), 441 geometric products, 2D profiles only, `Pset_DCM_*` property sets attached, byte-for-byte deterministic across runs.
- **`output/reconciliation.json`** (8.2 KB) — Optional diagnostic reconciliation log mapping all 13 extracted numeric clearances, sizes, elevations, and spacing notes across `A-101`, `A-301`, `A-601`, `A-602`, `M-101`, `E-101`, and `F-101` to their exact model implementation and achieved metrics.

---

### Governing Design Basis & Reconciled Hall Geometry
- **Room & Slabs (`A-101`, `A-301`, `A-602`)**: Clear footprint `27000 × 21000 mm` (45 × 35 tiles at `600 mm` pitch). Structural floor slab top at `-900 mm` (`-1100..-900 mm`); access floor panel only at `-35..0 mm` (`35 mm` thick, no pedestal/plenum solid per `A-301` Note 6); ceiling slab soffit at `+3600 mm` (`3600..3800 mm`).
- **Structural Columns (6)**: `600 × 600 mm` (`IfcColumn`/`COLUMN`) full clear height `z = 0..3600 mm` on Grids A/B/C (`X = 8400, 16800, 25200 mm`) × Grids 1/2 (`Y = 8400, 16800 mm`).
- **Cabinets / Racks (128)**: `IfcFurniture`/`USERDEFINED`/`"Rack"` — 119 `C1` (`600 × 1200 × 2000 mm`) + 9 `N1` (`800 × 1200 × 2000 mm`), `42 RU`, `8.0 kW`, `1363 kg`, placed along Rows A–F (`Y = 3000, 6000, 8400, 11400, 13800, 16800 mm`) starting at `X = 1800 mm` with common cross-aisle east edge at `X = 11400 mm`, rotated about each cabinet's footprint centre (`0°` NORTH/`+Y` for Rows B/D/F; `180°` SOUTH/`-Y` for Rows A/C/E).
- **CRAH Units (22)**: `IfcUnitaryEquipment`/`AIRHANDLER`/`"CRAH"` — 4 perimeter units (`CRAH-01..04`, `1200 × 900 × 2000 mm`, `100 kW`, facing NORTH at tiles `B01, P01, AC01, AQ01`) + 18 in-row units (`CRAH-A01..F03`, `600 × 1200 × 2000 mm`, `50 kW`, facing per row).
- **PDUs (6)**: `IfcElectricDistributionBoard`/`DISTRIBUTIONBOARD`/`"PDU"` (`PDU-01..06`, `762 × 813 × 1959 mm`, `225 kVA`) placed `1800 mm` east of each row end (`X_sw = 21000..22000 mm`) with front faces flush with served row front faces (`A-101` Note 8); `1800 mm` NFPA 70 110.26(E) dedicated electrical space above (`1959..3600 mm`).
- **Cold-Aisle Containment (`CAC-BC` at `Y=7200`, `CAC-DE` at `Y=12600`)**: 4 roof panels (`1400 mm` wide × `55.5 mm` thick, `z = 2000.0..2055.5 mm`, West `1800..10200 mm`, East `11400..19800 mm`) + 8 flush exterior end doors (`IfcDoor`/`DOOR`, `60 × 1200 × 2055.5 mm`).
- **Sprinkler Heads (79)**: `IfcFireSuppressionTerminal`/`SPRINKLER` (`Ø50 mm`) — 63 ceiling heads (`z = 3574.6..3600.0 mm`, deflector `25.4 mm` below soffit) on the `3000 mm` `9 × 7` grid with the 2 column-adjacent heads relocated by `65 mm` to `(16435, 16500)` and `(25500, 16435)` per `F-101` Note 3; 16 in-aisle heads (`z = 1890.0..2000.0 mm`, deflector `110 mm` below containment roof underside).

---

### Coordinated MEP Routing & Calculated Performance
All three services enter at `(X = 0, Y = 9900 mm)` (`M-101`, `E-101`) and use straight axis-aligned segments with flush butt-joints (`0.5 mm` touch inset) on dedicated, non-interfering elevation tiers:

| Service | IFC4 Class / PredefinedType | Cross-Section | Tier Elevation (`z` centre / range) | Segments | Centreline Length |
|---|---|---|---|---:|---:|
| **Telecom Cable Tray (`CT-1`)** | `IfcCableCarrierSegment` / `CABLELADDERSEGMENT` | `683 × 127 mm` | Under-floor `-236.5 mm` (`-300.0..-173.0 mm`) | 5 | `57.92 m` |
| **Power Busway (`BW-1`)** | `IfcCableSegment` / `BUSBARSEGMENT` | `128 × 147 mm` | Overhead lower `+2700.0 mm` (`2626.5..2773.5 mm`) | 5 | `58.47 m` |
| **Chilled-Water Pipe (`CHW-1`)** | `IfcPipeSegment` / `RIGIDSEGMENT` | `OD 168.3 mm` (DN100 `114.3 mm` + `25.4 mm` insul. / ASTM C585 jacket) | Overhead upper `+2960.0 mm` (`2875.85..3044.15 mm`) | 7 | `85.52 m` |
| **Total (`L_yours`)** | — | — | `0.00 m` in `0..2600 mm` clear-height band | **17** | **`201.909 m`** |

- **Optional Diagnostics Included**: 134 clash-free supports/hangers (`47 BuswayHanger` at `<= 1450 mm <= 1500 mm` max spacing, `43 PipeHanger` at `<= 2400 mm`, `44 TraySupport` at `<= 1500 mm`) and 34 clash-free terminations (`6 BuswayTap`, `6 CableTrayDrop`, `22 ChilledWaterTermination`).

---

### Independent Verification Checks Passed
1. **Schema Gate**: `ifcopenshell.validate.validate(..., express_rules=True)` returned **0 issues**; length unit verified `MILLIMETRE`; **0** non-2D polyline points; **128/128** rack facing vectors verified exact.
2. **Clash Gate**: Exhaustive all-pairs 3D world-space `ifcopenshell.geom` check across all 441 products returned **0 hard clashes (`> 2.0 mm`)**, with `0.000 mm` cross-element overlap (even under an additional `+25.4 mm` radial pipe inflation test) and `0.500 mm` max same-service butt-joint touch.
3. **Connectivity Gate**: Each service forms **1 connected component** reaching `(0, 9900)` (`<= 0.2 mm`); every row A–F is served along **`82.5%–99.5%`** X-span (`>= 80%`) and **`85.0%–100.0%`** discrete 3D cabinets (`<= 2500 mm`); `CHW-1` reaches all 22 CRAHs within **`1360.4 mm` 2D / `2385.8 mm` 3D centre-to-centre** (`<= 2500 mm`).
4. **Code Compliance Gate**:
   - Overhead headroom min bottom `z = 2626.50 mm` (`>= 2600 mm`).
   - Under-floor Tray top `z = -173.00 mm` (`138.0 mm` clear below `-35 mm` access floor panel `>= 20 mm`; `600 mm` above `-900 mm` slab).
   - Ceiling sprinkler deflector vertical clearance = `530.57 mm` min (`>= 460 mm` standoff and outside the `450 mm` NFPA 13 obstruction zone); max overhead service width = `168.3 mm` (`<= 1200 mm`).
   - Tray–Busway separation = `2799.50 mm` vertical (`>= 300 mm`).
   - PDU dedicated electrical space CHW violations = **0** (min XY clearance `565.9 mm` south of `PDU-01`).
5. **Determinism & Visual Audit**: Verified byte-for-byte identical IFC output across repeated runs (both default path and `sys.argv[1]`) and visually verified rendered plan and cross-section views against the 7 input drawing sheets.