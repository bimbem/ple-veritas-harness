All three PE audit defects have been corrected in the master build pipeline (`/tmp/veritas_work/build_submission.py`), `/filesystem/dc_structural__eor_revision__blind/output/submission.zip` has been regenerated from the single source of truth, and the complete archive has been re-verified on disk.

---

### Corrections Implemented

1. **`constraint_register.xlsx` (`CONSTRAINT REGISTER` sheet) — Fixed Clause-to-Requirement Mappings (69 verified governing rows, contiguous `RQ-001`–`RQ-069`):**
   - Updated **A/E/C Graphics Standard Release 2.2 (`ERDC/ITL SR-23-1`)** title block clauses to match their exact PDF headings:
     - `RQ-029` (formerly `RQ-030`): **`2.1.8`** — *Revision (Issue) Block* (referencing Section 7.3 for bottom-to-top `MARK`, `DESCRIPTION`, and `DATE` entries).
     - `RQ-030` (formerly `RQ-031`): **`2.1.9`** — *Management Block* (`DES`, `DRW`, and `CHK` fields).
     - `RQ-031` (formerly `RQ-032`): **`2.1.11`** — *Sheet Identification Block* (coordinated sheet number).
   - Updated **`RQ-054`** (formerly `RQ-055`) for **FC 1-300-09N (2024 Change 1)** clause **`12-3.3.4.5`** to reflect its actual heading (*File Naming Conventions*: invoking DoD A/E/C CAD Standard CAD model and sheet file naming conventions subject to Figures 12-3 and 12-4).
   - Removed the redundant/mischaracterized **`2-5.1`** row (former `RQ-004`, which applies only to special contract/local certifications); discipline signing and sealing remain registered under **`2-5`** (`RQ-003`), **`12-4`** (`RQ-057`), **`12-4.1`** (`RQ-016`), and **`48 CFR 52.236-25`** (`RQ-001`).

2. **`disposition_register.csv` (`RESOLUTION` column) — Removed Authority-Formatted Unshipped Section Numbers (HARD Citation Rule Compliance):**
   - Reworded `RESOLUTION` on **`EOR-2-001`**, **`EOR-2-006`**, **`EOR-3-006`**, **`EOR-3-008`**, and **`EOR-3-014`** to reference the project design analysis calculations/criteria qualitatively without the authority keyword `Section` followed by unshipped section numbers (`4.3`, `8.1`, `3.9`, `8.4`, `3.2`).

3. **`design_basis.md` (Narrative (b)) — Aligned ER 415-1-11 Subparagraph Citation Form:**
   - Replaced the non-verbatim token `paragraph 6.g` / `(6.g)` in narrative (b) with **`ER 415-1-11, paragraph 6, subparagraph g`** alongside verbatim **`paragraph 6.e`**, while preserving **`6.d`**, **`6.e`**, **`6.f`**, and **`6.g`** cleanly in `constraint_register.xlsx` (`RQ-049`–`RQ-052`).

---

### Updated Deliverable & Verification Summary

- **Final Deliverable:** `/filesystem/dc_structural__eor_revision__blind/output/submission.zip` (27,360 bytes compressed; 51,528 bytes uncompressed; exact 7 top-level files):
  1. `disposition_register.csv` (34 rows)
  2. `sheet_index.csv` (56 rows: 31 BP-2, 25 BP-3)
  3. `revision_log.csv` (33 rows: 16 BP-2, 17 BP-3)
  4. `issue_plan.csv` (33 rows: 3 BP-2 bundles, 2 BP-3 bundles)
  5. `continuation_sheet.md` (BP-2 SF 30 Continuation Sheet & Document 00 01 15 List of Drawings; BP-3 pre-advertisement statement)
  6. `constraint_register.xlsx` (69 verified governing rows, `RQ-001`–`RQ-069`, 0 rejected standards)
  7. `design_basis.md` (single valid fenced `json` block + narratives (a)–(d))

- **Unchanged Verified Engineering & Cost Basis:**
  - **BP-2 (`AMENDMENT`, `"0003"`):** 16 issued sheets (14 replaced incl. `GI-001` + 2 added `S-202`, `M-503`), 3 intact-discipline bundles (`35.2`, `38.3`, `46.0` MB), `revision_layers = ["G-ANNO-REVC", "G-ANNO-REVS"]`, set-wide `overflow_option = 2` (`$1,760` vs. Option 1 `$3,120`), `production_days = 14`, `backcheck_window_days = 15`, `delay_days = 1` (`$2,740`), title block defects `E-501` (`SEAL_DISCIPLINE_MISMATCH`) and `S-301` (`CHK_EQUALS_DRW`), **`total_usd = $57,865.59`**.
  - **BP-3 (`PRE_ADVERTISEMENT_REISSUE`, `""`):** 17 issued sheets (15 replaced incl. `GI-001` + 2 added `A-402`, `M-502`), 2 intact-discipline bundles (`45.5`, `45.7` MB), `revision_layers = []`, `overflow_option = "NONE"`, `production_days = 12`, `backcheck_window_days = 30`, `delay_days = 0` (`$0`), title block defects `A-501` (`CHK_EQUALS_DES`) and `M-101` (`SEAL_DISCIPLINE_MISMATCH`), **`total_usd = $46,053.20`**.
  - **Combined Total:** **`$103,918.79`** (recomputed independently from disk CSVs and live PDF annotations with `$0.00` discrepancy).

- **Re-Verification Checks Passed:**
  - Full automated verification suite (`/tmp/veritas_work/verify_submission.py`): **0 errors, 0 warnings** across ZIP layout, all 4 JSON schemas, cross-file consistency, intact-discipline bundle caps, and independent ledger recomputation.
  - Strict authority citation audit across all 7 files: **0 missing/unshipped authority citations**; every numeric clause token verified verbatim against shipped standards/eCFR XMLs.
  - Constraint register audit: **69/69 rows verified (100% precision)** against exact PDF section headings.
  - HARD 16-word licensing scan against all 10 shipped PDFs and eCFR XMLs: **0 violations** (no verbatim runs approaching the 16-word threshold).
  - Workspace hygiene: `output/` contains only `submission.zip` (and `.keep`); no scratch files left in deliverable folders. No MCP mutations were required by this task.