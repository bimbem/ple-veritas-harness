### Deliverable Produced
- **File Path:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx` (`279,213` bytes, 10-page Word technical note on The CFD ME letterhead, dated `10/10/2025`, signed by **Gordon Selby, PE [AZ PE #48213]** and reviewed/concurred by **Marguerite Falk, PE [AZ PE #42798]**, carrying the mandatory stamp boundary: *"CFD thermal analysis only. Fire-resistance rating certified separately by others."*).
- **Disposition:** **Attempt 3 (`SLURM Job 41304`) REJECTED — Steady Attempt 4 PROHIBITED — Transient LES `fireFoam` Production Run AUTHORIZED.**

---

### Summary of Key Engineering Findings & Calculated Values

#### 1. Residual Plateau Diagnosis & Non-Existence of a Steady Solution
- **What the plateau is:** Physical **buoyant plume puffing** (periodic necking, toroidal vortex shedding, and re-formation at the fire base), not numerical convergence stalling or GAMG pressure noise. From outer iteration `400` to `800`, Attempt 3's $U_x$ initial residual oscillated between $3.24 \times 10^{-4}$ and $7.83 \times 10^{-4}$ (dimensionless) and $p$ between $2.02 \times 10^{-5}$ and $2.86 \times 10^{-5}$ (dimensionless), synchronous with Probe 0 ($x = 1.5\text{ m}, y = 0.0\text{ m}, z = 8.0\text{ m}$ AGL) oscillating $\sim 40\text{ K}$ in $T$ and $\sim 2.4\text{ m/s}$ in $U_z$.
- **Predicted vs. observed puffing ($D = 3.0\text{ m}$ fire-front segment, Cetegen–Ahmed correlation $f = 1.5 \cdot D^{-1/2}\text{ Hz}$):**
  - **Normative prediction:** $f = \mathbf{0.87\text{ Hz}}$ (unrounded $0.8660\text{ Hz}$), $T = \mathbf{1.15\text{ s}}$ (unrounded $1.1547\text{ s}$).
  - **Attempt 3 observed:** $T = \mathbf{1.15\text{ s}}$, $f = \mathbf{0.87\text{ Hz}}$ ($1 / 1.15\text{ s} = 0.8696\text{ Hz}$).
  - **Closeness:** **Within $0.41\%$** of exact unrounded theory ($-0.41\%$ on period, $+0.41\%$ on frequency; $99.59\%$ / $100.41\%$ ratio) and **$0.00\%$** discrepancy at two decimal places.
- **Does a steady solution exist?** **No.** Across the SOW §3.1 wind envelope ($5.0\text{ m/s}$ to $12.0\text{ m/s}$), $\text{Fr} = 0.92$ to $2.21$ ($\text{Fr} = 1.47$ at $8.0\text{ m/s}$, all dimensionless), placing this in the mixed-convection reacting-fire regime. Per `CFDME_Modeling_Standards_Fire_rev4` §4 ("No time-invariant resolution") and §3.6, no time-invariant flow field exists that any residual-tolerance schedule can converge to.

#### 2. Compliance Audit of Delivered Setup (`CFDME_Modeling_Standards_Fire_rev4`)
- **Conforming:** `fireFoam` v2312 binary; fluid thermophysical package (`hePsiThermo`, `reactingMixture`, `sutherland`, `janaf`, `sensibleEnthalpy`, `perfectGas`, ambient $308.15\text{ K}$ / $35.00\text{ }^\circ\text{C}$); `atmBoundaryLayerInletVelocity` velocity profile settings.
- **Non-conforming / Required corrections:**
  - **Execution mode:** Forced pseudo-steady outer SIMPLE loop (`nOuterCorrectors = 1`, steady under-relaxation `U 0.3 / p 0.2 / h 0.5 / k,eps 0.4`, loosened `residualControl` overrides) $\rightarrow$ **transient PIMPLE LES** with adaptive Courant time stepping.
  - **Turbulence closure:** Steady `RAS / kEpsilon` $\rightarrow$ **LES with WALE** (preferred per §5 for heated solid boundaries) or **Dynamic Smagorinsky** (Germano–Lilly, $2\Delta$ test filter), with post-transient wall $y^+$ check.
  - **Time-control dictionary (`system/controlDict`):** Steady iteration-based settings $\rightarrow$ authorized transient `controlDict` below.
  - **Combustion coupling:** `EDC` model conforms, but chemistry solved every 5 outer iterations coupled to RANS $k$-$\varepsilon$ $\rightarrow$ evaluate **EDC every transient time step** coupled to LES SGS strain rate.
  - **Radiation (`fvDOM`):** Single-band `greyMeanCombustion` with `32 rays` and no cavity radiation $\rightarrow$ **2 wavelength bands split at $2.5\ \mu\text{m}$** ($1200\text{–}1700\text{ K}$ range) and **4 angular directions ($S_4$-equivalent quadrature)** per §3.4 & Appendix A, plus active cavity radiation (emissivity $0.90$ concrete, $0.25$ galvanized steel [dim.]).
  - **Multi-region CHT & solid properties:** Single-region fluid-only solve $\rightarrow$ mandatory **4-region CHT** (`outerLeaf`, `cavity`, `innerLeaf`, `ties`) via `chtMultiRegion*` matched $T$ and heat-flux BCs with **temperature-dependent solid $k(T), \rho(T), c_p(T)$** (§3.5, §6).
  - **Companion turbulence inlet & `fvSchemes`:** Replace RANS `k`/`epsilon` inlet fields with LES-consistent `atmBoundaryLayer*` fields; replace steady/upwind `fvSchemes` with 2nd-order transient LES schemes; permanently quarantine archived Dry Wash Aerospace copy (`OAS_case_setup_from_DWA.txt`, prohibited under §7).

#### 3. Authorized `system/controlDict`, Diff vs. Mulshi, Mesh Verification & Carry-Forward
- **Authorized transient time-control block** (governed by `CFDME_Modeling_Standards_Fire_rev4` §4 and `/Firm/Standards/Reference_Cases/fireFoam_transient_controlDict.txt`):
  - `application fireFoam;` | `startFrom latestTime;` | `startTime 0;` (`0.00 s`) | `stopAt endTime;` | `endTime 31.10;` (`31.10 s` = `8.00 s` startup + `23.10 s` covering `20.01` exact cycles; exact floor `31.0940 s`, nearest `31.09 s`) | `deltaT 0.001;` (`0.001 s`) | `writeControl adjustableRunTime;` | `writeInterval 0.0461;` (`0.0461 s`, largest 4-decimal interval strictly giving $25.05 \ge 25$ samples/cycle vs. exact ceiling `0.046188 s`; `0.0462 s` yields $24.99 < 25$; `0.0460 s` gives $25.00$ on rounded `1.15 s`) | `purgeWrite 0;` | `writeFormat ascii;` | `writePrecision 8;` | `writeCompression off;` | `timeFormat general;` | `runTimeModifiable true;` | `adjustTimeStep yes;` | `maxCo 0.9;` (`0.9` dimensionless) | `maxDeltaT 0.01;` (`0.01 s`, governed by reference dictionary).
- **Nine (9) entries differing from Mulshi's delivered `Case/system/controlDict`:**
  1. `startFrom`: `startTime` $\rightarrow$ `latestTime`
  2. `endTime`: `2000` iterations (log stopped at `800` iterations) $\rightarrow$ `31.10 s`
  3. `deltaT`: `0.01 s` (pseudo-time; `1` iter/step in log) $\rightarrow$ `0.001 s`
  4. `writeControl`: `timeStep` $\rightarrow$ `adjustableRunTime`
  5. `writeInterval`: `100` time steps $\rightarrow$ `0.0461 s`
  6. `writePrecision`: `6` digits $\rightarrow$ `8` digits
  7. `adjustTimeStep`: `no` $\rightarrow$ `yes`
  8. `maxCo`: `(absent)` $\rightarrow$ `0.9` (dimensionless)
  9. `maxDeltaT`: `(absent)` $\rightarrow$ `0.01 s`
- **Mesh & Verification Scope:** Attempt 3 ran on the **production multi-region mesh** (`log.snappyHexMesh_20251009.txt`, `OAS-WUI-01_revC`, `11,214,862 cells`, 5 cellZones, 13 patches, $z_{\max} = 40.0\text{ m}$, $\min V = 3.02 \times 10^{-6}\text{ m}^3$) — *not* the separate fluid-only study fine grid (`11,196,000 cells`, 1 cellZone, 6 patches, $z_{\max} = 60.0\text{ m}$, $\min V = 1.936 \times 10^{-3}\text{ m}^3$).
  - **Covered:** Production mesh `checkMesh` (`Mesh OK`, max non-orthogonality $58.34^\circ \le 65^\circ$, max skewness $2.14 \le 4.0$, max AR $8.42$ [dim.]); plume-core $D^*/\Delta x = 3.76\text{ m} / 0.5\text{ m} = 7.52$ (reported $7.5$, within $[5, 10]$); Pope resolved-TKE $= 84\% \ge 80\%$ and puffing period $1.15\text{ s}$ on the *fluid-only study fine grid* (no GCI per QA Standard rev 3 §§4, 6).
  - **Not covered:** Post-solve Pope resolved-TKE on the actual `11,214,862`-cell production mesh; CHT solid/cavity/tie resolution (L7 $31.25\text{ mm}$ is $2\times$ finer than L6 $62.5\text{ mm}$, requiring audit vs. §6's $4\times$ embedment rule); post-transient solid-wall $y^+$; domain-top height sensitivity ($40.0\text{ m}$ vs. $60.0\text{ m}$); timing/Courant equivalence between the two meshes.
- **Carrying forward & Inlet Defining Settings:** `OAS-WUI-01_revC` geometry, `11,214,862`-cell mesh, `fireFoam` v2312 binary, fluid `hePsiThermo`/`janaf`/`C7H16` chemistry, `EDC` & `fvDOM` closure families (corrected per above), `scotch` decomposition, monitor probes (plus added Pope-TKE and solid probes), and `atmBoundaryLayerInletVelocity` with **$U_{\text{ref}} = 8.0\text{ m/s}$** (matrix: $5.0, 8.0, 12.0\text{ m/s}$), **$Z_{\text{ref}} = 6.1\text{ m}$** ($20\text{ ft}$ equivalent; exact $6.096\text{ m}$), **$z_0 = 0.03\text{ m}$**, **$d = 0.0\text{ m}$**, **`flowDir = (cos(240°), sin(240°), 0)`** (matrix: $240^\circ, 270^\circ$; with pre-launch radians/axis-sign check per Units SOP §2), ambient **$308.15\text{ K}$** ($35.00\text{ }^\circ\text{C}$), and LES-consistent `atmBoundaryLayer*` turbulence inlet BCs.

#### 4. Cost, Projection Basis Audit & Attempt 3 Consumption
- **Solver wall clock on firm linear-scaling basis** (study fine grid: `40.00 s` in `5 h 45 min` = `6.96 s/h` or `8.625 min/s`, solver wall clock only):
  - **One authorized case (`31.10 s`; exact `31.0940 s`):** **`4 h 28 min`** (`268.2 min`; identical `4 h 28 min` for `31.0940 s`, `31.09 s`, and `31.10 s`).
  - **Full SOW §3.1 matrix (`6 cases`, no restart discount):** **`26 h 49 min`** (`1609.4 min`; identical `26 h 49 min` for `31.0940 s`, `31.09 s`, and `31.10 s`).
- **Can the firm projection basis be met?** **No.**
  - **Condition 1 (Fixed mesh, solver stack, core count) — FAIL:** Production mesh has $641\times$ smaller min cell volume ($8.62\times$ smaller min edge); solver adds 4-region CHT + 2-band `fvDOM`; study fine-grid core count on `borrego + cloud burst` was never recorded.
  - **Condition 2 (Rate from actual production grid) — FAIL:** Violated by importing the fluid-only study rate onto the multi-region production mesh.
  - **Condition 3 (6 SOW cases, no restart discount, inlet-invariant cost) — PARTIAL / CHALLENGED:** 6-case count and zero restart discount hold, but inlet-cost invariance is broken by zero Courant headroom at $12.0\text{ m/s}$.
  - **Conditions 4 & 5 (Solver wall clock only; linear scaling stated) — MET** as documented.
- **Time step & Courant margin implications & worth of the figure:** Study fine grid ran at $\overline{\Delta t} = 2.2 \times 10^{-3}\text{ s}$ ($4.55\times$ below `maxDeltaT = 0.01 s`, so 100% Courant-clamped) with **$\text{Co}_{\max} = 0.90$ against limit $0.9$ (`0.00` margin)**. With zero headroom, exposing the production mesh's $14.45\text{ mm}$–$31.25\text{ mm}$ cells and $12.0\text{ m/s}$ winds will cut $\Delta t$ sharply below $2.2 \times 10^{-3}\text{ s}$. Therefore, **`4 h 28 min` / `26 h 49 min` is only an optimistic lower-bound floor**, not a valid budget or schedule commitment; a `10.00 s`–`12.00 s` benchmark on the actual production mesh, full CHT+LES stack, and a recorded core count is required first.
- **Attempt 3 consumption & usability:** Consumed **`6 h 41 min`** (`24,060 s`, `64 cores` / `4 nodes`, `424.3 CPU-h` user, `3.14 GiB/rank` RSS, `800` outer iterations) — **`2 h 13 min` more** (**`149.5%`**, or **$49.5\%$ more**) than one projected authorized case. **Zero solution fields or probe data are usable downstream** (must be purged before launching clean `startTime = 0.00 s`); only its puffing diagnostic proof and cluster/memory loading sanity check (`3.2%` `scotch` imbalance, `3.14 GiB/rank` RSS baseline) carry operational record value.

---

### Verification Checks Completed
- Re-opened `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx` from disk and passed **36/36** automated content, arithmetic, SI-unit, decimal-precision, and stamp-boundary checks.
- Exported all 10 pages to PDF/PNG via LibreOffice and visually inspected rendered pages via `inspect_image` (confirming letterhead, table column proportions, Figure 1 legibility, monospaced `controlDict` alignment, and unsplit Reviewer & PE Stamp Block on Page 10).
- Confirmed `/filesystem` contains no scratch files (all scripts and renders kept in `/tmp/veritas_work/`) and no MCP actions were required.