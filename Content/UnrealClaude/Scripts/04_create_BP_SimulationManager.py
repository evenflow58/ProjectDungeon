# @UnrealClaude Script
# @Name: Create_BP_SimulationManager
# @Description: Creates BP_SimulationManager with timer variables, 8 event dispatchers, and function stubs
# @Created: 2026-06-14
#
# Run Order: 4 of 5 (no hard dependencies, but run after 01-03 for cleanliness)
# Run from UE Editor: Tools > Execute Python Script, or paste into Output Log Python console.

import unreal

PACKAGE_PATH = "/Game/Blueprints/Simulation"
BP_NAME      = "BP_SimulationManager"
FULL_PATH    = f"{PACKAGE_PATH}/{BP_NAME}"

def make_pin(category, sub_obj=None, container=unreal.EPinContainerType.NONE):
    pt = unreal.EdGraphPinType()
    pt.pin_category = category
    if sub_obj is not None:
        pt.pin_sub_category_object = sub_obj
    pt.container_type = container
    return pt

def create_bp_simulation_manager():
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

    if unreal.EditorAssetLibrary.does_asset_exist(FULL_PATH):
        unreal.log_warning(f"[BP_SimulationManager] Already exists — re-loading.")
        bp = unreal.load_asset(FULL_PATH)
    else:
        factory = unreal.BlueprintFactory()
        factory.parent_class = unreal.Actor
        bp = asset_tools.create_asset(BP_NAME, PACKAGE_PATH, unreal.Blueprint, factory)

    if not bp:
        unreal.log_error("[BP_SimulationManager] Blueprint creation failed.")
        return

    # ── Member Variables ──────────────────────────────────────────────────────

    # SimulationInterval : float (default 0.1)
    float_pin = make_pin("real")
    float_pin.pin_sub_category = "float"
    unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(
        bp, "SimulationInterval", float_pin
    )

    # SimulationSpeed : float (default 1.0)
    unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(
        bp, "SimulationSpeed", float_pin
    )

    # bIsPaused : bool (default false)
    unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(
        bp, "bIsPaused", make_pin("bool")
    )

    # CurrentTick : int (starts at 0)
    unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(
        bp, "CurrentTick", make_pin("int")
    )

    # SimTimerHandle : FTimerHandle struct
    # FTimerHandle is a native UStruct registered under /Script/Engine.
    # Try the two known object paths; fall back to a manual-add warning.
    timer_handle_struct = None
    for obj_path in (
        "/Script/Engine.TimerHandle",
        "/Script/Engine.TimerHandleLibrary",   # not the struct but defensive
    ):
        candidate = unreal.find_object(None, obj_path)
        if candidate and isinstance(candidate, unreal.ScriptStruct):
            timer_handle_struct = candidate
            break

    if not timer_handle_struct:
        # TBaseStructure<FTimerHandle>::Get() equivalent in Python
        try:
            timer_handle_struct = unreal.TimerHandle.static_struct()
        except AttributeError:
            timer_handle_struct = None

    if timer_handle_struct:
        unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(
            bp, "SimTimerHandle", make_pin("struct", timer_handle_struct)
        )
    else:
        unreal.log_warning(
            "[BP_SimulationManager] Could not resolve FTimerHandle struct via Python API. "
            "Add 'SimTimerHandle' (type: Timer Handle) manually in the Blueprint editor."
        )

    # ── Eight Ordered Event Dispatchers ───────────────────────────────────────
    # Fired in this exact order each simulation tick by SimulationTick().
    dispatchers = [
        "OnSimTick_ResourceProduction",   # 1 - generators produce
        "OnSimTick_PowerNetwork",          # 2 - power BFS / overload check
        "OnSimTick_BuildingBehavior",      # 3 - traps fire, buffers transfer
        "OnSimTick_HeroPathfinding",       # 4 - path recomputes if stale
        "OnSimTick_HeroMovement",          # 5 - heroes advance along path
        "OnSimTick_CombatResolution",      # 6 - attack rolls, damage queued
        "OnSimTick_DamageApplication",     # 7 - queued damage applied to HP
        "OnSimTick_Cleanup",               # 8 - dead units, loot, UI flags
    ]
    for disp_name in dispatchers:
        unreal.BlueprintEditorLibrary.add_event_dispatcher_to_blueprint(bp, disp_name)

    # ── Function Stubs ────────────────────────────────────────────────────────
    functions = [
        "StartSimulation",    # Set timer at SimulationInterval/SimulationSpeed
        "SimulationTick",     # Timer callback: increment tick, fire 8 dispatchers in order
        "PauseSimulation",    # Set bIsPaused = true
        "ResumeSimulation",   # Set bIsPaused = false
        "SetSimulationSpeed", # Update SimulationSpeed, restart timer
        "StopSimulation",     # Clear timer handle
    ]
    for fn_name in functions:
        unreal.BlueprintEditorLibrary.add_function_to_blueprint(bp, fn_name)

    # ── Compile and save ──────────────────────────────────────────────────────
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(FULL_PATH, only_if_is_dirty=False)

    unreal.log(f"[BP_SimulationManager] Created/updated at {FULL_PATH}")
    unreal.log("  Variables: SimulationInterval, SimulationSpeed, bIsPaused, CurrentTick, SimTimerHandle")
    unreal.log("  Dispatchers: OnSimTick_ResourceProduction .. OnSimTick_Cleanup (8 total)")
    unreal.log("  Functions: StartSimulation, SimulationTick, PauseSimulation, ResumeSimulation,")
    unreal.log("             SetSimulationSpeed, StopSimulation")
    unreal.log("")
    unreal.log("  MANUAL STEPS after opening the Blueprint:")
    unreal.log("    1. Set SimulationInterval default = 0.1")
    unreal.log("    2. Set SimulationSpeed default = 1.0")
    unreal.log("    3. Set bIsPaused default = false")
    unreal.log("    4. Set CurrentTick default = 0")
    unreal.log("    5. Implement function bodies — see Sprint 1 spec or run 06_wire_graphs.py")

create_bp_simulation_manager()
