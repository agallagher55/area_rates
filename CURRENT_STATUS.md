# Current Status: 2026 Winter Area Rate Run

Last updated: 2026-12-11

A pick-up-where-we-left-off note for the 2026 Winter run. For the full run order see `steps.txt`;
for background on the problems found this season see `known_issues.md` (sections 3 to 7).

---

## The ask

Josh Ivey (Finance) gets the PVSC roll around Dec 15 and wants to call GIS from the QA test client
on the **evening of Dec 18, 2026**. Everything in this run is against **QA** (`ms-gis-sql-q21`, `GISRW01`; Prod RW is `ms-gis-sql-p21`, Prod RO is `ms-gis-sql-p22`).

## Where we are

**Waiting on transit in QA.** Eight of nine area rates are built in QA. The 2026 Local Transit boundary
is in Prod (Dec 10); Tristan is posting it to QA. Then run transit and load.

| Step (steps.txt) | Status |
|---|---|
| 1. `update_non_prod_poly_data.py` (Prod to QA copy) | Done 2026-12-09. Rerun once transit is in Prod. |
| 2. `area_rates.py` (overlays to `SAP_*` tables) | Done for 8 of 9. Transit pending. |
| 3. SQL (`prepare_sql_scripts.py`, then `Run_*.sql`) | Done for 8 of 9. `Run_Transit.sql` pending. |
| 4. `qc_sql_tables.py` | Not in the repo (open item 7 in steps.txt). Manual count checks used instead. |
| 5. Size the change for Finance | Done. See `qc/2026_winter_m1_r_comparison.csv`. |
| 6. `alter_final_tables.py` (load into `Area_Rates_PID_AAN`) | On hold until transit is done. |
| Email to Josh | Drafted in `EMAIL_DRAFTS.md`, not sent. |

## Key settings (local copy on T:)

