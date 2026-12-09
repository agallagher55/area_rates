# Known Issues

## 1. Missing AANs Due to Provincial Data Timing Gap

The area rate process relies on two datasets from the Province of Nova Scotia: the parcel fabric (property boundaries) and a few LINNS tables (including one which link PIDs to AANs). When properties are reconsolidated or subdivided, the updates to these datasets likely happen at different times — the LINNS tables are updated before the parcel boundaries.

This creates a timing gap. For example, PID 40194946 (AAN 05626617):

- In **December**, this PID had a valid AAN and existed in the parcel fabric, so it appeared in last year's report.
- By **January**, the LINNS table had already been updated — the old PID was disconnected from its AAN (`TAXCONFIRM` set to `F`) in preparation for a new PID (41556374). However, the parcel fabric still contained the old boundaries and did not yet include the new PID's geometry.

As a result, during this year's processing, the spatial query finds the old parcel but the PID-to-AAN join returns no match, so the AAN drops out of the report. The new PID that will carry this AAN forward doesn't have a parcel boundary yet, so it can't be picked up spatially either.

This is a transient issue — once the Province updates the parcel fabric to reflect the new boundaries, these AANs will reappear in subsequent reports under their new PIDs. Alternatively, we could take a snapshot of the LINNS tables and then wait a couple months before using the parcel fabric. In summary, this is a consequence of the two provincial datasets being out of sync during property reconsolidations.

**Note:** this is unrelated to the parcel snapshot described in Issue #3 below, and that snapshot doesn't fix it — if anything, it removes the self-healing described above. Before the snapshot existed, `boundary_parcels()` read the live parcel fabric on every run, so a later run in the same season would automatically pick up the Province's fabric update once it landed. Now that the parcel fabric is frozen for the season, a later run keeps reusing whatever was live at export time, even after the Province catches the fabric up — the fix only takes effect in the next season, when `export_path` is cleared and a fresh snapshot is exported (see Issue #3: mid-season re-export is not allowed).

### Visuals

- The current parcel fabric, updated in February, for the parcels of interest, are in dotted black lines.
- The parcel fabric, as it looked in January, is in red.
- The LINNS PID-AAN lookup table from December is on the left and from January is on the right.

<img width="1437" height="689" alt="image" src="https://github.com/user-attachments/assets/5f26381e-d1c1-47d1-be4b-e2857fd33065" />
<img width="745" height="547" alt="image" src="https://github.com/user-attachments/assets/dd102898-4530-4c2f-9801-f93025c08644" />

## 2. Overlapping Area Rate Boundary Polygons

One of the area rate boundary feature classes likely contains overlapping polygons. When a parcel falls within an overlap, the spatial overlay (Identity) assigns multiple area rate codes to the same PID. The SQL then selects only one of the rate codes (the record with the largest overlap area), which means the other valid rate code is silently dropped.

This can result in a property being assigned to the wrong area rate or missing from a rate it should belong to.

## 3. Parcel Fabric Is Frozen Per Season

