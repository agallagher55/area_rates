"""
    Models
    SQL
    QA

    ADVANCED USER LICENSE NEEDED

    BID: LND_area_rate_bid
    Commercial: SDEADM.LND_area_rate_ComFac_Serv
    Regional Transit: SDEADM.LND_area_rate_reg_trans
    Transit: SDEADM.LND_area_rate_transit
    Active Transportation: SDEADM.LND_area_rate_active_trans
    Tax Designation: SDEADM.ADM_finance_boundaries/SDEADM.ADM_tax_designation

    Fire Protection: SDEADM.LND_area_rate_fire_protection --> Done differently
    Private Roads: SDEADM.LND_area_rate_Priv_Road --> Done differently
"""

import arcpy
import os
import configparser
import logging

from datetime import datetime

from utils import create_fgdb

arcpy.env.overwriteOutput = True
arcpy.SetLogHistory(False)

logger = logging.getLogger(__name__)

logging.basicConfig(
    filename="area_rates.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# Create console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)

# Create formatter and add to handler
formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s')
console_handler.setFormatter(formatter)

# Add handler to the logger
logger.addHandler(console_handler)

SQL_SCRIPT_DIR = r"T:\work\giss\tools\Area_Rates"

PROD_SDE = r"E:\HRM\Scripts\SDE\SQL\Prod\prod_RW_sdeadm.sde"
PARCELS = os.path.join(PROD_SDE, "SDEADM.LND_parcels", "SDEADM.LND_parcel_polygon")

YEAR = datetime.now().year

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "area_rates.ini")

_config = configparser.RawConfigParser()
_config.read(CONFIG_PATH)

# Area rate feature names to process, read once from area_rates.ini.
AREA_RATE_FEATURES = sorted([
    line.strip()
    for line in _config.get("AreaRates", "features", fallback="").splitlines()
    if line.strip()
])

# Dated parcel snapshot recorded from a previous run, if any (see get_parcels()).
PARCEL_EXPORT_PATH = _config.get("Parcels", "export_path", fallback="").strip()

# Transit boundary for this season (see [Transit] in area_rates.ini).
# source: feature class to select the boundary from. Blank means the
#   LND_area_rate_transit layer in the SDE workspace being processed.
# descrip: exact DESCRIP value of the boundary to use. Blank means "{YEAR} Local Transit".
TRANSIT_SOURCE = _config.get("Transit", "source", fallback="").strip()
TRANSIT_DESCRIP = _config.get("Transit", "descrip", fallback="").strip() or f"{YEAR} Local Transit"


def save_parcel_export_path(export_path):
    """Record the dated parcel snapshot path in area_rates.ini so future runs reuse it."""

    global PARCEL_EXPORT_PATH

    config = configparser.RawConfigParser()
    config.read(CONFIG_PATH)

    if not config.has_section("Parcels"):
        config.add_section("Parcels")

    config.set("Parcels", "export_path", export_path)

    with open(CONFIG_PATH, "w") as config_file:
        config.write(config_file)

    PARCEL_EXPORT_PATH = export_path


def get_parcels(local_workspace):
    """
    Return the dated parcel snapshot used for this season's area rate process.

    The live parcel fabric (PARCELS) can be edited while this process runs across
    many area rate feature classes, and it can also be updated by the Province in
    the weeks after a season's run (see known_issues.md). To keep every SAP_{area_rate}
    table built from the exact same parcels, the parcel fabric is exported once to a
    dated feature class and that path is recorded in area_rates.ini. Every later run
    reuses the recorded snapshot instead of re-exporting from the live source.

    :param local_workspace: workspace to export the dated parcel snapshot into
    :return: path to the dated parcel snapshot feature class
    """

    if PARCEL_EXPORT_PATH:

        # A recorded snapshot must never be silently replaced with today's parcels:
        # every run in the season has to use the exact same parcels
        if not arcpy.Exists(PARCEL_EXPORT_PATH):
            raise FileNotFoundError(
                f"Recorded parcel snapshot not found: {PARCEL_EXPORT_PATH}. "
                f"Check the path is reachable (e.g. T: is mapped). Only clear export_path "
                f"in {CONFIG_PATH} if you intend to export new parcels."
            )

        logger.info(f"Using previously exported parcels: {PARCEL_EXPORT_PATH}")
        return PARCEL_EXPORT_PATH

    export_name = f"Parcel_{datetime.now():%Y%m%d}"

    logger.info(f"Exporting dated parcel snapshot '{export_name}' from {PARCELS}...")
    export_path = arcpy.conversion.FeatureClassToFeatureClass(
        in_features=PARCELS,
        out_path=local_workspace,
        out_name=export_name,
    )[0]

    save_parcel_export_path(export_path)
    logger.info(f"Recorded parcel snapshot path in {CONFIG_PATH}: {export_path}")

    return export_path