- Working folder: `T:\work\giss\monthly\202612dec\gallaga\area_rates\area_rates\`
- Parcel snapshot: `scratch.gdb\Parcel_20261209`, set in the local `area_rates.ini [Parcels] export_path`.
  **Never re-export it this season.** Don't overwrite the local ini with the repo copy (its `export_path` is blank).
- `[Transit] descrip = 2026 Local Transit`, `source` blank (reads the QA SDE layer).
- SQL folder: `T:\work\giss\tools\Area_Rates\v2026_Winter - SAP\SQL Server`.
  It now holds the fixed `Run_ComFacServ.sql`. Check that the T: copy of `Run_PrivRd.sql` has
  `WHERE arcode IS NULL OR arcode = ''''` before any rerun.
- `TAXYEAR` stays 2026.

## Results so far (QA)

| Area rate | July 2026 table | Winter 2026 | Change |
|---|---|---|---|
| Commercial M100 to M140, PIDs | 166,240 | 170,977 | +4,737 (+2.8%) |
| Commercial, AANs | 164,014 | 168,710 | +4,696 |
| Private roads R000 to R210, PIDs | 959 | 969 | +10 |
| Private roads, AANs | 947 | 960 | +13 |

- The July 2026 commercial and private roads results were (inferred from table dates) built from
  2023 `SAP_*` inputs. This run corrects that.
- Private roads: 22 PIDs drop off R120 (6), R140 (8) and R180 (8). All are still on the roll. They are
  slivers (under 2% inside) or no longer touch the boundary. Boundaries were last dated 2014 to 2019, so
  this is most likely parcel fabric change since 2023. Listed in the Finance email for confirmation.
- R060 and R200 gains are new subdivision lots (41523xxx, 4148xxxx and 4150xxxx PIDs).

## Fixes made this run (all on main or the working branch)

- `private_roads()` single-pass split had dropped each parcel's outside-area rows, so slivers were
  assigned codes (959 to 1,378 PIDs). Fixed in 51cfac9: per-code tables carry a NULL-code row for the
  rest of the parcel, so the SQL's largest-area rule applies again.
- Commercial step 1 SQL now treats empty-string codes as blank. This removed 22 PIDs / 33 AANs with a
  blank ARCODE (mostly 45 and 60 prefix parcels, largely outside HRM).
- `private_roads()` deletes each `SAP_PrivRd_{code}` before export and names the table if it is locked (570a6f5).
- Transit selection by `DESCRIP` from the `[Transit]` ini section; parcel snapshot never silently re-exported.
- SQL inputs renamed to match what `area_rates.py` writes (`SAP_commercial`, `SAP_PrivRd_{code}`).

## Immediate next steps

0. **Blank-code check: DONE 2026-12-10.** All 8 built `AR_*_FINAL_SAP` tables have 0 blank-code rows.
   `Run_Taxdes.sql`, `Run_ActiveTrans.sql`, `Run_Stormwater.sql` and `ar_Transit1_pid_SAP.sql` had the same
   NULL-only test that let blanks into commercial; fixed in the repo for future runs, no rerun needed now.
   (`SQL/ComFacServ` is the ComFac area rate, not commercial; it already deletes blank codes.)
1. **Transit boundary: in Prod, being posted to QA.**
   - Prod RW (`ms-gis-sql-p21`) Default has OBJECTID 825, DESCRIP `2026 Local Transit`, SDATE 2026-12-10,
     353,433,767 m² (same as the July boundary). It shows in `_evw` only (not yet compressed to base), which is fine.
   - 2026-12-10, 3:19 PM: it was not in QA yet. Tristan said he is posting it to QA himself.
2. **Do NOT run `update_non_prod_poly_data.py`** for this. Tristan is posting to QA directly, and rerunning the
   copy would also refresh the QA LINNS tables and parcel layer, so transit would be built from different
   roll links than the other 8 area rates. Only fall back to it if Tristan can't post to QA.
   Once he says it's posted, confirm on QA q21 (expect one row, `[2026 Local Transit]`, ~353,433,767 m²;
   the OBJECTID will differ from Prod's 825):

   ```sql
   USE [GISRW01];

   SELECT OBJECTID, '[' + DESCRIP + ']' AS descrip, SDATE, SHAPE.STArea() AS area_m2
   FROM SDEADM.LND_area_rate_transit_evw
   WHERE DESCRIP LIKE '%2026%';
   ```
3. **Run transit only:** in the local `area_rates.ini`, comment out every feature except
   `LND_area_rate_transit` with `;`, run `area_rates.py`, then restore the list. Expect
   "Using previously exported parcels" and "Selected N '2026 Local Transit' boundary feature(s)".
4. **Run `Run_Transit.sql`** in SSMS on q21 `GISRW01`, then compare against the July table (M060 had 105,787 rows):

   ```sql
   USE [GISRW01];

   SELECT ARCODE, COUNT(DISTINCT PID) AS pids, COUNT(DISTINCT ACCTNO) AS aans, COUNT(*) AS row_count
   FROM SDEADM.AR_TRANSIT_FINAL_SAP
   GROUP BY ARCODE
   UNION ALL
   SELECT 'JULY ' + AREARATE_CODE, COUNT(DISTINCT PID), COUNT(DISTINCT AAN), COUNT(*)
   FROM SDEADM.Area_Rates_PID_AAN
   WHERE AREARATE_CODE = 'M060'
   GROUP BY AREARATE_CODE;
   ```
5. **Load:** run `alter_final_tables.py` (QA SDE and QA `web_RO.gdb`). Rerun the per-code counts on
   `Area_Rates_PID_AAN`; there should be no blank `AREARATE_CODE` rows.
6. **Check the QA `Area_Rate_Overlay_Result` service** returns the new data.
7. **Send the email to Josh** from `EMAIL_DRAFTS.md` as a reply on the "RE: Assessment Roll" thread,
   updating the transit line first. Target: well before Dec 18.

## Optional / later

- Spot check in Pro that 40056350 (R180) and 41252198 (R140) sit outside their private road polygons.
- After sign-off, drop leftover QA tables: `SAP_PrivRd_*_compare`, `SAP_COMFAC_NEW`.
- `qc_sql_tables.py` is missing from the repo (steps.txt open item 7).
- Prod promotion follows the usual process after Finance signs off on QA.
