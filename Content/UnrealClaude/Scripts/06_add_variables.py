# @UnrealClaude Script
# @Name: AddVariables_Sprint1
# @Description: Adds all Sprint 1 variables with correct types and defaults to
#               BP_FloorActor, BP_SimulationManager, and BP_DungeonGameMode.
#               Run AFTER 04 and 05 have been run (all three Blueprint shells exist).
# @Created: 2026-06-14
#
# Run Order: 6 of 7
# Run from UE Editor: Tools > Execute Python Script

import unreal

# ─── Asset paths ──────────────────────────────────────────────────────────────
FLOOR_ACTOR_PATH    = "/Game/Blueprints/Grid/BP_FloorActor"
SIM_MANAGER_PATH    = "/Game/Blueprints/Simulation/BP_SimulationManager"
GAME_MODE_PATH      = "/Game/Blueprints/GameFramework/BP_DungeonGameMode"
STRUCT_PATH         = "/Game/Blueprints/Grid/FTileData"

# ─── Helper: resolve Blueprint GeneratedClass for object-reference variables ──
def bp_class(path):
    """Load a Blueprint and return its GeneratedClass (used as the pin sub-object)."""
    bp = unreal.load_asset(path)
    if bp is None:
        raise RuntimeError(f"Could not load Blueprint at {path}")
    return bp.generated_class()

# ─── Helper: build an EdGraphPinType ─────────────────────────────────────────
def make_pin(category, sub_obj=None, container=unreal.EPinContainerType.NONE):
    pt = unreal.EdGraphPinType()
    pt.pin_category = category
    if sub_obj is not None:
        pt.pin_sub_category_object = sub_obj
    pt.container_type = container
    return pt

# ─── Helper: add a variable to a Blueprint ────────────────────────────────────
# Returns the new FBPVariableDescription or None on failure.
def add_var(bp, name, pin_type, default_value=None, instance_editable=True, bp_read_write=True):
    """
    Add a variable to a Blueprint using BlueprintEditorLibrary.
    UE5 Python API: add_member_variable_to_blueprint(bp, name, pin_type) -> bool
    Then set_blueprint_variable_default_value(bp, name, value) for defaults.
    """
    ok = unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(bp, name, pin_type)
    if not ok:
        # Variable may already exist — that is fine, just log and continue.
        unreal.log_warning(f"  [add_var] Could not add '{name}' (may already exist) — skipping.")
        return

    if default_value is not None:
        unreal.BlueprintEditorLibrary.set_blueprint_variable_default_value(bp, name, default_value)

    if instance_editable:
        try:
            unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp, name, True)
        except Exception:
            pass  # Non-fatal — variable is still created

    unreal.log(f"  + {name}")

# ─────────────────────────────────────────────────────────────────────────────
# 1. BP_FloorActor variables
# ─────────────────────────────────────────────────────────────────────────────
def add_floor_actor_variables():
    unreal.log("\n[BP_FloorActor] Adding variables...")
    bp = unreal.load_asset(FLOOR_ACTOR_PATH)
    if bp is None:
        unreal.log_error(f"  BP_FloorActor not found at {FLOOR_ACTOR_PATH}. Run 03 first.")
        return

    # FloorIndex : Integer, default 0
    add_var(bp, "FloorIndex", make_pin("int"), default_value="0")

    # GridWidth : Integer, default 32
    add_var(bp, "GridWidth", make_pin("int"), default_value="32")

    # GridHeight : Integer, default 32
    add_var(bp, "GridHeight", make_pin("int"), default_value="32")

    # TileSize : Float, default 200.0
    add_var(bp, "TileSize", make_pin("real", sub_obj=None), default_value="200.0")

    # TileGrid : Array<FTileData>
    struct_asset = unreal.load_asset(STRUCT_PATH)
    if struct_asset is None:
        unreal.log_error(f"  FTileData not found at {STRUCT_PATH}. Run 02 first.")
    else:
        add_var(
            bp, "TileGrid",
            make_pin("struct", sub_obj=struct_asset, container=unreal.EPinContainerType.ARRAY),
            default_value=None,
            instance_editable=False,
        )

    # bIsActiveFloor : Boolean, default false
    add_var(bp, "bIsActiveFloor", make_pin("bool"), default_value="false")

    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(FLOOR_ACTOR_PATH, only_if_is_dirty=False)
    unreal.log("[BP_FloorActor] Variables done.")

