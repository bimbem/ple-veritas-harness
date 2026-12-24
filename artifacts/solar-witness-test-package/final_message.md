The municipal DER witness-test scope, scheduling package, and System Operations Center (SOC) Permission to Operate (PTO) release determination as of **07/14/2025** (ahead of the **08/15/2025** Alleron Municipal League written response) has been completed, verified, filed in the document store, and reconciled in case tracking.

---

### 1. Deliverable Filed
- **Document Store (Nextcloud):** `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` (61,927 bytes, 13 pages, Doc No. `DER-COMM-MUN-2025-0714`, Rev 0; verified byte-for-byte via SHA-256 `b016d7a83accc4c52303e6d16eeb0ac9032837ad87d464478c03ba0ab29e277d` and visually inspected page-by-page)
- **Mirrored Local Program Path:** `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`

---

### 2. Governing Design & Procedural Basis (As of 07/14/2025)
- **ENG-PRC-014 Rev 3** (`Witness_Test_Waiver_Procedure.pdf`, effective `04/30/2025`, Owner: Standards Engineering — Evan Solberg):
  - **§2 Scope:** Covers all ≥500 kW commercial small-scale (500 kW – 1 MW) and medium-scale (1 – 5 MW) DER facilities.
  - **§3 & Corollaries 1–5:** Waiver eligibility applies **only** to equipment listed on the **current** CEL edition on the waiver date; every installed inverter/protective device must appear on the current CEL; delisted or superseded-only listings and historical footnotes confer **no** eligibility.
  - **§4.1:** Current-CEL verification and explicit reservation of final waiver disposition solely to **Standards Engineering** (a positive eligibility finding is necessary, not sufficient).
  - **§4.2:** Mandatory pre-PTO on-site witness test per **IEEE 1547.1** and **DIS-01 Rev 4 §6** (and Table 5-1 / IEEE 1547-2018 Category II; plus **DPS-07 Rev 2 §6.2** where utility POI recloser/protection interlock applies); **no post-PTO deferral and no conditional PTO**.
  - **§4.3:** Required commissioning record contents and hard PTO gate requiring either a signed witness-test disposition or a signed Standards Engineering waiver disposition.
- **CEL-2025-Q2** (published `04/30/2025`, superseding `CEL-2024-Q4` published `10/31/2024`; next edition `CEL-2025-Q3` planned `07/31/2025`): Sole active CEL edition on `07/14/2025` (34 inverter rows, Rows 2–35; 6 PCS rows, Rows 2–7). Confirmed by row-level diff against `CEL-2024-Q4` that `Selvix SV-720` (formerly Row 29 of `CEL-2024-Q4`) and `Halbrick Solar HB-175` (formerly Row 20) were the two inverter models removed upon `04/30/2025` republication.
- **TCS-02 Rev 1 §5** (`06/01/2021`): Hard PTO prerequisite for all ≥500 kW sites — utility-owned RTU (`YOT-8963`, `YOT-8856`, or `YOT-7963`) physically installed, end-to-end commissioned (§3.6), and presenting valid live SCADA points confirmed by the SOC Shift Supervisor at PTO request (**no interim provision**).

---

### 3. Batch Scope & CEL-2025-Q2 Carriage Determinations (As of 07/14/2025)

