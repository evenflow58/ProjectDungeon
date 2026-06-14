# @UnrealClaude Script
# @Name: Create_BP_DungeonGameMode
# @Description: Creates BP_DungeonGameMode with SimManager/Floor references, boot-sequence BeginPlay stub, and registry functions
# @Created: 2026-06-14
#
# Run Order: 5 of 5 (requires 03 and 04 so the reference types exist)
# Run from UE Editor: Tools > Execute Python Script, or paste into Output Log Python console.

import unreal

PACKAGE_PATH      = "/Game/Blueprints/GameFramework"
BP_NAME           = "BP_DungeonGameMode"
FULL_PATH         = f"{PACKAGE_PATH}/{BP_NAME}"
FLOOR_ACTOR_PATH  = "/Game/Blueprints/Grid/BP_FloorActor"
SIM_MANAGER_PATH  = "/Game/Blueprints/Simulation/BP_SimulationManager"

def make_pin(category, sub_obj=None, container=unreal.EPinContainerType.NONE):
    pt = unreal.EdGraphPinType()
    pt.pin_category = category
    if sub_obj is not None:
        pt.pin_sub_category_object = sub_obj
    pt.container_type = container
    return pt

def create_bp_dungeon_game_mode():
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

    # Load reference types — they must exist first
    floor_actor_bp  = unreal.load_asset(FLOOR_ACTOR_PATH)
    sim_manager_bp  = unreal.load_asset(SIM_MANAGER_PATH)

    if not floor_actor_bp:
        unreal.log_error(f"[BP_DungeonGameMode] BP_FloorActor not found at {FLOOR_ACTOR_PATH}. Run 03 first.")
        return
    if not sim_manager_bp:
        unreal.log_error(f"[BP_DungeonGameMode] BP_SimulationManager not found at {SIM_MANAGER_PATH}. Run 04 first.")
        return

    floor_actor_class   = floor_actor_bp.generated_class()
    sim_manager_class   = sim_manager_bp.generated_class()

    # ── Create or load the Blueprint ─────────────────────────────────────────
    if unreal.EditorAssetLibrary.does_asset_exist(FULL_PATH):
        unreal.log_warning(f"[BP_DungeonGameMode] Already exists — re-loading.")
        bp = unreal.load_asset(FULL_PATH)
    else:
        factory = unreal.BlueprintFactory()
        factory.parent_class = unreal.GameModeBase
        bp = asset_tools.create_asset(BP_NAME, PACKAGE_PATH, unreal.Blueprint, factory)

    if not bp:
        unreal.log_error("[BP_DungeonGameMode] Blueprint creation failed.")
        return

    # ── Member Variables ──────────────────────────────────────────────────────

    # SimulationManagerRef : BP_SimulationManager object reference
    sim_pin = make_pin("object", sim_manager_class)
    unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(
        bp, "SimulationManagerRef", sim_pin
    )

    # ActiveFloorRef : BP_FloorActor object reference
    floor_pin = make_pin("object", floor_actor_class)
    unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(
        bp, "ActiveFloorRef", floor_pin
    )

    # RegisteredFloors : TArray<BP_FloorActor object reference>
    floor_array_pin = make_pin("object", floor_actor_class, unreal.EPinContainerType.ARRAY)
    unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(
        bp, "RegisteredFloors", floor_array_pin
    )

    # ── Function Stubs ────────────────────────────────────────────────────────
    functions = [
        "GetSimulationManager",  # Returns SimulationManagerRef
        "GetActiveFloor",        # Returns ActiveFloorRef
        "RegisterFloor",         # Adds BP_FloorActor to RegisteredFloors
        "GetFloorByIndex",       # Searches RegisteredFloors for matching FloorIndex
    ]
    for fn_name in functions:
        unreal.BlueprintEditorLibrary.add_function_to_blueprint(bp, fn_name)

    # ── Compile and save ──────────────────────────────────────────────────────
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(FULL_PATH, only_if_is_dirty=False)

    unreal.log(f"[BP_DungeonGameMode] Created/updated at {FULL_PATH}")
    unreal.log("  Variables: SimulationManagerRef, ActiveFloorRef, RegisteredFloors")
    unreal.log("  Functions: GetSimulationManager, GetActiveFloor, RegisterFloor, GetFloorByIndex")
    unreal.log("")
    unreal.log("  MANUAL STEPS after opening the Blueprint:")
    unreal.log("    1. In BeginPlay, implement the boot sequence (3 ordered steps):")
    unreal.log("       a. SpawnActor(BP_SimulationManager, world origin) -> store in SimulationManagerRef")
    unreal.log("       b. SpawnActor(BP_FloorActor, world origin) -> set FloorIndex=0, call InitializeGrid,")
    unreal.log("          Add To Array (RegisteredFloors), store in ActiveFloorRef")
    unreal.log("       c. SimulationManagerRef -> StartSimulation()")
    unreal.log("    2. Implement GetSimulationManager: Return SimulationManagerRef")
    unreal.log("    3. Implement GetActiveFloor: Return ActiveFloorRef")
    unreal.log("    4. Implement RegisterFloor(FloorActor): Add FloorActor to RegisteredFloors")
    unreal.log("    5. Implement GetFloorByIndex(Index): For Each Loop over RegisteredFloors,")
    unreal.log("       return element where FloorActor.FloorIndex == Index")

create_bp_dungeon_game_mode()