def boundary_parcels(area_rate_feature, local_workspace, sde, parcel_polygons):
    """
    - Replace the model used to create frequency table, SAP_{area rate}
        BID: LND_area_rate_bid
        Commercial: SDEADM.LND_area_rate_ComFac_Serv
        Regional Transit: SDEADM.LND_area_rate_reg_trans
        Transit: SDEADM.LND_area_rate_transit
        Tax Designation: SDEADM.ADM_finance_boundaries/SDEADM.ADM_tax_designation

        --> results from model match results from this function. (except tax_des includes PIDs without an Area Rate)

    - parcel_polygons should be the season's dated parcel snapshot from get_parcels(), not the live parcel fabric,
        so every area rate table is built from identical parcels.

    :param area_rate_feature:
    :param local_workspace: where the final feature will be stored
    :param parcel_polygons: dated parcel snapshot, from get_parcels()
    :return: SAP_{area rate} - feature table
    """

    area_rate_feature_name = arcpy.Describe(area_rate_feature).name.replace("SDEADM.", "")
    area_rate = area_rate_feature_name.replace("LND_area_rate_", "")

    final_feature = os.path.join(sde, f"SAP_{area_rate}")

    logger.info(f"Running PID Area Rate Summary on {area_rate_feature_name}...")

    logger.info(f"\tRunning Identity analysis...")
    identity_feature = arcpy.Identity_analysis(
        in_features=parcel_polygons,
        identity_features=area_rate_feature,
        out_feature_class=os.path.join(local_workspace, f"{area_rate_feature_name}_identity"),
        join_attributes="ALL",
        cluster_tolerance="",
        relationship="NO_RELATIONSHIPS"
    )[0]

    logger.info(f"\tExporting result of Frequency analysis to {final_feature}...")
    boundary_parcels_sde_feature = arcpy.Frequency_analysis(
        in_table=identity_feature,
        out_table=final_feature,
        frequency_fields=["PID", "AREARATE_CODE"],
        summary_fields=["SHAPE_area"]
    ).getOutput(0)

    return boundary_parcels_sde_feature