| Municipal Array | Nameplate & Checklist | Scope on 07/14/2025 | Equipment Actually Installed | CEL-2025-Q2 Carriage Call & Basis | Eligibility / Action | Telemetry (TCS-02 §5) | Case Tracking |
|---|---|---|---|---|---|---|---|
| **Cravenwood High School Array** (`PXA-2024-0779`, `ALN-137`) | 860 kW AC\* (`COMM-CK-CRV-HS-01`) | **IN SCOPE** | Solmery Power `SM-215K-3P` | **CARRIED** — `CEL-2025-Q2`, Inverters tab **Row 6** (215 kW, UL 1741-SB, eff. `11/18/2024`) | **Waiver Eligible** (forwarded to Standards Eng. for written disposition) | **PENDING** (§5.1–5.4 open; awaiting RTU) | None required |
| **Marden Falls WRF Array** (City of Marden Falls) | 980 kW AC (`DER-CX-2025-0624-MFWRF`) | **IN SCOPE** | 4 × Solmery Power `SM-245K-3P` | **CARRIED** — `CEL-2025-Q2`, Inverters tab **Row 7** (245 kW, UL 1741-SB, eff. `01/27/2025`) | **Waiver Eligible** (forwarded to Standards Eng. for written disposition) | **PASS** (RTU installed; verified end-to-end with SOC) | None required |
| **Darnwick Elementary School Array** (Darnwick CSD) | 640 kW AC (`COMM-CHK-DARN-ELEM`) | **IN SCOPE** | `Arvexa PV-750` | **NOT CARRIED** — absent from `CEL-2025-Q2` (and superseded `CEL-2024-Q4`); batch copy-forward pre-mark invalid | **Ineligible — Witness Test Required Prior to PTO** | **PENDING** (§5.1–5.4 open; RTU not scheduled) | **WP #47** (Rel #8 → WP #45) |
| **Holcott Public Library Array** (Town of Holcott) | 510 kW AC (`CX-HOL-LIB-01`) | **IN SCOPE** | `Selvix SV-720` | **NOT CARRIED** — delisted `04/30/2025`; checklist footnote relies on superseded `CEL-2024-Q4` Row 29 only (non-qualifying per ENG-PRC-014 §3) | **Ineligible — Witness Test Required Prior to PTO** | **PENDING** (E-1, E-2, E-4 open; RTU not allocated) | **WP #48** (Rel #9 → WP #45) |
| **Lockmere Middle School Array** (`PXA-2024-0793`, `ALN-152`) | 720 kW AC (`COMM-LKM-MS-2025-06`) | **IN SCOPE** | **`Selvix SV-720`** (substituted on site post-checklist per Wiki Comment #15; outdated checklist shows 4 × `Torvane TE-180K`) | **NOT CARRIED** — evaluated on actually installed `Selvix SV-720` (delisted `04/30/2025`; superseded `CEL-2024-Q4` Row 29 only) | **Ineligible — Witness Test Required Prior to PTO** | **RE-VERIFY POST-SWAP** (`RTU-LKM-171-04` verified `06/17/2025` prior to inverter swap) | **WP #49** (Rel #10 → WP #45) |
| **Tresbay Community Center Array** (`PXA-2025-0061`, `ALN-176`) | 560 kW AC (`COMM-2025-TRB-01`) | **OUT OF SCOPE** (Withdrawn `07/09/2025`) | Withdrawn — not adjudicated *(info: 4 × Vexlar `VX-140C` on `CEL-2025-Q2` R18)* | **N/A — Withdrawn `07/09/2025`** per OpenProject WP #45 | Out of batch; reflect withdrawal in `08/15/2025` League response | N/A (was Pending) | None |

*\*Cravenwood High signed checklist Cover Sheet and §1.2 establish 860 kW (4 × 215 kW); the commissioning wiki metadata summary contains a clerical typo ("850 kW").*

---

### 4. Witness-Test Scope, Roles & Prerequisites (Darnwick — WP #47, Holcott — WP #48, Lockmere — WP #49)
- **Tests to Perform & Basis (ENG-PRC-014 Rev 3 §4.2, IEEE 1547.1, DIS-01 Rev 4 §6 & Table 5-1 / IEEE 1547-2018 Cat. II, DPS-07 Rev 2 §6.2 where applicable):**
  1. Protective-function trip & reconnect tests (ANSI 27/59 voltage, 81U/81O frequency, reconnect delay/thresholds against approved settings sheets; plus Lockmere Middle ANSI 25, ANSI 32, DER breaker trip, and POI recloser reclose-block interlock per DPS-07 §6.2);
  2. Anti-islanding function test per IEEE 1547.1 (loss-of-utility isolation ≤ 2.0 s);
  3. Voltage and frequency ride-through (Category II; Region III at Lockmere) and configured grid-support mode verifications;
  4. Post-swap RTU/SCADA point re-verification on `RTU-LKM-171-04` at Lockmere Middle (TCS-02 §3.6, §6.1).
- **Who Performs & Witnesses (ENG-PRC-014 §4.2–§4.3):**
  - **Performed by:** Customer or customer's commissioning agent (supplies written IEEE 1547.1 test plan, calibrated test instrumentation, and qualified personnel to operate equipment).
  - **Witnessed by:** Alleniom Utilities witness engineer (observes, records instrument identifiers, measured values, and pass/fail dispositions per test point, and signs/dates the witness-test record).
  - **Scheduled by:** DER Program Commissioning Coordinator (earliest mutually available date consistent with construction-complete status; **no post-PTO deferral or conditional PTO**).
- **What Must Be On File First:**
  - *Prior to Witness Test:* Re-marked checklists (`"witness test required"`, citing `CEL-2025-Q2`, recording actual installed make/model/serial/firmware — including amended checklist, updated as-built SLD/equipment schedule, approved Selvix SV-720 settings sheet, and AHJ check at Lockmere; pending Field Services Supervisor sign-off at Holcott; App ID/Feeder transcribed from project files for Darnwick & Holcott); customer/commissioning agent written IEEE 1547.1 test plan; instrument calibration records/IDs; qualified operator designation; approved protection settings sheet; manufacturer documentation / factory test report / CoC; scheduling correspondence (§4.2–§4.3).
  - *Prior to SOC PTO Release:* Signed and dated Alleniom witness engineer test record retained in the interconnection file (§4.3) **and** live utility-owned RTU + SCADA telemetry confirmed by the SOC Shift Supervisor per **TCS-02 §5**.

---

### 5. SOC PTO Release List (As of 07/14/2025, Before 08/15/2025 League Response)
- **Strictly on 07/14/2025 (prior to Standards Engineering signing any waiver disposition):** **0 arrays** can be released by SOC on `07/14/2025`, because **ENG-PRC-014 Rev 3 §4.3** bars PTO absent a signed Standards Engineering waiver disposition or signed witness-test record, and waiver disposition remains exclusively with Standards Engineering.
- **Sole SOC Release Candidate Prior to 08/15/2025 (upon Standards Engineering signing its written waiver disposition):** **Marden Falls Water Reclamation Facility Array (980 kW)** — the only in-scope, `CEL-2025-Q2`-carried array that also has live utility-owned RTU + SCADA telemetry verified end-to-end with SOC (requiring only: [1] Standards Engineering signed written waiver per §4.1/§4.3, [2] confirmation of `SM-245K-3P` CoC / factory test report on file per §4.3, and [3] SOC Shift Supervisor real-time live-telemetry confirmation at PTO issuance per TCS-02 §5).
- **Arrays Withheld / Excluded from SOC Release:**
  - **Cravenwood High School Array (860 kW):** Waiver eligible, but **held** from SOC release by Pending Section 5 RTU/SCADA telemetry (**TCS-02 §5** — no PTO without live telemetry, even after Standards Engineering waiver).
  - **Darnwick Elementary (640 kW), Holcott Public Library (510 kW), Lockmere Middle (720 kW):** **Held** pending mandatory pre-PTO on-site witness tests (**ENG-PRC-014 §4.2–§4.3**), plus RTU installation/live telemetry (Darnwick, Holcott) and post-swap SCADA re-verification (Lockmere).
  - **Tresbay Community Center (560 kW):** **Out of scope** (withdrawn `07/09/2025`).

---

### 6. Case Tracking (OpenProject) & Verification Checks Completed
- **Scheduling Work Packages Created (Project 3 — `DER Program Backlog Review`, Assignee: Evan Solberg, Priority: High, Milestone: `League Response`, due `2025-08-15`):**
  - **WP #47:** `Schedule On-Site Witness Test — Darnwick Elementary School Array (640 kW; Arvexa PV-750)` — linked to WP #45 (Relation `#8`)
  - **WP #48:** `Schedule On-Site Witness Test — Holcott Public Library Array (510 kW; Selvix SV-720)` — linked to WP #45 (Relation `#9`)
  - **WP #49:** `Schedule On-Site Witness Test — Lockmere Middle School Array (720 kW, PXA-2024-0793; Substituted Selvix SV-720)` — linked to WP #45 (Relation `#10`)
- **Batch Determination Recorded & Parent Case Closed:** Full `07/14/2025` batch determination posted to **WP #45** (Activity `#62`), confirming exact 1-to-1 agreement between the 3 non-carried arrays named in `Municipal_Witness_Test_Package.docx` and scheduling items **WP #47–#49**, and **WP #45** transitioned to **`Closed` (100%)**.
- **Final Self-Audit Passed:** Re-read WP #45 (`Closed`, 100%, 3 relations), verified WP #47/#48/#49 open and intact, confirmed Nextcloud `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` metadata and SHA-256 identity, and verified zero scratch files in deliverable directories.