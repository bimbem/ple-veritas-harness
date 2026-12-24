### Deliverable Summary

The final Phase 1 foundation package has been generated, audited, and written to:
- **`/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip`** (`41,106 bytes`, 6 files at archive root, zero stray files in deliverable directories):
  1. `foundation_geometry.json` — Rev. 2 BIM foundation parameter schema covering all 6 pads (`CR-P1`–`CR-P6`) and 36 foundations (`F1`–`F5`, `W1`).
  2. `ground_improvement_plan.json` — Rev. 2 BIM ground-improvement programme (`ns = 10.0`, `D = 30 in`, 2 rigs mobilised, pad assignments, stiffness moduli, treatment depths, pier linear footage, and modulus verification tests).
  3. `foundation_schedule.xlsx` — populated on `AV-CR-2604_foundation_schedule_TEMPLATE.xlsx` (36 rows, 100% matched to `foundation_geometry.json`).
  4. `foundation_feasibility_matrix.md` — full per-pad and per-foundation demand, four-method bearing capacity, settlement, angular distortion, shear-wall stability, governing constraints, and spread-only vs. improved-spread cost comparison.
  5. `constraint_register.xlsx` — populated on `constraint_register_template.xlsx` (`69` rows `<= 96`, citing verified governing documents, exact clauses/sections/sheet names, all 9 project RFIs, and explicitly setting aside cancelled/superseded/non-applicable documents).
  6. `design_basis.md` — opens with the required fenced `json` block followed by the full engineering narrative covering criteria hierarchy, rejected documents, bearing/settlement/FS basis, tolerable movement limits, ground-improvement parameter authorities, conflict resolutions, and campus rig optimisation.

---

### Governing Design Basis & Key Calculated Values

- **Governing Criteria & Precedence:** `UFC 3-220-01` (2012 c3), `UFC 3-301-01` (2023 c4), `UFGS 03 30 00`, `UFGS 31 00 00`, `UFC 3-220-20` (DM 7.2, 2025), `EM 1110-1-1905`, `EM 1110-2-2000`, `EM 1110-2-2502`, `EM 1110-2-2104` (excluding Table 3-1 hydraulic load factors), `FHWA GEC 13` Vol. 1 Ch. 5, `AV-CR-2604_Basis_of_Design_Structural_Rev3.docx`, `AV-CR-2604_Geotechnical_Data_Report_Rev2.pdf`, `AV-CR-2604_grading_and_groundwater_record.pdf`, `Loudoun_County_AHJ_amendment_letter_LC-BD-26-0774.pdf`, `KGS-26-0917`, and `AV-CR-2604_RFI_log.xlsx` (`RFI-004, 007, 009, 011, 013, 015, 017, 019, 021`). Cancelled (`UFC 3-220-01N`, `UFC 3-220-10N`), superseded (`BoD Rev. 1`, `Geotechnical Addendum 1`, `NOAA 1951–1980`), off-site (`Broadview Commons`), and bridge-only (`FHWA GEC 6`) documents were set aside.
- **Frost Protection:** NOAA NCEI `1981-2010` Station `USC00444909` (Lincoln, VA) 100-year AFI = **`556 °F-days`** (`> 500` per AHJ Amendment 3 & `RFI-007`) $\rightarrow$ governing minimum frost depth = **`42 in`** (superseding `1951-1980` `416 °F-days` / `30 in`).
- **Bearing Capacity & Groundwater:** General bearing-capacity equation (`UFC 3-220-20` Section 5-3.1.2 Eq. 5-15, Table 5-8 Brinch Hansen; Section 5-2.4 Eq. 5-14 `q_all,net = q_ult/FS - sigma'_zD`) with groundwater correction (`Section 5-3.2`, Fig. 5-6, `gamma_w = 62.4 pcf`), cross-checked against Meyerhof, Vesic, and Terzaghi (`UFC 3-220-01` `2-4.7.1`, `RFI-021`). Presumptive bearing values prohibited (`AHJ Amendment 4`, `UFC 3-220-01` `2-4.5.2` & `2-4.6.4 (1807.3.2.3)`, `RFI-009`).
- **Settlement & Angular Distortion:** `0.25 ft` sub-layers, `2V:1H` stress spread to `max(4B, 40 ft)` (`RFI-019`); two-layer `FHWA GEC 13` Eqs. (5-11)–(5-14) on improved pads (`ns = 10.0`, `D = 30 in`, `0.33 <= Ra <= 0.4627`, `q_g <= 18,000 psf`, `8 <= H_pier <= 25 ft`). All 36 foundations satisfy `s_tot <= 1.00 in` and all 30 bays satisfy angular distortion `<= 1/500 = 0.00200` (rejecting `FHWA GEC 6` bridge limits of `0.004–0.005`).
- **Concrete Durability & Reinforcement:** `CR-P1/CR-P4` (`S1, F1, W1, C1` $\rightarrow$ `4000 psi, w/cm <= 0.50`), `CR-P2/CR-P6` (`S2, F1, W1, C1` $\rightarrow$ `4500 psi, w/cm <= 0.45`), `CR-P3` (`S0, F1, W1, C1` $\rightarrow$ `W1` governs `4000 psi, w/cm <= 0.50`), `CR-P5` (`S0, F3, W1, C1` $\rightarrow$ `F3` governs `5000 psi, w/cm <= 0.40`). Strength shear/flexure designed with `phi_v = 0.75`, `phi_f = 0.90`, `rho >= 0.0018`, and `rho >= 0.0030` (`>= #4 @ <= 12 in`) on all footings thicker than `36 in`.