Because the parcel fabric is live and can be edited by the Province at any time (see Issue #1 above), and because `area_rates.py` runs the same overlay analysis across many area rate feature classes over an extended period, using the live parcel fabric directly would risk each area rate table (`SAP_*`) being built against slightly different parcels.

To keep every table in a season's run built from an identical set of parcels:

- The first time `area_rates.py` runs for a season, it exports the live parcel fabric (`SDEADM.LND_parcels/SDEADM.LND_parcel_polygon`) once to a dated feature class (e.g. `Parcel_20260706`) in the run's local scratch geodatabase, via `get_parcels()`.
- The path to that dated export is recorded in `area_rates.ini` under `[Parcels] export_path`.
- Every subsequent run reads `export_path` from the config and reuses that exact snapshot instead of re-exporting from the live source, so results stay reproducible for the rest of the season.
- The dated snapshot is also copied into the run's final archive geodatabase (`archive_data()`), so the exact parcels behind a season's results are preserved alongside the final tables.

**Once per season only.** Parcels are exported once per season (Summer, Winter). At the start of a season, clear `export_path` in `area_rates.ini` (leave it blank). The first run of `area_rates.py` then exports that month's parcels (December parcels for the Winter run) and records the path. Every later run in the season reuses that snapshot and must never re-export. Clearing `export_path` mid-season to re-export is not allowed.

If `export_path` is set but the recorded snapshot can't be found, `get_parcels()` now raises `FileNotFoundError` instead of silently exporting new parcels. Fix the path or restore the snapshot. Do not clear `export_path` to get past the error.

The provincial parcel load (parcel fabric plus LINNS tables) arrives once a month, at the beginning of the month. The Winter run does not wait for the PVSC assessment roll (that is Finance's input).

This freeze is about consistency across a season's run — every `SAP_*` table is guaranteed to be built from the identical set of parcels. It does **not** address Issue #1's provincial timing gap, and it removes that issue's previous self-healing behavior within a season (see the note in Issue #1).

## 4. Tiny SHAPE_area Noise in Private Roads Results

`private_roads()` used to re-run `Identity_analysis` against the entire parcel fabric once per Area Rate code (22 times), which was slow. It now runs `Identity`/`Frequency` once against all 22 codes at once - the same approach `boundary_parcels()` uses for every other area rate type - then splits the combined result into the same per-code `SAP_PrivRd_{code}` tables (named `SAP_PrivRd_{code}_compare` before commit 89be3ae) using cheap `TableSelect` calls instead of repeating the spatial overlay.

This was verified with `compare_private_roads.py` against the old per-code loop: every PID was assigned to the identical set of Area Rate codes in both versions. A handful of PIDs showed `SHAPE_area` differences of a few hundredths of a unit (on areas ranging from ~1 to ~100,000+ units) and `FREQUENCY` (fragment count) differences of 1-2 extra rows for the same PID/code. Both are expected: running Identity against all 22 codes' boundaries at once introduces extra vertices at shared/adjacent code edges, splitting some parcels into more slivers than the old per-code version did - but `Frequency_analysis` still sums those slivers into the same total area per PID/code either way. Neither is a real discrepancy in the billed area.

## 5. QA-Only Boundary Edits Are Lost, and Transit History Is Not Recording

`update_non_prod_poly_data.py` empties the QA tables and refills them from Prod. Any QA-only boundary edit (for example a boundary added to QA for testing) is lost the next time it runs. Make boundary changes in Prod, or point `area_rates.py` at another copy with the `[Transit]` setting in `area_rates.ini`.

The geodatabase history for `LND_area_rate_transit` (`LND_area_rate_transit_H`) has not been recording since October 2023. QA and Prod are identical and stop there. It has no rows for the 2024 and 2025 records or for the QA delete/append on 2026-12-09, so it can't show where the 2026 transit boundary went.

## 6. Stale Inputs in Previous Seasons (Private Roads, Commercial)

Before commit 89be3ae, `Run_PrivRd.sql` only read tables named `SAP_PRIVRD_Rxxx`, and the Commercial_NEW SQL only read `SAP_ComFac_new`. `area_rates.py` wrote `SAP_PrivRd_{code}_compare` and `SAP_commercial`, so neither SQL input matched. **Confirmed in QA (queried in SSMS on 2026-12-09, ms-gis-sql-q21, GISRW01):** `SAP_COMFAC_NEW` and all 22 `SAP_PRIVRD_R000` to `SAP_PRIVRD_R210` tables have a `create_date` of 2023-07-19 (about 17:00 to 19:25). So in QA, the commercial and private roads SQL has been reading July 2023 overlay results since then. **Prod is not yet checked.** The first Prod query was run against GISRO01 (read-only), which returned 0 rows and proves nothing. Rerun it against GISRW01 on ms-gis-sql-p22 (`sys.tables`), and also list the `AR_%FINAL_SAP` create dates to see when the published results were last built. Tonight's private roads rerun overwrites the 2023 `SAP_PRIVRD_Rxxx` tables (SQL Server names are case-insensitive). `SAP_COMFAC_NEW` is no longer read and can be dropped once this season is signed off.

**Further evidence (SSMS 2026-12-09, QA):** every `AR_*_FINAL_SAP` table that `alter_final_tables.py` loads was rebuilt on 2026-07-08 between 10:02 and 10:05, including `AR_COM_NEW_FINAL_SAP` (10:03:58) and `AR_PrivRd_FINAL_SAP` (10:04:57). Their inputs, `SAP_COMFAC_NEW` and `SAP_PRIVRD_R000` to `R210`, are dated 2023-07-19. `Area_Rates_PID_AAN` in both QA and Prod has UPDATED 2026-07-08 10:10:33, five minutes later, so Prod was very likely loaded from this same QA run.

**Inferred conclusion (from matching timestamps, not directly confirmed):** the published July 2026 commercial (M100 to M140) and private roads (R000 to R210) results came from July 2023 overlays. Parcels created since then inside those boundaries are likely missing, and boundary changes since then are not reflected.

`AR_FIRE_REDUCED_RATE_FINAL_SAP` and `AR_FIRE_WORSHIP_EXPT_FINAL_SAP` (2023-07-19) and `AR_REGTRANS_FINAL_SAP` (2024-07-11) are also old, but they are in the `alter_final_tables.py` skip list, so they were not loaded.
