### Defect Corrected & Re-Verified

- **Correction Applied:** Confirmed via direct vector-geometry and grid-bubble verification of `/filesystem/Birchwood/PackageA/02_Structural/Drawings/S-101_Foundation_Plan_Rev4.pdf` (05/29/2026) that Block C spans **10** transverse grid lines (`B, C, D, E, F, G, H, J, K, L` — omitting `I`) across **3** longitudinal grid lines (`6, 7, 8`), with **30** plotted spread-footing symbols (not 27). Updated Section 4, Finding 4.5, second bullet (Page 8) in `/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx` from `"27 spread-footing symbols across Grids B–L/6–8"` to `"30 spread-footing symbols across Grids B–L (omitting I) / 6–8 (10 × 3 grid)"`, regenerated the `.docx` from the single-source Python pipeline, and confirmed the fix by automated audit and visual `inspect_image` review of rendered Page 8.

---

### Updated Final Summary

#### Deliverable Issued
- **Path:** `/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx` (311,788 bytes; 10 pages; built directly on `/filesystem/Thelbridge_Verification_Memo_TEMPLATE_v1.docx` keeping its letterhead, header block, five numbered sections `1. PURPOSE` through `5. CONCLUSION AND RECOMMENDATION`, and signature block).
- **Header:** From **Rahul Nimkar, Geotechnical Reviewer** to **Adrian Vance, Project Engineer**, copied to **Rachel Marlbeck**, dated **07/20/2026** (Package A Verification Register Item 051).

#### Governing Design Basis & Key Calculated Values
- **Governing Criteria:**
  - **Specification Section 31 20 00 Rev.3 (03/06/2026), Article 3.6:** **1.0 in** maximum total settlement; **0.5 in** maximum differential settlement over 30 ft (Art. 3.6.A); mandatory written EOR notification and **no additional load until a written disposition is issued** where predicted or monitored settlements exceed tolerance (Art. 3.6.B); immediate reporting as readings approach tolerance (Art. 3.6.C).
  - **Design Basis Memorandum CB-DBM-001 Rev.2 (11/14/2025) & CB-GEO-007 Rev.0 (09/30/2025):** Ohio Building Code (2024 / IBC 2021 §1808.2), ASCE 7-16 Appendix C, ACI 318-19, **1/500** maximum angular distortion, and `KGI-2024-0417 Rev.2` controlling all geotechnical parameters.
  - **Stratum 2 CL Clay Parameters (`VMT-2025-0109-CON`, `VMT-2024-0917-PkgA-INDEX`, `KGI-2024-0417 Rev.2`):** El. 738.0 ft to El. 720.0 ft ($H = 18.0\text{ ft} = 216\text{ in}$, double drainage $H_{dr} = 9.0\text{ ft}$); $\gamma = 120\text{ pcf}$; $C_c = 0.28$; $C_r = 0.045$; $e_0 = 0.92$; $\sigma'_0 = 1,850\text{ psf}$ at mid-layer El. 729.0 ft; $\sigma'_p = 1,900\text{ psf}$ ($\text{OCR} = 1.027$; 50 psf margin); $c_v = 4.4 \times 10^{-4}\text{ cm}^2/\text{s}$ ($0.0409\text{ ft}^2/\text{day}$, virgin range); service-load mid-clay stress increase $\Delta\sigma = 900\text{ psf}$ ($\sigma'_f = 2,750\text{ psf} \gg \sigma'_p$).
