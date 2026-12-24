All three audit defects have been verified, resolved via single-source-of-truth regeneration, and re-audited from disk in `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip`.

---

### Root Cause & Fixes Implemented

1. **Missed `J1` on `E-231` Viewport 6 (`ELECTRICAL / ENTRY — 6 OF 7`) — Fixed (`E-01`, `E-08`, `E-09`, `E-11`):**
   - Visual inspection of pixel `(3374, 3705)` on `E-231` confirmed the 4th `J1` junction box in the Electrical/Entry corridor at `(1.20 m, 17.28 m)`, Grid Bay `C1`, `0.45 m` from 2-hour rated partition `P3` (`RATED-2HR`), which had been clipped by a `y <= 3700` viewport filter (`y = 3705`). An exhaustive boundary scan across all 8 device plans confirmed no other real symbol was clipped anywhere in the drawing set.
   - Widened the enlarged-plan viewport filter (`y <= 1730` top row, `y <= 3780` bottom row) in the master projection script and regenerated `projected_devices.json`, adding `E-231,J1,C1,RATED-2HR,1` to `locations.csv` (`E-231` `J1` = **4**, `E-231` total = **22**, enlarged-plan total = **60**) and updating `takeoff.csv` to **`J1 = 38`** (**242 total scheduled devices**).

2. **Updated `(J1, RATED-2HR)` Attribution, `ACC-FIRESTOP-PAD` Purchase Quantity, and Basket Total — Fixed (`E-10`, `E-14`, `E-18`, `E-19`, `E-20`, `E-21`):**
   - Updated `(J1, RATED-2HR)` attribution rows in `bom.csv` from `12` to **`13`**:
     - `BOX-4SQ-15`: `13 × $1.99 = $25.87` (total required **154**, Band 2, `ceil(154 × 1.05) = 162`, purchase = **175** [7 cartons of 25])
     - `CVR-4SQ-BLANK`: `13 × $0.81 = $10.53` (total required **38**, Band 2, `ceil(38 × 1.05) = 40`, purchase = **40** [4 cartons of 10])
     - `ACC-FIRESTOP-PAD`: `13 × $94.06 = $1,222.78` (total required **29**, Band 2, `ceil(29 × 1.05) = 31`)
   - Updated `(PURCHASE),(STOCK)` row for `ACC-FIRESTOP-PAD` from `30` (`$2,821.80`) to **`40`** (`4` cartons of `10`, **`$3,762.40`**), eliminating the `E-18` spare-stock shortfall.
   - Corrected **Basket Total (attribution rows — work required):** **`$17,995.21`** (`+$96.86`).
   - Corrected **Purchase Commitment (purchase rows — required + 5% spare, whole cartons):** **`$21,168.10`** (`+$940.60`, informational).

3. **Full Cross-File Synchronization of `register.csv` and `basis.md` — Fixed (`E-21`, `E-22`):**
   - Parameterized all summary counts and breakdowns dynamically from the master dataset in `build_submission.py` and regenerated all 5 files (`takeoff.csv`, `locations.csv`, `bom.csv`, `register.csv`, `basis.md`) and `output/submission.zip` from one pipeline.

---

### Updated Deliverable Summary

- **Deliverable Archive:** `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip` (15,845 bytes)
- **Archive Contents:** `takeoff.csv`, `locations.csv`, `bom.csv`, `register.csv`, `basis.md`
- **Key Calculated Totals (242 total scheduled devices across 15 active marks; `R8 = 0`, `F6 = 0`; 2 unresolved non-legend symbols on `E-232` Bay `A4` and `E-233` Bay `C4` carried at 0):**
  - `R1: 51`, `R2: 8`, `R3: 8`, `R4: 6`, `R5: 32`, `R6: 4`, `R7: 6`, `R8: 0`, **`J1: 38`**, `P1: 7`, `F1: 12`, `F2: 4`, `F3: 3`, `F4: 6`, `F5: 30`, `F6: 0`, `D1: 27`
  - **Enlarged Plans (`E-231`–`E-233`):** 60 drawn devices (`E-231`: 22, `E-232`: 18, `E-233`: 20)
  - **Fire-Rated Boxes (`RATED-2HR` / `ACC-FIRESTOP-PAD`):** 29 required (`R1=10, J1=13, P1=1, F1=2, F2=2, F3=1`), 40 purchased
  - **Basket Total (Attribution Rows):** **`$17,995.21`**
  - **Purchase Commitment (Purchase Rows):** **`$21,168.10`**

### Verification Checks Passed

- Re-opened `output/submission.zip` from disk via `audit_submission.py` and confirmed **100% pass** on:
  - Exact 5-file archive layout and exact CSV column schemas
  - Exact device reconciliation across `takeoff.csv`, `locations.csv`, and `bom.csv` (`242` devices, `17` marks, `32` `(type_mark, condition)` pairs, `E-231 J1 = 4`, `(J1, RATED-2HR) = 13`)
  - Hard constraints `E-18` (`purchase_qty >= ceil(1.05 * req)` with exact rational arithmetic, including `ACC-FIRESTOP-PAD`: `40 >= 31`), `E-19` (whole cartons), `E-20` (required-quantity Band 2 unit pricing across attribution and purchase rows), and `E-21` (exact extended prices and Basket Total `$17,995.21`)
  - Complete 23-clause `register.csv` (`E-01`–`E-22`) and zero stale counts or totals across `basis.md` and `register.csv`.