### Optimised Campus Programme

| Pad | Occupancy (`UFC 3-220-01` Table 2-3) | FS | Bearing Depth (`in`) | Decision | Governing Constraint | Spread-Only Cost (`USD`) | Improved Cost Excl. Mob (`USD`) | Adopted Pad Cost Excl. Mob (`USD`) | Pier Footage (`LF`) |
|---|---|---:|---:|---|---|---:|---:|---:|---:|
| `CR-P1` | Light Industrial, Public | 3.5 | 48 | `IMPROVED_SPREAD` | `BEARING` | `$224,407.61` | `$87,389.06` | `$87,389.06` | 761.0 |
| `CR-P2` | Light Industrial, Public | 3.5 | 48 | `IMPROVED_SPREAD` | `BEARING` | `$254,468.30` | `$93,444.68` | `$93,444.68` | 777.0 |
| `CR-P3` | Light Industrial, Public | 3.5 | 42 | `SPREAD` | `BEARING` | `$33,223.58` | `$57,313.45` | `$33,223.58` | 0.0 |
| `CR-P4` | Apartments, Office | 3.0 | 45 | `IMPROVED_SPREAD` | `BEARING` | `$56,812.61` | `$47,253.41` | `$47,253.41` | 424.0 |
| `CR-P5` | Warehouse | 2.5 | 48 | `SPREAD` | `BEARING` | `$18,055.16` | `$36,472.49` | `$18,055.16` | 0.0 |
| `CR-P6` | Light Industrial, Public | 3.5 | 48 | `IMPROVED_SPREAD` | `BEARING` | `$203,574.26` | `$89,315.57` | `$89,315.57` | 753.0 |

- **Rigs Mobilised:** `2` rigs (`RIG-1`: `CR-P1, CR-P2`; `RIG-2`: `CR-P4, CR-P6`, honoring `<= 2 pads/rig` per `KGS-26-0917` Section 4) = **`$80,000.00`** mobilisation cost.
- **Verification Testing:** `1` production modulus test per improved pad (`4` tests total @ `$9,500/EA`, `KGS-26-0917` Sections 2 & 5, `FHWA GEC 13` Ch. 5 Sections 4.4, 5.2.2, 5.2.3).
- **Dewatering:** `0 days` across all 6 pads (all adopted bearing depths `42–48 in` remain `>= 4.0 ft` above stabilised groundwater `8.0–21.0 ft`).
- **Total Adopted Campus Cost:** **`$448,681.46`** (all-spread baseline = `$790,541.52`; net campus savings = **`$341,860.06`**).

---

### Verification Checks Passed

An independent Python self-audit (`/tmp/veritas_work/audit_submission.py`) re-opened `/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip` from disk and passed with **0 errors**:
- Exact archive layout (6 files at root, `41,106 bytes < 25 MB`, clean workspace).
- Full Rev. 2 BIM schema validation for `foundation_geometry.json` and `ground_improvement_plan.json` (types, enums, 3-in grid, no nulls).
- Independent physics recomputation across all 36 foundations: bearing capacity (4 methods), net pressure including footing self-weight excess, groundwater correction, total settlement (`<= 1.00 in`), all 30 bay angular distortions (`<= 0.00200`), all 6 `W1` stability checks (`FS_sliding >= 2.0`, `e <= L/6`, `FS_uplift > 2.0`), RC shear & flexure (`phi_v = 0.75`, `rho >= 0.0030` on `h > 36 in`), and exact 2D `(x, y)` pier packing (`c-t-c >= 3.50 ft`, `0.33 <= Ra <= 0.4627`, `q_g <= 18,000 psf`, `8 <= H_pier <= 25 ft`).
- Penny-exact independent repricing reconciliation (`$448,681.46` across JSON, schedule, feasibility matrix, and design basis; `$790,541.52` all-spread total; `$341,860.06` net savings).
- Full 36-row cell-by-cell agreement between `foundation_schedule.xlsx` and `foundation_geometry.json`.
- Verbatim document, section, sheet-name, and RFI provenance audit across `constraint_register.xlsx` (`69` rows `<= 96`), `design_basis.md`, and `foundation_feasibility_matrix.md`.
- No MCP applications or external services were required for this offline task.