def private_roads(sde_workspace, output_workspace, parcel_polygons):
    """
    Run Identity/Frequency once against the whole LND_area_rate_Priv_Road feature
    class (all 22 Area Rate codes at once) - the same approach boundary_parcels()
    uses for every other area rate type - instead of re-running Identity against
    the entire parcel fabric once per code. Verified against the old per-code
    loop with compare_private_roads.py before switching over: identical PIDs were
    assigned to identical codes in every code, with only negligible floating-point
    noise in a handful of SHAPE_area sums (see known_issues.md).

    The combined Frequency result is split into the same per-code
    SAP_PrivRd_{code} tables Run_PrivRd.sql reads, without repeating the
    spatial overlay.

    Each per-code table must look like the old per-code Identity output: for
    every PID touching the code, one row with the area inside the code and one
    row (AREARATE_CODE NULL) with the rest of the parcel's area. Step 1 of the
    SQL keeps the largest row per PID and deletes NULL codes, so a parcel only
    gets the code when most of its area is inside it. Splitting with a plain
    "AREARATE_CODE = code" select dropped the outside rows, so every parcel
    touching a code polygon by even a sliver was assigned the code (2026
    Winter run, see known_issues.md).
    """
    logger.info(f"Private Roads Area Rate analysis...")

    sde_private_roads_ar_boundary = os.path.join(sde_workspace, "SDEADM.LND_area_rate_Priv_Road")

    with arcpy.EnvManager(workspace=r"C:\Workspace\Area_Rate_Overlay\Area_Rate.gdb"):

        logger.info("\tRunning Identity analysis (all Area Rate codes in a single pass)...")
        identity_feature = arcpy.Identity_analysis(
            in_features=parcel_polygons,
            identity_features=sde_private_roads_ar_boundary,
            out_feature_class=os.path.join(output_workspace, "PrivRd_Identity"),
            join_attributes="ALL",
            cluster_tolerance="",
            relationship="NO_RELATIONSHIPS"
        )[0]

        logger.info("\tRunning Frequency analysis (all Area Rate codes in a single pass)...")
        frequency_table = arcpy.analysis.Frequency(
            in_table=identity_feature,
            out_table=os.path.join(output_workspace, "PrivRd_Frequency"),
            frequency_fields=["PID", "AREARATE_CODE"],
            summary_fields=["SHAPE_area"]
        ).getOutput(0)

        # Total parcel area and area per code for every PID
        pid_total_area = {}
        code_pid_area = {}

        with arcpy.da.SearchCursor(frequency_table, ["PID", "AREARATE_CODE", "SHAPE_Area"]) as cursor:

            for pid, code, area in cursor:

                area = area or 0
                pid_total_area[pid] = pid_total_area.get(pid, 0) + area

                if code:
                    pid_areas = code_pid_area.setdefault(code, {})
                    pid_areas[pid] = pid_areas.get(pid, 0) + area

        pid_length = max(len(pid) for pid in pid_total_area if pid) if pid_total_area else 8

        for i in range(22):
            area_rate_code = f"R{str(i * 10).zfill(3)}"

            logger.info(f"\tSplitting out {area_rate_code}...")

            split_table = arcpy.management.CreateTable(
                out_path=output_workspace,
                out_name=f"PrivRd_{area_rate_code}"
            )[0]

            arcpy.management.AddField(split_table, "PID", "TEXT", field_length=max(pid_length, 8))
            arcpy.management.AddField(split_table, "AREARATE_CODE", "TEXT", field_length=6)
            arcpy.management.AddField(split_table, "SHAPE_Area", "DOUBLE")

            pid_areas = code_pid_area.get(area_rate_code, {})
            majority_count = 0

            with arcpy.da.InsertCursor(split_table, ["PID", "AREARATE_CODE", "SHAPE_Area"]) as cursor:

                for pid, code_area in pid_areas.items():

                    outside_area = pid_total_area[pid] - code_area
                    cursor.insertRow([pid, area_rate_code, code_area])

                    if outside_area > 0:
                        cursor.insertRow([pid, None, outside_area])

                    if code_area > outside_area:
                        majority_count += 1

            logger.info(
                f"\t\t{len(pid_areas)} PID(s) touch {area_rate_code}, "
                f"{majority_count} with most of their area inside it"
            )

            sde_table = os.path.join(sde_workspace, f"SAP_PrivRd_{area_rate_code}")

            # Delete first so a lock on the old table fails here with a clear message,
            # rather than as a generic "Cannot create output" from ExportTable
            if arcpy.Exists(sde_table):

                try:
                    arcpy.management.Delete(sde_table)

                except arcpy.ExecuteError:
                    logger.error(
                        f"Could not delete {sde_table}. It is probably locked: close any ArcGIS Pro "
                        f"map or SSMS session using it, then rerun."
                    )
                    raise

            arcpy.conversion.ExportTable(
                in_table=split_table,
                out_table=sde_table
            )


