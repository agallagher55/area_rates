# Current Status: 2026 Winter Area Rate Run

Last updated: 2026-12-15

A pick-up-where-we-left-off note for the 2026 Winter run. For the full run order see `steps.txt`;
for background on the problems found this season see `known_issues.md` (sections 3 to 7).

---

## The ask

Josh Ivey (Finance) gets the PVSC roll around Dec 15 and wants to call GIS from the QA test client
on the **evening of Dec 18, 2026**. Everything in this run is against **QA** (`ms-gis-sql-q21`, `GISRW01`; Prod RW is `ms-gis-sql-p21`, Prod RO is `ms-gis-sql-p22`).

## Where we are

**QA is complete and checked (2026-12-11).** All nine area rates are built and loaded into QA
`Area_Rates_PID_AAN` (730,452 rows), with the post-load check and spot checks passed. Nothing is waiting on
data. What remains is the hand-off to Finance and, after their sign-off, Prod. See **Next steps** below.
2026-12-15: both QA overlay services confirmed serving the Winter data; the "GIS Authenticator Ticket" reply
was sent (QA uses the token, Prod is still public until externalization, hoped for February to March 2027).

| Step (steps.txt) | Status |
|---|---|
| 1. `update_non_prod_poly_data.py` (Prod to QA copy) | Done 2026-12-09. No rerun needed: Tristan posted transit to QA directly (confirmed 2026-12-11). |
| 2. `area_rates.py` (overlays to `SAP_*` tables) | Done for 9 of 9. Transit-only run DONE 2026-12-11 (09:48 to 09:50), output in QA `SAP_transit`. |
| 3. SQL (`prepare_sql_scripts.py`, then `Run_*.sql`) | Done for 9 of 9. `Run_Transit.sql` DONE 2026-12-11 09:54 (QA q21 GISRW01), 105,880 final rows. |
| 4. `qc_sql_tables.py` | Not in the repo (open item 7 in steps.txt). Manual count checks used instead. |
| 5. Size the change for Finance | Done. See `qc/2026_winter_m1_r_comparison.csv`. |
| 6. `alter_final_tables.py` (load into `Area_Rates_PID_AAN`) | DONE 2026-12-11 10:01 to 10:03 on QA only (`qa_RW_sdeadm.sde` and `\\msfs06\GISApp\QA\Data\FileGDBs\web_RO.gdb`), exit code 0. Post-load SQL check PASSED 2026-12-11. |
| Spot checks (QA `web_RO.gdb` table and published service) | Passed 2026-12-11 (table) and 2026-12-15 (secured QA service via Portal). |
| Emails to Josh (2) | Authenticator reply SENT 2026-12-15. QA status email ready, not sent yet. |
| Finance test from QA | Dec 18 evening (Josh). |
| Prod promotion | After Finance signs off. Method to confirm (see Next steps, item 6). |

## Next steps

In order. Each says what triggers it and what done looks like.

1. **Restore the local `area_rates.ini` feature list.** All features except `LND_area_rate_transit` are still
   commented out with `;` from the transit-only run. Remove the `;` from the other 8 lines. Done when the
   `[AreaRates]` list matches the repo copy (keep the local `[Parcels] export_path`).
2. **Send the QA status email to Josh** (`EMAIL_DRAFTS.md`, "Winter 2026 area rates, QA status"). Ready now.
   Reply on the "RE: Assessment Roll" thread, cc Kevin Berrigan and Tristan Marvin. It asks Josh to confirm the
   22 private roads drop-offs. Done when sent; mark it sent in `EMAIL_DRAFTS.md`.
3. **"GIS Authenticator Ticket" reply: SENT 2026-12-15** (`EMAIL_DRAFTS.md`). It also told Josh QA data is live
   and ready to pull. Still open: Gravity or Josh confirming the QA and Live TRM test calls work; follow up if
   nothing comes back before Dec 18. Live moving to the token waits for Prod externalization (after the Trimble
   Unity check), not for this load.
4. **Before any further load, copy the updated repo scripts to T:.** The T: copy of `alter_final_tables.py`
   does not yet have the automatic dated backup (cc864be). Copy it over before the Prod load.
