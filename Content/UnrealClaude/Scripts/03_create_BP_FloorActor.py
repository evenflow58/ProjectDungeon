# @UnrealClaude Script
# @Name: Create_BP_FloorActor
# @Description: Creates BP_FloorActor with function stubs and event dispatcher.
#               Variable creation is manual (see Output Log after running).
# @Created: 2026-06-14
#
# Run Order: 3 of 5 (requires 01 and 02 to have been run first)
# Run from UE Editor: Tools > Execute Python Script

import unreal

PACKAGE_PATH = "/Game/Blueprints/Grid"
BP_NAME      = "BP_FloorActor"
FULL_PATH    = f"{PACKAGE_PATH}/{BP_NAME}"
STRUCT_PATH  = f"{PACKAGE_PATH}/FTileData"
ENUM_PATH    = f"{PACKAGE_PATH}/ETileType"

def create_bp_floor_actor():
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

    if not unreal.EditorAssetLibrary.does_asset_exist(STRUCT_PATH):
        unreal.log_error(f"[BP_FloorActor] FTileData not found at {STRUCT_PATH}. Run 02 first.")
        return
    if not unreal.EditorAssetLibrary.does_asset_exist(ENUM_PATH):
        unreal.log_error(f"[BP_FloorActor] ETileType not found at {ENUM_PATH}. Run 01 first.")
        return

    # ── Create or load the Blueprint ─────────────────────────────────────────
    if unreal.EditorAssetLibrary.does_asset_exist(FULL_PATH):
        unreal.log_warning("[BP_FloorActor] Already exists — reloading.")
        bp = unreal.load_asset(FULL_PATH)
    else:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property('parent_class', unreal.Actor)
        bp = asset_tools.create_asset(BP_NAME, PACKAGE_PATH, unreal.Blueprint, factory)

    if not bp:
        unreal.log_error("[BP_FloorActor] Blueprint creation failed.")
        return

    # ── Function stubs ────────────────────────────────────────────────────────
    for fn_name in ["InitializeGrid", "GetTileAtXY", "SetTileState", "WorldToTile", "TileToWorld"]:
        unreal.BlueprintEditorLibrary.add_function_to_blueprint(bp, fn_name)

    # ── Event Dispatcher ──────────────────────────────────────────────────────
    unreal.BlueprintEditorLibrary.add_event_dispatcher_to_blueprint(bp, "OnTileStateChanged")

    # ── Compile and save ──────────────────────────────────────────────────────
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(FULL_PATH, only_if_is_dirty=False)

    unreal.log(f"[BP_FloorActor] Done — {FULL_PATH}")
    unreal.log("  Function stubs: InitializeGrid, GetTileAtXY, SetTileState, WorldToTile, TileToWorld")
    unreal.log("  Dispatcher:     OnTileStateChanged")
    unreal.log("")
    unreal.log("  MANUAL VARIABLES — open BP_FloorActor > My Blueprint > Variables > (+):")
    unreal.log("    FloorIndex      Integer         default 0")
    unreal.log("    GridWidth       Integer         default 32")
    unreal.log("    GridHeight      Integer         default 32")
    unreal.log("    TileSize        Float           default 200.0")
    unreal.log("    TileGrid        Array<FTileData>  (Instance Editable: off)")
    unreal.log("    bIsActiveFloor  Boolean         default false")
    unreal.log("")
    unreal.log("  For TileGrid: Add Variable > type 'FTileData' in the search > pick the struct >")
    unreal.log("  then click the single-pin icon next to the type and choose Array.")

create_bp_floor_actor()