- **Key Findings:**
  1. **Omission in `CB-GEO-007`:** Sheet 4 (`Consolidation`) was left blank (*"Not computed. Serviceability taken from the immediate settlement result on Sheet 3"*), despite Vantree consolidation parameters being transcribed onto Sheet 5 and explicit direction in `KGI-2024-0417 Rev.2` §§1, 8.1, and 9.1.
  2. **Primary Consolidation & Combined Total Settlement (5×–6× Exceedance):**
     - Normally consolidated 1-D formula (`KGI-2024-0417 Rev.2` §8.1): **$S_c = 5.42\text{ in}$** (0.452 ft).
     - Explicit bi-linear overconsolidated formula ($C_r = 0.045$ to 1,900 psf + $C_c = 0.28$ to 2,750 psf): **$S_c = 0.06 + 5.06 = 5.12\text{ in}$** (0.426 ft).
     - Combined with Sheet 3 immediate settlement ($S_i = 0.90\text{ in}$ at F-C6): **$S_{\text{total}} = 6.02\text{ in}$ (OC) to $6.32\text{ in}$ (NC)** — **6.0× to 6.3×** the 1.0 in limit (excluding secondary creep $C_\alpha$).
     - Sensitivity across the as-built footing-elevation conflict (El. 746.0 ft $\to$ Boussinesq $\Delta\sigma = 755\text{ psf}$ gives $S_c = 4.38\text{–}4.68\text{ in}$; El. 740.5 ft $\to$ $\Delta\sigma = 1,180\text{ psf}$ gives $S_c = 6.44\text{–}6.75\text{ in}$) confirms spread footings cannot comply without deep load transfer (keeping $S_c \le 1.0\text{ in}$ caps $\Delta\sigma$ at 140–185 psf).
  3. **Differential Settlement & Angular Distortion:** Projected adjacent-column differential consolidation settlement is **1.93–2.04 in** over 24 ft ($\theta \approx 1/140\text{–}1/150$; 2.41–2.55 in per 30 ft) and **2.52–2.67 in** interior-to-corner — exceeding Spec 31 20 00 Art. 3.6.A (0.5 in / 30 ft) by **3.9×–5.3×** and the 1/500 distortion limit by **>3×**.
  4. **Field Monitoring Correlation (`SM-BLKC-2026-Rev14.xlsx`, 15 rounds through 06/26/2026):**
     - Maximum cumulative settlement at interior footing **MP-7 (`FTG-C7`) = -0.61 in** (61% of 1.0 in limit; MP-6 = -0.58 in; corner MP-12 = -0.31 in) under partial construction dead load; observed differential is **0.30 in overall** and **0.23 in over 24 ft** (0.29 in / 30 ft).
     - Rate is **accelerating** (MP-7 14-day increment increased **2.33×** from -0.03 in/14 d in Rounds 2–4 to **-0.07 in/14 d = 0.0050 in/day** in Round 15).
     - Terzaghi 1-D double-drainage time-rate yields **$t_{50} = 390\text{ days}$ ($\approx 1.07\text{ yr}$)** and **$t_{90} = 1,679\text{ days}$ ($\approx 4.60\text{ yr}$)**; ~25% consolidation under partial staged dead load closely matches the observed 0.61 in (~11–12% of ultimate full-service consolidation). Even with zero additional load, MP-7 is projected to breach 1.00 in in **~78 days (~09/12/2026)**.
  5. **Document & As-Built Discrepancies Flagged:** 5.5-ft footing underside elevation conflict (`El. 740.5 ft` in `CB-GEO-007` vs. `El. 746.0 ft` on `Detail 3/S-201 Rev.4`), plan size/count conflict (`7'-6" × 7'-6" × 2'-0"` on `3/S-201` and **30** spread-footing symbols across Grids `B–L` omitting `I` / `6–8` (`10 × 3` grid) on `S-101 Rev.4` vs. 12 footings at `8.5–10.5 ft` in `CB-GEO-007` and monitoring log), governing footing mismatch (`F-C6` vs. `FTG-C7`), Sheet 2 net-pressure math (-169 to -188 psf vs. $P/B^2$), Sheet 3 Sublayer 2 sand modulus extending 2.75 ft into clay, and as-built status (footings cast 12/2025 with superstructure erected).

#### Disposition & Required Closeout Deliverables
- **Recommended Disposition:** **`NOT VERIFIED`** — Register status remains **`Open`**.
- **Loading & Hold-Point Restriction:** Invoke **Spec 31 20 00 Article 3.6.B** prohibiting additional permanent or construction loading on Block C; withhold hold-point release for any portion of the 07/22/2026 Level-3 placement contributing load to Block C.
- **Required Deliverables & Responsible Parties Prior to Closure:**
  1. **Gregory Nash, PE (Calloway Braddock Structural Engineers, LLC — EOR):** Revised, sealed `CB-GEO-007 Rev.1` completing Sheet 4 consolidation, Boussinesq superposition, time-rate/creep checks, and full reconciliation of all document discrepancies.
  2. **Gregory Nash, PE (Calloway Braddock — EOR) with Keil & Draycott Architects (AOR):** Formal written disposition (Spec 31 20 00 Art. 3.6.B), sealed foundation remediation/underpinning design transferring loads to Stratum 3 SW-GW below El. 720.0 ft (addressing downdrag and clay-aquitard sealing per `KGI-2024-0417 Rev.2` §9.6), revised drawings (`S-101/S-201 Rev.5`), and structural/architectural distress assessment.
  3. **Alden Roscombe, PE (Kelbrook Geotechnical, Inc.):** Written geotechnical concurrence on `CB-GEO-007 Rev.1`, monitoring back-analysis, and underpinning/aquitard-seal design, plus 12/2025 subgrade inspection records verifying cast bearing elevations.
  4. **Steven Kendrow, Marcus Whitfield & Dennis Halloran, PLS (Rowan Bay Constructors, Inc.):** Written stop-loading confirmation, as-built footing elevation/dimension records, immediate transmission of overdue post-06/26/2026 readings, **weekly (7-day)** settlement monitoring with same-day reporting per Art. 3.6.C, and remediation execution submittals.
  5. **Rahul Nimkar & Adrian Vance (Thelbridge PM Services):** Independent re-verification and superseding verification memorandum authorizing closure of Item 051.

#### Verification & MCP State Checks
- Re-ran automated `.docx` audit confirming the corrected `"30 spread-footing symbols across Grids B–L (omitting I) / 6–8 (10 × 3 grid)"` text, zero residual `"27 spread-footing"` references, all 5 template sections intact, zero raw non-filename underscores, strict adherence to Thelbridge disposition terminology, and clean `/filesystem` directory.
- Re-rendered to PDF/PNG via LibreOffice + `pdftoppm` and visually inspected updated Page 8 via `inspect_image` confirming clean typography and unchanged 10-page pagination.
- No MCP mail or calendar records exist in the container, and no source project record files were modified.