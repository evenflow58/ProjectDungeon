# @UnrealClaude Script
# @Name: Create_BP_FloorActor
# @Description: Creates BP_FloorActor with all variables, empty function stubs, and event dispatcher
# @Created: 2026-06-14
#
# Run Order: 3 of 5 (requires 01 and 02 to have been run first)
# Run from UE Editor: Tools > Execute Python Script, or paste into Output Log Python console.
#
# After this script runs, open BP_FloorActor in the Blueprint editor and implement the
# function bodies as described in the Sprint 1 spec (see inline comments below).
# The node graph implementation is in 05_wire_BP_FloorActor_graphs.py.

import unreal

PACKAGE_PATH = "/Game/Blueprints/Grid"
BP_NAME      = "BP_FloorActor"
FULL_PATH    = f"{PACKAGE_PATH}/{BP_NAME}"
STRUCT_PATH  = f"{PACKAGE_PATH}/FTileData"
ENUM_PATH    = f"{PACKAGE_PATH}/ETileType"

def make_pin(category, sub_obj=None, container=unreal.EPinContainerType.NONE):
    pt = unreal.EdGraphPinType()
    pt.pin_category = category
    if sub_obj is not None:
        pt.pin_sub_category_object = sub_obj
    pt.container_type = container
    return pt

def create_bp_floor_actor():
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

    tile_data_struct = unreal.load_asset(STRUCT_PATH)
    tile_type_enum   = unreal.load_asset(ENUM_PATH)

    if not tile_data_struct:
        unreal.log_error(f"[BP_FloorActor] FTileData not found at {STRUCT_PATH}. Run 02 first.")
        return
    if not tile_type_enum:
        unreal.log_error(f"[BP_FloorActor] ETileType not found at {ENUM_PATH}. Run 01 first.")
        return

    # ── Create or load the Blueprint ─────────────────────────────────────────
    if unreal.EditorAssetLibrary.does_asset_exist(FULL_PATH):
        unreal.log_warning(f"[BP_FloorActor] Already exists — re-loading for variable update.")
        bp = unreal.load_asset(FULL_PATH)
    else:
        factory = unreal.BlueprintFactory()
        factory.parent_class = unreal.Actor
        bp = asset_tools.create_asset(BP_NAME, PACKAGE_PATH, unreal.Blueprint, factory)

    if not bp:
        unreal.log_error("[BP_FloorActor] Blueprint creation failed.")
        return

    # ── Add member variables ──────────────────────────────────────────────────
    # Uses FBlueprintEditorUtils::AddMemberVariable via the Python binding.
    # If a variable already exists, AddMemberVariable is a no-op (safe to re-run).

    unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(
        bp, "FloorIndex", make_pin("int")
    )
    unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(
        bp, "GridWidth", make_pin("int")
    )
    unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(
        bp, "GridHeight", make_pin("int")
    )
    # TileSize is a float. In UE5 the pin category is "real" with sub-category "float".
    float_pin = make_pin("real")
    float_pin.pin_sub_category = "float"
    unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(bp, "TileSize", float_pin)

    # TileGrid : TArray<FTileData>
    array_pin = make_pin("struct", tile_data_struct, unreal.EPinContainerType.ARRAY)
    unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(bp, "TileGrid", array_pin)

    unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(
        bp, "bIsActiveFloor", make_pin("bool")
    )

    # ── Add function stubs (empty graphs, entry node only) ────────────────────
    # These are the five functions specified in Sprint 1.
    # Full node graphs are wired in script 05.
    functions = [
        "InitializeGrid",
        "GetTileAtXY",
        "SetTileState",
        "WorldToTile",
        "TileToWorld",
    ]
    for fn_name in functions:
        # add_function_graph returns the existing graph if one already exists
        unreal.BlueprintEditorLibrary.add_function_to_blueprint(bp, fn_name)

    # ── Event Dispatcher: OnTileStateChanged ─────────────────────────────────
    # Python API for adding event dispatchers is via
    # FBlueprintEditorUtils::AddNewEventDispatcher which is exposed as
    # unreal.BlueprintEditorLibrary.add_event_dispatcher_to_blueprint in UE 5.3+.
    unreal.BlueprintEditorLibrary.add_event_dispatcher_to_blueprint(
        bp, "OnTileStateChanged"
    )

    # ── Compile and save ──────────────────────────────────────────────────────
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(FULL_PATH, only_if_is_dirty=False)

    unreal.log(f"[BP_FloorActor] Created/updated at {FULL_PATH}")
    unreal.log("  Variables: FloorIndex, GridWidth, GridHeight, TileSize, TileGrid, bIsActiveFloor")
    unreal.log("  Functions: InitializeGrid, GetTileAtXY, SetTileState, WorldToTile, TileToWorld")
    unreal.log("  Dispatcher: OnTileStateChanged")
    unreal.log("")
    unreal.log("  MANUAL STEP: Open BP_FloorActor and set variable defaults:")
    unreal.log("    FloorIndex = 0, GridWidth = 32, GridHeight = 32, TileSize = 200.0")
    unreal.log("  Then run 05_wire_BP_FloorActor_graphs.py to add function node graphs.")

create_bp_floor_actor()