5. **Dec 18 evening: Josh's test from QA.** Be reachable that evening. If he reports wrong codes, check the
   PID in the QA `web_RO.gdb` table first, then the source `*_FINAL_SAP` table.
   If Josh says any of the 22 private roads PIDs should keep their code, the overlay will not give it to them
   (they are outside or slivers), so decide with him how to handle it (for example a manual row, or a
   boundary edit by the boundary owner) before Prod.
6. **After Finance signs off: promote to Prod.** steps.txt says "promote to Prod the same way", but
   `alter_final_tables.py` loads from the `*_FINAL_SAP` tables **in the workspace it points at**. Pointed at
   `PROD_SDE`, it would load Prod's own `*_FINAL_SAP` tables, which were not built this run. Confirm the
   method before running anything against Prod (for example build the finals in Prod, or copy the QA
   `Area_Rates_PID_AAN` to Prod and the Prod `web_RO.gdb`). July 2026 timings suggest Prod was loaded within
   minutes of QA, so check how that was done. Then run the same post-load checks against Prod p21.
7. **After Prod is done: clean up and close out.** Drop the QA leftovers listed under "Optional / later",
   record Prod counts here, and update `steps.txt` with the confirmed Prod promotion method.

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
| Transit M060, PIDs (`AR_TRANSIT_FINAL_SAP`) | 105,675 | 105,776 | +101 |
| Transit M060, AANs | 104,754 | 104,851 | +97 |
| Transit M060, rows | 105,787 | 105,880 | +93 (+0.09%) |

- The July 2026 commercial and private roads results were (inferred from table dates) built from
  2023 `SAP_*` inputs. This run corrects that.
- Private roads: 22 PIDs drop off R120 (6), R140 (8) and R180 (8). All are still on the roll. They are
  slivers (under 2% inside) or no longer touch the boundary. Boundaries were last dated 2014 to 2019, so
  this is most likely parcel fabric change since 2023. Listed in the Finance email for confirmation.
- R060 and R200 gains are new subdivision lots (41523xxx, 4148xxxx and 4150xxxx PIDs).
- R060 and R200 gains check (QA, 2026-12-11): PIDs coded R060 or R200 in `Area_Rates_PID_AAN` but not in
  `Area_Rates_PID_AAN_July2026_bak` with the same code. R060: 7 PIDs (41523044, 41523051, 41523069, 41523077,
  41523085, 41523093, 41523119). R200: 27 PIDs (4148xxxx and 4150xxxx series, plus 40794372, 41469453 and
  41550351). Spot check PASSED: 41523044 is a new lot (`LND_parcel_polygon` SDATE 2026-12-02, source LIC-PROPMAP,
  19,398.9 m²) inside the R060 polygon (River Bend Rd & River Court Homeowners Association), and the QA
  `web_RO.gdb` table returns M140, R060, M030 for it.
  Optional check on 40794372 (an older-series PID among the R200 gains): DONE 2026-12-11, no issue. It is an
  existing PID whose parcel was reshaped (`LND_parcel_polygon` SDATE 2026-12-02, LIC-PROPMAP, 20,269.6 m²), sits
  fully inside the R200 polygon (Shag End Lot Owners Association) alongside neighbouring R200 lots, has a new
  AAN 11149847, and the QA `web_RO.gdb` table returns A090, M140, R200, M030. A legitimate gain.

## Fixes made this run (all on main or the working branch)

- `private_roads()` single-pass split had dropped each parcel's outside-area rows, so slivers were
  assigned codes (959 to 1,378 PIDs). Fixed in 51cfac9: per-code tables carry a NULL-code row for the
  rest of the parcel, so the SQL's largest-area rule applies again.
- Commercial step 1 SQL now treats empty-string codes as blank. This removed 22 PIDs / 33 AANs with a
  blank ARCODE (mostly 45 and 60 prefix parcels, largely outside HRM).
- `private_roads()` deletes each `SAP_PrivRd_{code}` before export and names the table if it is locked (570a6f5).
- Transit selection by `DESCRIP` from the `[Transit]` ini section; parcel snapshot never silently re-exported.
- SQL inputs renamed to match what `area_rates.py` writes (`SAP_commercial`, `SAP_PrivRd_{code}`).