def archive_data(archive_folder, sde_workspace, parcel_polygons=None):
    logger.info("Archiving data...")

    # Create geodatabase
    archive_gdb = arcpy.CreateFileGDB_management(archive_folder, "final_features_archive.gdb")[0]

    with arcpy.EnvManager(workspace=sde_workspace):
        # all_tables = arcpy.ListTables()
        final_tables = arcpy.ListTables("*_FINAL_SAP")
        logger.info(final_tables)

        for table in final_tables:
            table_name = arcpy.Describe(table).baseName.split(".")[-1]

            logger.info(f"\tArchiving '{table_name}'...")
            arcpy.conversion.TableToTable(
                in_rows=table,
                out_path=archive_gdb,
                out_name=table_name
            )

    # Archive the dated parcel snapshot used during this process, so the
    # exact parcels behind these results stay alongside them permanently.
    if parcel_polygons:
        parcel_snapshot_name = arcpy.Describe(parcel_polygons).name
        logger.info(f"\tArchiving parcel snapshot '{parcel_snapshot_name}'...")
        arcpy.conversion.FeatureClassToFeatureClass(
            in_features=parcel_polygons,
            out_path=archive_gdb,
            out_name=parcel_snapshot_name,
        )


if __name__ == "__main__":

    area_rate_features = AREA_RATE_FEATURES

    local_workspace = create_fgdb(out_folder_path=os.getcwd())
    # local_workspace = r"T:\work\giss\monthly\202508aug\gallaga\area_rates\scratch.gdb"

    # Freeze the parcel fabric for this season. Exported once and recorded in
    # area_rates.ini; every later run of this script reuses that same dated snapshot.
    parcel_polygons = get_parcels(local_workspace)

    for sde_workspace in [
        r"E:\HRM\Scripts\SDE\SQL\qa_RW_sdeadm.sde",
        # r"E:\HRM\Scripts\SDE\SQL\Prod\prod_RW_sdeadm.sde"
    ]:
        logger.info(f"{datetime.now()}")

        logger.info(f"WORKSPACE: {sde_workspace}")

        num_area_rate_features = len(area_rate_features)

        with arcpy.EnvManager(workspace=sde_workspace):

            for count, feature in enumerate(area_rate_features, start=1):

                logger.info(f"{count}/{num_area_rate_features}) {feature}")

                feature_name = os.path.basename(feature)

                if feature_name == "LND_area_rate_Priv_Road":
                    private_roads(sde_workspace, local_workspace, parcel_polygons)

                    # private_roads() writes its own SAP_PrivRd_{code} tables, so skip the
                    # generic overlay below (it used to also build an unused SAP_Priv_Road)
                    continue

                elif feature_name == "LND_area_rate_transit":
                    transit_source = TRANSIT_SOURCE or feature_name

                    if TRANSIT_SOURCE and not arcpy.Exists(TRANSIT_SOURCE):
                        raise FileNotFoundError(
                            f"Transit source not found: {TRANSIT_SOURCE}. "
                            f"Check [Transit] source in {CONFIG_PATH}."
                        )

                    logger.info(f"\tTransit source: {transit_source}")
                    logger.info(f"\tTransit boundary: DESCRIP = '{TRANSIT_DESCRIP}'")

                    feature = arcpy.Select_analysis(
                        in_features=transit_source,
                        out_feature_class=os.path.join(local_workspace, feature_name),
                        where_clause=f"DESCRIP = '{TRANSIT_DESCRIP}'"
                    )[0]

                    transit_count = int(arcpy.management.GetCount(feature)[0])

                    if transit_count == 0:
                        raise ValueError(
                            f"No '{TRANSIT_DESCRIP}' boundary found in {transit_source}. "
                            f"Check [Transit] in {CONFIG_PATH}."
                        )

                    logger.info(f"\tSelected {transit_count} '{TRANSIT_DESCRIP}' boundary feature(s)")

                try:
                    # Create AR_XXX tables through overlay analysis
                    out_table = boundary_parcels(feature, local_workspace, sde_workspace, parcel_polygons)

                except arcpy.ExecuteError:
                    logger.error(arcpy.GetMessages(2))

        logger.info(f"{datetime.now()}")

    input(f"Run SQL scripts next.")
