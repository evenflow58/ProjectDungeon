# @UnrealClaude Script
# @Name: Create_BP_DungeonGameMode
# @Description: Creates BP_DungeonGameMode with registry function stubs.
#               Variable creation is manual (see Output Log after running).
# @Created: 2026-06-14
#
# Run Order: 5 of 5 (requires 03 and 04 so the reference types exist)
# Run from UE Editor: Tools > Execute Python Script

import unreal

PACKAGE_PATH      = "/Game/Blueprints/GameFramework"
BP_NAME           = "BP_DungeonGameMode"
FULL_PATH         = f"{PACKAGE_PATH}/{BP_NAME}"
FLOOR_ACTOR_PATH  = "/Game/Blueprints/Grid/BP_FloorActor"
SIM_MANAGER_PATH  = "/Game/Blueprints/Simulation/BP_SimulationManager"

def create_bp_dungeon_game_mode():
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

    if not unreal.EditorAssetLibrary.does_asset_exist(FLOOR_ACTOR_PATH):
        unreal.log_error(f"[BP_DungeonGameMode] BP_FloorActor not found. Run 03 first.")
        return
    if not unreal.EditorAssetLibrary.does_asset_exist(SIM_MANAGER_PATH):
        unreal.log_error(f"[BP_DungeonGameMode] BP_SimulationManager not found. Run 04 first.")
        return

    # ── Create or load the Blueprint ─────────────────────────────────────────
    if unreal.EditorAssetLibrary.does_asset_exist(FULL_PATH):
        unreal.log_warning("[BP_DungeonGameMode] Already exists — reloading.")
        bp = unreal.load_asset(FULL_PATH)
    else:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property('parent_class', unreal.GameModeBase)
        bp = asset_tools.create_asset(BP_NAME, PACKAGE_PATH, unreal.Blueprint, factory)

    if not bp:
        unreal.log_error("[BP_DungeonGameMode] Blueprint creation failed.")
        return

    # ── Function stubs ────────────────────────────────────────────────────────
    for fn_name in ["GetSimulationManager", "GetActiveFloor", "RegisterFloor", "GetFloorByIndex"]:
        unreal.BlueprintEditorLibrary.add_function_to_blueprint(bp, fn_name)

    # ── Compile and save ──────────────────────────────────────────────────────
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(FULL_PATH, only_if_is_dirty=False)

    unreal.log(f"[BP_DungeonGameMode] Done — {FULL_PATH}")
    unreal.log("  Functions: GetSimulationManager, GetActiveFloor, RegisterFloor, GetFloorByIndex")
    unreal.log("")
    unreal.log("  MANUAL VARIABLES — open BP_DungeonGameMode > My Blueprint > Variables > (+):")
    unreal.log("    SimulationManagerRef  BP_SimulationManager (Object Reference)")
    unreal.log("    ActiveFloorRef        BP_FloorActor (Object Reference)")
    unreal.log("    RegisteredFloors      Array<BP_FloorActor Object Reference>")
    unreal.log("")
    unreal.log("  MANUAL BeginPlay boot sequence (Event Graph):")
    unreal.log("    1. SpawnActor(BP_SimulationManager, world origin)")
    unreal.log("       -> Cast to BP_SimulationManager -> Set SimulationManagerRef")
    unreal.log("    2. SpawnActor(BP_FloorActor, world origin)")
    unreal.log("       -> Cast to BP_FloorActor")
    unreal.log("       -> Set FloorIndex = 0")
    unreal.log("       -> Call InitializeGrid")
    unreal.log("       -> Add to Array (RegisteredFloors)")
    unreal.log("       -> Set ActiveFloorRef")
    unreal.log("    3. Get SimulationManagerRef -> Call StartSimulation")
    unreal.log("")
    unreal.log("  MANUAL function bodies:")
    unreal.log("    GetSimulationManager : Return SimulationManagerRef")
    unreal.log("    GetActiveFloor       : Return ActiveFloorRef")
    unreal.log("    RegisterFloor(FloorActor) : Add FloorActor to RegisteredFloors")
    unreal.log("    GetFloorByIndex(Index)    : For Each Loop over RegisteredFloors,")
    unreal.log("                               return element where FloorActor.FloorIndex == Index")

create_bp_dungeon_game_mode()