## Completed steps (detail, 2026-12-09 to 2026-12-11)

0. **Blank-code check: DONE 2026-12-10.** All 8 built `AR_*_FINAL_SAP` tables have 0 blank-code rows.
   `Run_Taxdes.sql`, `Run_ActiveTrans.sql`, `Run_Stormwater.sql` and `ar_Transit1_pid_SAP.sql` had the same
   NULL-only test that let blanks into commercial; fixed in the repo for future runs, no rerun needed now.
   (`SQL/ComFacServ` is the ComFac area rate, not commercial; it already deletes blank codes.)
1. **Transit boundary: DONE in Prod and QA (Tristan, 2026-12-11, 9:26 AM).**
   - 2026-12-10: Prod RW (`ms-gis-sql-p21`) Default had OBJECTID 825, DESCRIP `2026 Local Transit`, SDATE 2026-12-10,
     353,433,767 m² (same as the July boundary), in `_evw` only (not yet compressed to base).
   - 2026-12-10 afternoon: Tristan saw a slight misalignment between the new LTAR boundary and last year's
     properties. On 2026-12-11 he found the new boundary matches the current `LND_parcels` (the parcels had
     changed), so it is fine for the overlay. He reloaded the new boundary and posted it to Prod and QA.
   - Checked 2026-12-11 (query below): QA q21 has one row, OBJECTID 838, `[2026 Local Transit]`, SDATE 2026-12-11,
     353,433,767.078 m². Prod p21 still shows OBJECTID 825, SDATE 2026-12-10, with the same area to the
     millimetre. Shape fingerprints also match exactly on both servers: 408,421 points, perimeter
     1,479,301.067 m, envelope min (25544753.9269, 4928324.494), centroid X 25571961.3168. **QA 838 and Prod 825 are
     the same shape.** Most likely Tristan posted Prod on Dec 10 and QA on Dec 11. No Prod follow-up needed.
2. **Do NOT run `update_non_prod_poly_data.py`** for this. Tristan is posting to QA directly, and rerunning the
   copy would also refresh the QA LINNS tables and parcel layer, so transit would be built from different
   roll links than the other 8 area rates. Tristan has posted to QA, so this fallback is no longer needed.
   QA boundary confirmed 2026-12-11 (one row, OBJECTID 838). To recheck on QA q21 before running:

   ```sql
   USE [GISRW01];

   SELECT OBJECTID, '[' + DESCRIP + ']' AS descrip, SDATE, SHAPE.STArea() AS area_m2
   FROM SDEADM.LND_area_rate_transit_evw
   WHERE DESCRIP LIKE '%2026%';
   ```
3. **Transit only run: DONE 2026-12-11 (09:48 to 09:50)** against QA (`qa_RW_sdeadm.sde`). Log: "Using previously exported
   parcels: ...scratch.gdb\Parcel_20261209" (same snapshot as the other 8), only `LND_area_rate_transit` processed (1/1),
   "Selected 1 '2026 Local Transit' boundary feature(s)", output exported to QA `SAP_transit`. Row count of
   `SAP_transit` is pending. **Still to do: restore the feature list in the local `area_rates.ini`** (see Next steps, item 1).
