# @UnrealClaude Script
# @Name: Create_BP_SimulationManager
# @Description: Creates BP_SimulationManager with 8 ordered event dispatchers and function stubs.
#               Variable creation is manual (see Output Log after running).
# @Created: 2026-06-14
#
# Run Order: 4 of 5
# Run from UE Editor: Tools > Execute Python Script

import unreal

PACKAGE_PATH = "/Game/Blueprints/Simulation"
BP_NAME      = "BP_SimulationManager"
FULL_PATH    = f"{PACKAGE_PATH}/{BP_NAME}"

def create_bp_simulation_manager():
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

    if unreal.EditorAssetLibrary.does_asset_exist(FULL_PATH):
        unreal.log_warning("[BP_SimulationManager] Already exists — reloading.")
        bp = unreal.load_asset(FULL_PATH)
    else:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property('parent_class', unreal.Actor)
        bp = asset_tools.create_asset(BP_NAME, PACKAGE_PATH, unreal.Blueprint, factory)

    if not bp:
        unreal.log_error("[BP_SimulationManager] Blueprint creation failed.")
        return

    # ── Eight ordered event dispatchers ──────────────────────────────────────
    dispatchers = [
        "OnSimTick_ResourceProduction",
        "OnSimTick_PowerNetwork",
        "OnSimTick_BuildingBehavior",
        "OnSimTick_HeroPathfinding",
        "OnSimTick_HeroMovement",
        "OnSimTick_CombatResolution",
        "OnSimTick_DamageApplication",
        "OnSimTick_Cleanup",
    ]
    for disp_name in dispatchers:
        unreal.BlueprintEditorLibrary.add_event_dispatcher_to_blueprint(bp, disp_name)

    # ── Function stubs ────────────────────────────────────────────────────────
    for fn_name in ["StartSimulation", "SimulationTick", "PauseSimulation",
                    "ResumeSimulation", "SetSimulationSpeed", "StopSimulation"]:
        unreal.BlueprintEditorLibrary.add_function_to_blueprint(bp, fn_name)

    # ── Compile and save ──────────────────────────────────────────────────────
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(FULL_PATH, only_if_is_dirty=False)

    unreal.log(f"[BP_SimulationManager] Done — {FULL_PATH}")
    unreal.log("  Dispatchers (8): OnSimTick_ResourceProduction .. OnSimTick_Cleanup")
    unreal.log("  Functions:       StartSimulation, SimulationTick, PauseSimulation,")
    unreal.log("                   ResumeSimulation, SetSimulationSpeed, StopSimulation")
    unreal.log("")
    unreal.log("  MANUAL VARIABLES — open BP_SimulationManager > My Blueprint > Variables > (+):")
    unreal.log("    SimulationInterval  Float         default 0.1")
    unreal.log("    SimulationSpeed     Float         default 1.0")
    unreal.log("    bIsPaused           Boolean       default false")
    unreal.log("    CurrentTick         Integer       default 0")
    unreal.log("    SimTimerHandle      Timer Handle  (search 'Timer Handle' in the type picker)")
    unreal.log("")
    unreal.log("  SetSimulationSpeed function: add input pin 'NewSpeed' (Float) before wiring.")

create_bp_simulation_manager()