# ─────────────────────────────────────────────────────────────────────────────
# 2. BP_SimulationManager variables
# ─────────────────────────────────────────────────────────────────────────────
def add_simulation_manager_variables():
    unreal.log("\n[BP_SimulationManager] Adding variables...")
    bp = unreal.load_asset(SIM_MANAGER_PATH)
    if bp is None:
        unreal.log_error(f"  BP_SimulationManager not found at {SIM_MANAGER_PATH}. Run 04 first.")
        return

    # SimulationInterval : Float, default 0.1
    add_var(bp, "SimulationInterval", make_pin("real"), default_value="0.1")

    # SimulationSpeed : Float, default 1.0
    add_var(bp, "SimulationSpeed", make_pin("real"), default_value="1.0")

    # bIsPaused : Boolean, default false
    add_var(bp, "bIsPaused", make_pin("bool"), default_value="false")

    # CurrentTick : Integer, default 0
    add_var(bp, "CurrentTick", make_pin("int"), default_value="0")

    # SimTimerHandle : struct TimerHandle
    # UE exposes FTimerHandle as a Blueprint struct at path /Script/Engine.TimerHandle
    timer_handle_struct = unreal.load_object(None, "/Script/Engine.TimerHandle")
    if timer_handle_struct is None:
        # Fallback: search for it by class
        unreal.log_warning("  TimerHandle struct not found via load_object — "
                           "add SimTimerHandle (Timer Handle type) manually.")
    else:
        add_var(bp, "SimTimerHandle", make_pin("struct", sub_obj=timer_handle_struct),
                default_value=None, instance_editable=False)

    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(SIM_MANAGER_PATH, only_if_is_dirty=False)
    unreal.log("[BP_SimulationManager] Variables done.")

# ─────────────────────────────────────────────────────────────────────────────
# 3. BP_DungeonGameMode variables
# ─────────────────────────────────────────────────────────────────────────────
def add_dungeon_game_mode_variables():
    unreal.log("\n[BP_DungeonGameMode] Adding variables...")
    bp = unreal.load_asset(GAME_MODE_PATH)
    if bp is None:
        unreal.log_error(f"  BP_DungeonGameMode not found at {GAME_MODE_PATH}. Run 05 first.")
        return

    try:
        sim_class   = bp_class(SIM_MANAGER_PATH)
        floor_class = bp_class(FLOOR_ACTOR_PATH)
    except RuntimeError as e:
        unreal.log_error(f"  {e}")
        return

    # SimulationManagerRef : BP_SimulationManager Object Reference
    add_var(
        bp, "SimulationManagerRef",
        make_pin("object", sub_obj=sim_class),
        default_value=None,
    )

    # ActiveFloorRef : BP_FloorActor Object Reference
    add_var(
        bp, "ActiveFloorRef",
        make_pin("object", sub_obj=floor_class),
        default_value=None,
    )

    # RegisteredFloors : Array<BP_FloorActor Object Reference>
    add_var(
        bp, "RegisteredFloors",
        make_pin("object", sub_obj=floor_class, container=unreal.EPinContainerType.ARRAY),
        default_value=None,
        instance_editable=False,
    )

    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(GAME_MODE_PATH, only_if_is_dirty=False)
    unreal.log("[BP_DungeonGameMode] Variables done.")

# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────
unreal.log("\n" + "="*60)
unreal.log("Sprint 1 — Adding Variables to Blueprints")
unreal.log("="*60)

add_floor_actor_variables()
add_simulation_manager_variables()
add_dungeon_game_mode_variables()

unreal.log("\n" + "="*60)
unreal.log("Variable addition complete.")
unreal.log("")
unreal.log("NOTE: If 'Timer Handle' type was not found automatically, open")
unreal.log("BP_SimulationManager > My Blueprint > Variables > (+) > search")
unreal.log("'Timer Handle' and add SimTimerHandle manually.")
unreal.log("="*60)