4. **`Run_Transit.sql`: DONE 2026-12-11 09:54** on q21 `GISRW01`, "Completed successfully." Messages tab counts:
   `AR_TRANSIT_pid_SAP` 98,542 PIDs; `AR_TRANSIT_AAN_SAP` 98,630 rows, 6,632 blank-AAN/blank-code rows deleted,
   leaving 91,998; condo common parcels 14,318 rows, 436 deleted, leaving 13,882 condo AAN rows;
   `AR_TRANSIT_FINAL_SAP` = 91,998 + 13,882 = 105,880 rows vs July M060 105,787 (+93, +0.09%).
   **Comparison query: DONE 2026-12-11.** `AR_TRANSIT_FINAL_SAP` M060: 105,776 PIDs, 104,851 AANs, 105,880 rows.
   July M060: 105,675 PIDs, 104,754 AANs, 105,787 rows. Change +101 PIDs, +97 AANs, +93 rows. Only M060 is
   present and there are no blank `ARCODE` rows. 6,315 PIDs in `AR_TRANSIT_pid_SAP` have no account row and are
   not condo common parcels (likely roads, parks, water lots and other unassessed land; the script removes
   these every run). **Pair check vs July M060: DONE 2026-12-11.** 218 PID-AAN pairs in Winter only (added), 126 in July only
   (dropped), net +92, consistent with the +93 row change. Transit is reviewed and ready to load.
   Query used (July M060 had 105,787 rows):

   ```sql
   USE [GISRW01];

   SELECT ARCODE, COUNT(DISTINCT PID) AS pids, COUNT(DISTINCT ACCTNO) AS aans, COUNT(*) AS row_count
   FROM SDEADM.AR_TRANSIT_FINAL_SAP
   GROUP BY ARCODE
   UNION ALL
   SELECT 'JULY ' + AREARATE_CODE, COUNT(DISTINCT PID), COUNT(DISTINCT AAN), COUNT(*)
   FROM SDEADM.Area_Rates_PID_AAN  -- after the load, use SDEADM.Area_Rates_PID_AAN_July2026_bak for July
   WHERE AREARATE_CODE = 'M060'
   GROUP BY AREARATE_CODE;
   ```
5. **Load.** Pre-load steps: **both DONE 2026-12-11** (QA q21).
   - (a) **Backup of the QA July table: DONE.** `SDEADM.Area_Rates_PID_AAN_July2026_bak`, 724,558 rows (the July 2026
     table). The script truncates `Area_Rates_PID_AAN`, so after the load the July baseline for all comparisons
     is this `_bak` table. Statement used:

     ```sql
     USE [GISRW01];

     SELECT * INTO SDEADM.Area_Rates_PID_AAN_July2026_bak FROM SDEADM.Area_Rates_PID_AAN;
     ```

   - (b) **`*_FINAL_SAP` tables in QA listed: DONE.** The script loads every `*_FINAL_SAP` table except its skip list.
     Will be loaded (9): AR_ACTIVE_TRANS 706, AR_BID 7,611, AR_COM_FAC_SERV 35,152, AR_COM_NEW 171,192,
     AR_FIRE 107,790, AR_PrivRd 969, AR_STORMWATER 129,956, AR_taxdes 171,196, AR_TRANSIT 105,880.
     Expected total in `Area_Rates_PID_AAN`: **730,452 rows** (July 724,558, +5,894).
     Skipped by the skip list (5): AR_FIRE_REDUCED_RATE 399, AR_FIRE_WORSHIP_EXPT 250, AR_REGTRANS 153,053,
     AR_taxdes_MAX 168,727, AR_taxdes_Pre 171,225. No stray tables.

   **Script change (cc864be):** `alter_final_tables.py` now copies `Area_Rates_PID_AAN` to a dated table
   `Area_Rates_PID_AAN_bak_YYYYMMDD` before truncating, checks the row count matches (errors and does not truncate
   if not), and keeps an existing same-day backup on a rerun. The local T:
   copy of `alter_final_tables.py` does not have this change until it is copied from the repo. This season's
   load ran from the T: copy without it, so no dated backup was made: only the manual
   `Area_Rates_PID_AAN_July2026_bak` (724,558 rows) exists and is the July baseline.

   **Load: DONE 2026-12-11 10:01 to 10:03** on QA only (`qa_RW_sdeadm.sde` and
   `\\msfs06\GISApp\QA\Data\FileGDBs\web_RO.gdb`), exit code 0. All 9 expected tables imported (BID,
   COM_FAC_SERV, COM_NEW, FIRE, PRIVRD, STORMWATER, TAXDES, TRANSIT, ACTIVE_TRANS). The QA `web_RO.gdb`
   `Area_Rates_PID_AAN` table got 730,452 rows appended, matching the expected total; no lock problem.
   **Post-load SQL check: PASSED 2026-12-11** (QA q21). `Area_Rates_PID_AAN` total 730,452 rows, 0 blank codes,
   TAXYEAR 2026 to 2026. Per-group sums reconcile exactly with the `*_FINAL_SAP` tables: ComFac A000 to A210
   35,152; Active Transportation A220 706; BID B000 to B080 7,611; Tax designation M010 109,053 + M020 9,292 +
   M030 52,851 = 171,196; Fire M050 107,790; Transit M060 105,880; Stormwater M090 129,956; Commercial M100 367 +
   M110 1,075 + M120 100,513 + M130 16,415 + M140 52,822 = 171,192; Private roads R000 to R210 (22 codes) 969.
