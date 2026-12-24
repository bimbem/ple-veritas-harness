### Deliverable Summary

**Submission Archive:** `/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip` (33,748 bytes)  
Archive root contents (all generated from a single-source-of-truth Python pipeline and independently re-audited from disk):
1. `deck_design.xlsx` — exact 6-sheet schema (`Zones`, `DesignBasis`, `Drifts`, `CalcSummary`, `Diaphragm`, `BOM`) matching `templates/deck_design_TEMPLATE.xlsx`.
2. `roof_deck_plan.dxf` — roof deck zoning plan in feet (`$INSUNITS = 2`), grid coordinates origin at Grid 1-A, with 14 closed `LWPOLYLINE` zone rectangles on `S-DECK-ZONE`, 3 zone labels (`Z1`, `Z2`, `Z3`) strictly inside their respective rectangles on `S-DECK-TEXT`, roof framing/braced frames on `S-FRAMING`, and framed openings (`RO-1`, `RO-2`, `RO-3`) on `S-OPENING`.
3. `constraint_register.xlsx` — sheet `Register` with 109 verbatim-verified rows (`<= 150` row cap), 0 superseded/non-governing citations, every row strictly `<= 8` numbers across all columns, covering all 28 governing constraint families.
4. `design_basis.md` — complete engineering narrative documenting document precedence, snow/wind/seismic bases, finite element diaphragm modelling & classification, and zoning/cost optimization.

---

### Governing Design Basis & Document Precedence

* **Governing Documents:** `T-118` Transmittal, `OBD-DC2-A Rev A`, `EOR-DC-RD-01 Rev 2` (superseding Rev 1), `DC2-A-STR_Roof_Structure_Model_RevC.ifc` (mm converted at `304.8 mm/ft`, geometry of record over 2D drawings), `A-201 Rev C` & `M-401 Rev C` (superseding `A-201 Rev B` where `SCR-N` was 6 ft south), `S-101 Rev 3`, `S-501 Rev 2`, `SNOW-2026-014 Rev 0` (superseding raw Canyon Ferry station records), `USGS ASCE 7-22 RC-III Site Class D` (superseding 2019 preliminary ASCE 7-16 RC-II/Site Class C), `LAT-2026-003 Rev 1`, `NORDECK B-36 Design Manual (2026 Edition)` (superseding Butte archive), `Deck_Stock_Availability_2026-07.xlsx` (16 ga excluded: 14-week lead time exceeds 9-week limit), `Cost_Plan_CP-RD-2026_Roof_Deck.xlsx`, `UFC 3-301-01 (2023 Change 6)`, and `29 CFR 1926.754(e)(3)`.
* **Key Design Parameters (`DesignBasis`):**
  * **Snow (`S02`–`S04`):** `PG_PSF = 63 psf`, `CE = 0.90`, `CT = 1.0`, `IS = 1.10` → **`PF_PSF = 43.66 psf`**, **`GAMMA_PCF = 22.19 pcf`**, `hb = 1.968 ft`.
  * **Gravity Live (`S01`):** **`LR_PSF = 20 psf`** unreduced (`At = 18 sf <= 200 sf`, `UFC 3-301-01` Table E-1 Item 51). Collateral dead load = `10.5 psf` (`4.5 psf` roofing/insulation + `6.0 psf` suspended MEP) plus deck self-weight.
  * **Wind & C&C Uplift (`S05`, `S06`, `S09`):** `V = 115 mph`, Exposure C → **`QH_PSF = 29.93 psf`**, **`A_ZONE_FT = 12.8 ft`**, **`WIND_X_KIP = 118 kip`**, **`WIND_Y_KIP = 152 kip`** (plus Wind Case 2 torsional load). Uplift resisting dead load excludes suspended MEP (`0.9 × (4.5 + w_deck)`).
  * **Seismic (`S07`, `S08`, `S10`):** **`SDS = 0.44`**, `SD1 = 0.24`, **`IE = 1.25`**, **`R = 3.25`**, `Omega_0 = 2.0`, `Cs = 0.16923`. Because `pf = 43.66 > 30 psf`, `0.2 pf` (`8.73 psf`) is added to the `18.0 psf` dead weight → **`W_SEISMIC_PSF = 26.73 psf`**, **`FPX_KIP = 195.43 kip`**, **`DIAPHRAGM_CLASS = SEMI-RIGID`**.
* **Key Reported Drifts (`Drifts`, bands running from face outwards per IFC Rev C):**
  * `MEP-PH-1` face `W`: `104.28 psf`, `60.00 → 41.20 ft` (x)
  * `SCR-N` face `S`: `89.46 psf`, `163.67 → 147.54 ft` (y)
  * `PARAPET` face `N`: `34.01 psf`, `179.33 → 167.07 ft` (y)
  * `RTU-1` face `E`: `98.17 psf`, `36.00 → 53.70 ft` (x)

---

### Selected Roof Deck Design & Verification Results

* **Decked Footprint:** `42,192 sf` (1,172 decked `6 ft × 6 ft` cells; 28 cells = `1,008 sf` excluded for framed openings `RO-1`, `RO-2`, and `RO-3`).
* **Zoning (2 gages, 3 attachment patterns, 3 zones, 14 rectangles — all within `EOR-DC-RD-01 Rev 2` Clause 10.2 limits):**
  * **Zone `Z1` (`18 ga, 36/9, 4 SCREW-10/span`, `8,640 sf`, 2 rects: West `x = 0..18`, East `x = 210..240`):** Gov `S08` — shear `971.4 / 1,039.5 plf` (DCR `0.935`), gravity `160.94 / 177.0 psf` (`0.909`), uplift `94.86 / 119.75 psf` (`0.792`), deflection `0.272 / 0.300 in`.
  * **Zone `Z2` (`22 ga, 36/9, 3 BP/span`, `15,768 sf`, 5 rects: South edge `y = 0..24`, North edge `y = 168..180`, MEP-PH-1 interior, West interior, below `RO-1`):** Gov `S04` — gravity `103.51 / 106.0 psf` (`0.976`), shear `460.4 / 483.7 plf` (`0.952`), uplift `68.73 / 74.50 psf` (`0.923`), deflection `0.283 / 0.300 in`. Placing softer 22 ga button-punched deck (`G' = 16.1 kip/in`) along the South edge shifts X-seismic load away from stiff Grid A frames (`55 kip/in`) toward Grid G (`18 kip/in`), keeping the `S10` amplified collector force below the `58.0 kip` splice limit.
  * **Zone `Z3` (`18 ga, 36/7, 3 SCREW-10/span`, `17,784 sf`, 7 rects: interior heavy snow-drift bands):** Gov `S02` — gravity `160.94 / 177.0 psf` (`0.909`), shear `642.4 / 742.7 plf` (`0.865`), uplift `67.92 / 93.14 psf` (`0.729`), deflection `0.272 / 0.300 in`.
* **In-Plane Diaphragm FEM Summary (`41 × 7` nodes, `40 × 6` shear panels + axial bars + 8 frame springs, regularization `< 0.04% < 2%`):**
  * `S05` (Wind X): `q = 382.4 plf`, `δ = 0.550 in`, chord `11.15 kip`, collector `15.35 kip`, `SEMI-RIGID`
  * `S06` (Wind Y): `q = 708.9 plf`, `δ = 1.132 in`, chord `23.45 kip`, collector `16.79 kip`, `SEMI-RIGID`
  * `S07` (Seismic X): `q = 641.8 plf`, `δ = 0.887 in`, chord `18.23 kip`, collector `28.13 kip`, `SEMI-RIGID`
  * `S08` (Seismic Y): `q = 971.4 plf`, `δ = 1.451 in <= 1.60 in` (`δ_MDD/Δ_ADDE = 1.083 <= 2.0`), chord `30.67 <= 38.0 kip`, collector `22.38 kip` (`2× = 44.75 <= 58.0 kip`), `SEMI-RIGID`
  * `S10` (Seismic X + `Omega_0` collectors): `q = 641.8 plf`, `δ = 0.887 in`, chord `18.23 <= 38.0 kip`, collector **`56.27 <= 58.0 kip`** (DCR `0.970`), `SEMI-RIGID`
* **BOM & Installed Cost (`Cost_Plan_CP-RD-2026`):**
  * `deck area 18 gage`: `26,424 sf` (`$116,794.08`); `deck area 22 gage`: `15,768 sf` (`$48,092.40`)
  * `support fasteners` (HX-12): `19,120 ea` (`$25,812.00`)
  * `sidelap connectors`: `7,512 ea` (`4,884 SCREW-10` + `2,628 BP`, `$6,457.56`)
  * Indirects (3 zones, 14 rects, 2 gages, 3 patterns): `$20,140.00`
  * **Total Installed Cost:** **`$217,296.04`**

---

### Verification Checks Passed

* **Hard-Constraint Verification (`S01`–`S10`):** Zero violations across gravity strength, live/snow & construction deflection, end bearing/web crippling, C&C uplift, diaphragm shear, in-plane deflection (`1.451 <= 1.60 in`), `SEMI-RIGID` classification (`1.083 <= 2.0`), chord (`<= 38.0 kip`) & `Omega_0`-amplified collector (`56.27 <= 58.0 kip`) splice limits, Clause 10.2–10.6 zoning/attachment/opening rules, NORDECK Clause 5.8/6.4 (no BP on 18 ga), and 9-week procurement lead-time cap (passed under both full-hole and proportional opening stiffness formulations).
* **Cross-File & Visual Audit:** Verified exact workbook schemas against templates, exact 1-to-1 match of all 14 zone rectangles between `deck_design.xlsx` and `roof_deck_plan.dxf`, exact BOM/cost/narrative consistency across all 4 files, and clean visual inspection of rendered `roof_deck_plan.dxf`.