6. **Spot checks: DONE 2026-12-11, PASSED.** In the QA `web_RO.gdb` `Area_Rates_PID_AAN` table (the table the QA
   service reads): PID 40056350 returns M140, M090, M030 and no longer R180 (one of the 22 private roads
   drop-offs). PID 00002162, inside the 2026 Local Transit boundary, returns B000, M120, M050, M090, M010, M060
   (M060 present). These were table checks in Pro.
   **Published service check: PASSED 2026-12-15.** Signed in to QA Portal in Pro, added the Portal item
   "Area Rate Overlay Results secure" (`Area_Rate_Overlay_Results` table): 730,452 rows, Updated Date
   2026-12-11, and PID 41523044 returns M140, R060, M030. So the secured QA service is serving the Winter data.
   (The QA REST HTML pages return "Services Directory disabled" (403); use `f=pjson` or Pro instead.)
   **Both QA services confirmed 2026-12-15** (added in Pro while signed in to QA Portal): the original
   `https://gis-web-int-qa.halifax.ca/hrm/rest/services/Area_Rates/Area_Rate_Overlay_Result` (Portal item "Area
   Rate Overlay Results", map image layer, item modified 2025-04-24), which is the one TRM calls, and the separate
   test service `.../host/rest/services/Area_Rate_Overlay_Result_secure` (item "Area Rate Overlay Results secure",
   2026-07-22) set up for token testing. Both return 730,452 rows with Updated Date 2026-12-11, so both read the
   Winter data. A fresh test call from QA TRM should work with no changes.

## Finance connectivity check (Josh, "GIS Authenticator Ticket", 2026-12-10)

Josh asked for the "GIS authenticator" to be turned on, with connectivity verified from QA and Live TRM to
GIS before the roll load (cc Gravity IT, Rob Farmer, Abiola Osibanjo, Sanjeev Sharma).

Background, from the "RE: Externalization - SAP update" email thread (Aug 25 to Nov 19, 2026; Jill Landry,
Lucie Kendell, Rob Farmer, Sanjeev Sharma, Alex):
- The externalization project changed the GIS area rate service SAP uses from public to organization (secured).
  Gravity IT (Adrian) added token authentication on the SAP side. The URL TRM calls did not change:
  `/hrm/rest/services/Area_Rates/Area_Rate_Overlay_Result/MapServer/1/query?where=AAN IN (...)&outFields=AAN,AREARATE_CODE,TAXYEAR,PID,UPDATED&f=json`.
- In QA, a separate secured test service was set up first; then Mike Potter secured the original QA service.
  On 2026-09-28 Sanjeev retrieved all 5 rates from QA with the token, with no further SAP change.
- The SAP changes ("transports") stayed in SAP QA (SQ1). Sanjeev asked twice (Oct 14, Nov 10) whether to move
  them to Production or back them out. On 2026-11-19 Lucie replied that no more testing was needed and a plan
  for production would come in early December.

So "turning on the authenticator" in Live means moving Gravity's transports to SAP Production, in step with
securing the Prod GIS service. That is a coordinated change, not something GIS can switch on alone.
**Prod status (Peter Miles, Teams, 2026-12-15):** Prod is not externalized yet. The rules are in place for
QA but will be confirmed against Trimble Unity (needed for the Cityworks move to the cloud) before moving to
Prod. He hopes Prod will be externalized by February to March 2027. Alex confirmed 2026-12-15 that the Prod service is still public, so Live TRM should
keep working as today. The reply was sent
2026-12-15 (see Next steps, item 3).

## Optional / later

- **Heads-up for the Summer 2027 run:** if Prod is externalized by then (hoped for February to March 2027),
  the Prod overlay service will be secured and Live TRM will need Gravity's token changes moved to SAP
  Production. Confirm both are done before the Summer load, and test a Live TRM call.

- Spot check in Pro that 41252198 (R140) sits outside its private road polygon (40056350 checked 2026-12-11).
- After sign-off, drop leftover QA tables: `SAP_PrivRd_*_compare`, `SAP_COMFAC_NEW`.
- After Finance signs off, drop the QA backup `SDEADM.Area_Rates_PID_AAN_July2026_bak` (keep it until then: it is the July baseline).
- `qc_sql_tables.py` is missing from the repo (steps.txt open item 7).
- Prod check from `known_issues.md` section 5: confirm on p21 `GISRW01` whether Prod also has the 2023
  `SAP_COMFAC_NEW` and `SAP_PRIVRD_Rxxx` tables (affects only the explanation, not this run).

## Detailed run log

Moved from `steps.txt` on 2026-12-11 (steps.txt now holds only the general workflow).

```text
2026 Winter run (QA, started 2026-12-09)
    Finance wants to call GIS from QA on the evening of 18 December 2026 (interim tax bill).
    Parcels: Winter snapshot uses December parcels. The Winter run does not wait for the PVSC roll.
    1. update_non_prod_poly_data.py - DONE 2026-12-09 (all succeeded)
        - Copies Prod into QA: LINNS_PIDRELATE, LINNS_PIDAANTAX, all area rate boundaries, SDEADM.LND_parcel_polygon
        - LINNS_PIDRELATE 235,074; LINNS_PIDAANTAX 206,963
        - bid 9; ComFac_Serv 20; transit 6; active_trans 1; fire_protection 1; ADM_tax_designation 5;
          commercial 5; stormwater 1
        - Priv_Road 24 (22 codes R000 to R210, R140 has 2 polygons)
        - LND_parcel_polygon 188,028
        - Note: the whole LND_area_rate_transit table is copied. The year in get_default_features() is not
          applied as a filter. area_rates.py selects the transit boundary using the [Transit] section of
          area_rates.ini (see step 2) and stops with a ValueError if no boundary matches.
    2. area_rates.py - DONE for 9 of 9 (transit run 2026-12-11). See CURRENT_STATUS.md for the live next steps.
        - First run of the season: log line "Exporting dated parcel snapshot"
        - Later runs: log line "Using previously exported parcels" (never re-export mid-season)
        - If the recorded snapshot is missing, get_parcels() raises FileNotFoundError
        - First run 2026-12-09: exported Parcel_20261209 once and recorded it. Built 8 of 9 SAP tables in QA
          (tax designation, ComFac, private roads R000 to R210, active trans, BID, commercial, fire, stormwater).
        - It stopped at transit with ValueError: no "2026 Local Transit" boundary existed in Prod or QA.
          Fix: new [Transit] section in area_rates.ini (source = layer to select from, blank means the SDE
          LND_area_rate_transit; descrip = exact DESCRIP, blank means "{current year} Local Transit").
          Copy only that section into the local ini on T:, never the whole file (keeps export_path).
        - Private roads rerun 2026-12-09 19:04 to 19:12 after the sliver fix (51cfac9): reused Parcel_20261209,
          per-code majority counts logged, 969 PIDs vs 959 baseline.
        - Transit: Tristan posted "2026 Local Transit" to Prod RW on 2026-12-10 (OBJECTID 825, SDATE
          2026-12-10, 353,433,767 m2, same as the July boundary). Reloaded and posted to Prod and QA by 2026-12-11
          (QA OBJECTID 838, Prod 825, identical shape).
          Do NOT rerun update_non_prod_poly_data.py for it (it would refresh QA LINNS and parcels mid-season).
          Transit-only run DONE 2026-12-11 09:48 to 09:50 (QA, only LND_area_rate_transit uncommented):
          reused Parcel_20261209, "Selected 1 '2026 Local Transit' boundary feature(s)", exported to QA SAP_transit.
          Next: restore the local ini feature list.
    3. SQL (prepare_sql_scripts.py, SEASON = "Winter", then Run_xxx.sql on QA q21 GISRW01) - DONE for 9 of 9
        - Commercial and private roads rerun 2026-12-10 after the fixes; blank-code check on all 8 finals = 0.
        - Run_Transit.sql DONE 2026-12-11 09:54 (see CURRENT_STATUS.md for row counts). Comparison query DONE (see CURRENT_STATUS.md); pair check DONE (218 added, 126 dropped, net +92).
        - Servers: QA ms-gis-sql-q21 (GISRW01). Prod RW ms-gis-sql-p21 (GISRW01). Prod RO ms-gis-sql-p22 (GISRO01).
          Check which server SSMS is connected to before running USE [GISRW01];.
    4. qc_sql_tables.py - NOT IN REPO (open item 7). Manual count and blank-code queries used instead
       (see CURRENT_STATUS.md).
    5. Size the gap for Finance - DONE. qc/2026_winter_baseline_m1_r_counts.csv and
       qc/2026_winter_m1_r_comparison.csv. Commercial +4,737 PIDs, private roads +10 PIDs
       (22 dropped from R120/R140/R180, listed in EMAIL_DRAFTS.md for Finance to confirm).
    6. alter_final_tables.py - DONE 2026-12-11 10:01 to 10:03 (QA only, TAXYEAR stays 2026). Post-load SQL check PASSED.
       Pending: check the QA Area_Rate_Overlay_Result service and send the email to Josh (EMAIL_DRAFTS.md).

    Open items:
    6. RESOLVED (commit 89be3ae): two SQL inputs did not match what area_rates.py writes.
        - Commercial_NEW/Run_ComFacServ.sql and ar_ComFacServ1_pid_SAP.sql now read [SDEADM].[SAP_commercial]
          (was SAP_ComFac_new).
        - private_roads() now writes SAP_PrivRd_{code} (was SAP_PrivRd_{code}_compare), which Run_PrivRd.sql
          finds with LIKE 'SAP_PRIVRD_R___' and RIGHT(@tableName, 3). Rerun private roads in QA (see step 2).
    7. qc_sql_tables.py is listed above but is not in the repo.
    8. RESOLVED 2026-12-10: Tristan posted a 2026 Local Transit record to Prod RW (OBJECTID 825), matching
       the July boundary (353,433,767 m2 vs 353,433,764.97). The July run had used a 2026 record that only
       existed outside Prod and was wiped by the QA copy. Boundary confirmed in QA 2026-12-11 (see step 2).
    9. Stale SQL inputs (see known_issues.md section 6). Confirmed in QA: SAP_COMFAC_NEW and SAP_PRIVRD_R000
       to R210 are dated 2023-07-19. Every AR_*_FINAL_SAP that alter_final_tables.py loads was rebuilt
       2026-07-08 10:02 to 10:05 (AR_COM_NEW_FINAL_SAP 10:03:58, AR_PrivRd_FINAL_SAP 10:04:57) from those
       inputs. Area_Rates_PID_AAN in QA and Prod has UPDATED 2026-07-08 10:10:33, so Prod was very likely
       loaded from this QA run.
        - Inferred from matching timestamps: the published July 2026 commercial (M100 to M140) and private
          roads (R000 to R210) results came from July 2023 overlays. Parcels created since then inside those
          boundaries are likely missing, and boundary changes since then are not reflected.
        - AR_FIRE_REDUCED_RATE_FINAL_SAP and AR_FIRE_WORSHIP_EXPT_FINAL_SAP (2023-07-19) and
          AR_REGTRANS_FINAL_SAP (2024-07-11) are also old, but are in alter_final_tables.py's skip list,
          so they were not loaded.
        - Size the gap with step 5.
        - Lower priority: check Prod on GISRW01 (ms-gis-sql-p21, not GISRO01) with sys.tables create_date for
          SAP_COMFAC_NEW, SAP_PRIVRD_R___ and AR_%FINAL_SAP. The matching UPDATED timestamp already ties Prod
          to the QA run.
        - The private roads rerun overwrites the 2023 SAP_PRIVRD_Rxxx tables (SQL Server names are
          case-insensitive). SAP_COMFAC_NEW is no longer read and can be dropped once the season is signed off.
```
